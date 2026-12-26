from datetime import UTC, datetime, timedelta
from io import BytesIO
from uuid import uuid4

import pytest
from openpyxl import load_workbook
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError

from server.config import settings
from server.database.models.auth import CancelledToken, Student
from server.enums.users import UserRole
from server.services.auth import AuthService
from server.services.base import BasePagination
from server.services.exceptions import (
    ObjectAlreadyExists,
    ObjectNotFound,
    TooManyRequests,
    Unauthorized,
)
from server.services.password_reset import PasswordResetService
from server.services.universities import UniversityGroupService
from tests.factories import PASSWORD
from tests.helpers.xlsx import spreadsheet


async def test_user_lifecycle(db):
    auth = AuthService(db)
    created = await auth.create(
        name="Alice", surname="Smith", email="alice@example.com", role=UserRole.STUDENT
    )
    user = created.user
    assert user.hashed_password != created.password
    assert await auth.login(email=user.email, password=created.password) == user
    token = auth.generate_jwts(user.id, False).access_token
    assert await auth.get_from_token(token) == user
    changed = await auth.update(user.id, name="Jane", is_blocked=True)
    assert changed.full_name == "Smith Jane"
    with pytest.raises(Unauthorized):
        await auth.login(email=user.email, password=created.password)
    with pytest.raises(Unauthorized):
        await auth.get_from_token(token)
    await auth.delete(user.id)
    with pytest.raises(ObjectNotFound):
        await auth.get(user.id)


async def test_bad_password_and_unknown_email_are_indistinguishable(db, make):
    auth = AuthService(db)
    user = await make.user()
    for email in (user.email, "missing@example.com"):
        with pytest.raises(ObjectNotFound, match="Неверный email или пароль"):
            await auth.login(email=email, password="wrong")


async def test_user_filters_and_count_before_pagination(db, make):
    auth = AuthService(db)
    group = await make.group()
    one = await make.user(group=group, patronymic="Boris")
    two = await make.user(group=group, name="BORIS")
    await make.user(is_blocked=True, name="Boris")
    admin = await make.admin()
    assert await auth.count(search_query="boris", is_blocked=False) == 2
    assert await auth.get_list(
        pagination=BasePagination(limit=1, offset=1),
        search_query="boris",
        university_group_id=group.id,
    ) == [two]
    assert await auth.get_list(ids=[one.id, admin.id], is_admin=False) == [one]
    assert await auth.get_list(role=UserRole.TEACHER, university_group_id=None) == [
        admin
    ]
    assert await auth.count(university_group_id=None) == 2


async def test_conflicting_update_rolls_back(db, make):
    auth = AuthService(db)
    user, other = await make.user(), await make.user()
    await db.commit()
    with pytest.raises(ObjectAlreadyExists):
        await auth.update(user.id, email=other.email, name="changed")
    await db.rollback()
    assert await auth.get(user.id) == user
    with pytest.raises(ObjectNotFound):
        await auth.update(user.id, university_group_id=-1)
    await db.rollback()
    assert await auth.get(user.id) == user


async def test_revocation_prunes_expired_entries_only(db):
    auth = AuthService(db)
    old = datetime.now(UTC) - timedelta(days=settings.JWT_REFRESH_EXP_DAYS + 1)
    db.add(CancelledToken(jti=uuid4(), created_at=old))
    recent = uuid4()
    await auth.cancel_token(recent)
    await db.commit()
    with pytest.raises(ObjectAlreadyExists):
        await auth.cancel_token(recent)
    await db.rollback()
    assert list(await db.scalars(select(CancelledToken.jti))) == [recent]


async def test_password_reset_mail_cooldown_and_single_use(db, make, redis, smtp):
    auth = AuthService(db)
    codes = PasswordResetService(redis)
    user = await make.user()
    blocked = await make.user(is_blocked=True)
    for email in (blocked.email, "unknown@example.com"):
        await auth.reset_password_request(email, codes)
    smtp.assert_not_awaited()
    await auth.reset_password_request(user.email, codes)
    with pytest.raises(TooManyRequests):
        await auth.reset_password_request(user.email, codes)
    smtp.assert_awaited_once()
    code = await redis.hget(f"password_reset:{user.id}", "code")
    msg = smtp.await_args.args[0]
    assert msg["To"] == user.email
    assert (
        f"id={user.id}&code={code}"
        in msg.get_payload(0).get_payload(decode=True).decode()
    )
    await auth.reset_password_confirm(user.id, code, codes)
    assert smtp.await_count == 2
    with pytest.raises(ObjectNotFound):
        await auth.reset_password_confirm(user.id, code, codes)
    with pytest.raises(ObjectNotFound):
        await auth.login(email=user.email, password=PASSWORD)


async def test_template_and_partial_import(db, make):
    auth = AuthService(db)
    group = await make.group("Lab")
    existing = await make.user()
    template = await auth.build_import_template()
    workbook = load_workbook(BytesIO(template.content))
    assert workbook["Группы"].sheet_state == "hidden"
    assert workbook["Группы"]["A1"].value == group.title
    assert workbook["Сотрудники"].freeze_panes == "A2"
    assert len(workbook["Сотрудники"].data_validations.dataValidation) == 2

    def row(email, group="lab"):
        return ("Иванова", "Ира", None, email, "студент", group)

    report = await auth.import_users(
        spreadsheet(
            row("a@example.com"),
            row("A@example.com"),
            row(existing.email.upper()),
            row("unknown@example.com", "missing"),
            row("bad"),
            row("b@example.com", None),
        )
    )
    assert (report.total, report.succeeded, report.failed) == (6, 2, 4)
    first, second = report.users
    assert first.university_group_id == group.id
    assert second.university_group_id is None
    assert await auth.count() == 3
    book = load_workbook(BytesIO(report.file.content))
    sheet = book["Сотрудники"]
    assert [sheet[f"G{i}"].value for i in range(2, 8)] == ["ОК"] + ["Ошибка"] * 4 + [
        "ОК"
    ]
    for i, reason in enumerate(
        ["повторяется", "уже зарегистрирован", "не найдена", "формат"], 3
    ):
        assert reason in sheet[f"I{i}"].value
        assert sheet[f"H{i}"].value is None
    assert await auth.login(email=first.email, password=sheet["H2"].value) == first
    assert [book["Итоги"][f"B{i}"].value for i in range(3, 6)] == [6, 2, 4]


@pytest.mark.parametrize("duplicate", [True, False])
async def test_import_continues_after_row_write_failure(make, monkeypatch, duplicate):
    auth = AuthService(make.db)
    existing = await make.user()
    await make.db.commit()

    # Simulate another insert between the email precheck and the write.
    async def no_existing(emails):
        return set()

    monkeypatch.setattr(auth, "_get_existing_emails", no_existing)
    create = auth._create_import_user

    async def insert(row, password, university_group_id):
        if not duplicate and row.email == existing.email:
            raise RuntimeError("write failed")
        return await create(row, password, university_group_id)

    monkeypatch.setattr(auth, "_create_import_user", insert)
    result = await auth.import_users(
        spreadsheet(
            ("User", "Test", None, existing.email, "STUDENT"),
            ("Other", "Test", None, "next@example.com", "STUDENT"),
        )
    )
    assert (result.failed, result.succeeded) == (1, 1)
    report = load_workbook(BytesIO(result.file.content))
    reason = report["Сотрудники"]["I2"].value
    assert ("уже зарегистрирован" if duplicate else "Не удалось сохранить") in reason
    assert result.users == [await auth.get_by_email("next@example.com")]
    assert await auth.get(existing.id) == existing


async def test_student_profile_follows_role_and_group(db, make):
    auth = AuthService(db)
    group = await make.group()
    user = await make.user(role=UserRole.TEACHER)
    assert await db.get(Student, user.id) is None
    await auth.update(user.id, role=UserRole.STUDENT)
    assert (await db.get(Student, user.id)).university_group_id is None
    await auth.update(user.id, university_group_id=group.id)
    assert (await auth.update(user.id, name="Jane")).university_group_id == group.id
    assert (await auth.reset_password(user.id)).user.university_group_id == group.id
    await auth.update(user.id, role=UserRole.TEACHER)
    assert await db.get(Student, user.id) is None
    await auth.update(user.id, role=UserRole.STUDENT, university_group_id=group.id)
    await UniversityGroupService(db).delete(group.id)
    assert (await db.get(Student, user.id)).university_group_id is None
    await auth.delete(user.id)
    assert await db.get(Student, user.id) is None
    await db.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))


@pytest.mark.parametrize("role", [UserRole.TEACHER, UserRole.STUDENT])
async def test_database_rejects_mismatched_student_profile(db, make, role):
    user = await make.user(role=role)
    if role == UserRole.STUDENT:
        await db.delete(await db.get(Student, user.id))
    else:
        db.add(Student(user_id=user.id))
    await db.flush()
    with pytest.raises(IntegrityError, match="Student profile does not match"):
        await db.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))


async def test_import_rejects_only_teachers_with_group(db, make):
    group = await make.group()
    report = await AuthService(db).import_users(
        spreadsheet(
            ("Smith", "Ann", None, "a@example.com", "TEACHER", group.title),
            ("Smith", "Joe", None, "b@example.com", "Преподаватель", None),
        )
    )
    assert (report.succeeded, report.failed) == (1, 1)
    assert report.users[0].role == UserRole.TEACHER
    assert await db.get(Student, report.users[0].id) is None
    sheet = load_workbook(BytesIO(report.file.content))["Сотрудники"]
    assert "только студенту" in sheet["I2"].value
