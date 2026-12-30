import json
from pathlib import Path

from sqlalchemy import func, select

from server.database.models.chats import Chat
from server.database.models.messages import ChatServiceMessage
from server.database.models.schedule import (
    Lesson,
    LessonGroup,
    ScheduleTeacher,
    ScheduleTeacherSubject,
    Subject,
)
from server.database.models.universities import UniversityGroup
from server.enums.users import UserRole
from server.services.auth import AuthService
from server.services.universities import UniversityGroupService
from tests.helpers.graphql import access_token

FIXTURES = Path(__file__).parents[2] / "fixtures" / "schedule"
REPORT = """id revision newSubjects newGroups createdLessons deletedLessons
 teachers {id name subject subjectId isNew candidates userId}
 files {fileId group errors conflicts total added changed removed records {
    subject teacher kind first last subgroup room rule
 }}"""
CALENDAR = (
    'mySchedule(start:"2026-09-01",end:"2026-10-02"){available '
    "lessons{day start subject teacher groups subgroup room}}"
)


async def preview(api, admin, *numbers):
    body = {
        "query": f"""mutation($files:[Upload!]!) {{
        scheduleImportPreview(year:2026,term:AUTUMN,files:$files){{{REPORT}}}
    }}""",
        "variables": {"files": [None] * len(numbers)},
    }
    response = await api.client.post(
        "/api",
        headers={"Authorization": f"Bearer {access_token(admin)}"},
        data={
            "operations": json.dumps(body),
            "map": json.dumps(
                {str(i): [f"variables.files.{i}"] for i in range(len(numbers))}
            ),
        },
        files={
            str(i): (
                f"{n}.pdf",
                (FIXTURES / f"{n}.pdf").read_bytes(),
                "application/pdf",
            )
            for i, n in enumerate(numbers)
        },
    )
    result = response.json()
    assert "errors" not in result, result
    return result["data"]["scheduleImportPreview"]


async def confirm(api, admin, draft, approve="true", error=None):
    return await api.mutate(
        f"""scheduleImportConfirm(id:{draft["id"]},
        revision:{draft["revision"]},approveCreation:{approve},
        approveRemoval:true,acceptConflicts:true){{{REPORT}}}""",
        admin,
        error=error,
    )


async def count(db, model):
    return await db.scalar(select(func.count()).select_from(model))


async def test_publish_and_update(api, make, db):
    admin = await make.admin()
    teacher = await make.user(
        role=UserRole.TEACHER,
        surname="Примерова",
        name="Галина",
        patronymic="Дмитриевна",
    )
    draft = await preview(api, admin, 1, 2, 3, 4, 5, 6)
    assert len(draft["newSubjects"]) == 22
    assert len(draft["newGroups"]) == 6
    assert len(draft["teachers"]) == 31
    assert len({t["name"] for t in draft["teachers"]}) == 30
    match = next(t for t in draft["teachers"] if t["name"] == "Примерова Г.Д.")
    assert match["candidates"] == [teacher.id]
    await confirm(api, admin, draft, "false", "Подтвердите создание")
    for model in [Lesson, Subject, ScheduleTeacher, UniversityGroup, Chat]:
        assert await count(db, model) == 0
    reviewed = await api.mutate(
        f"""scheduleImportReview(id:{draft["id"]},revision:1,
        groups:[],edits:[],teachers:[{{name:"Примерова Г.Д.",
        subject:"Дисциплина 9",userId:{teacher.id}}}])
        {{{REPORT}}}""",
        admin,
    )
    published = await confirm(api, admin, reviewed)
    assert published["createdLessons"] == 907
    assert await count(db, LessonGroup) == 1183
    assert await count(db, Chat) == 6
    assert await count(db, ChatServiceMessage) == 6
    directory = await api.query(
        'scheduleTeachers(searchQuery:"  ДИСЦИПЛИНА 17 ") {name subject}', admin
    )
    assert {row["name"]: row["subject"] for row in directory} == {
        "Автор3 И.О.": "Дисциплина 17",
        "Автор25 И.О.": "Дисциплина 17",
    }
    result = await api.query(CALENDAR, teacher)
    shared = [lesson for lesson in result["lessons"] if lesson["day"] == "2026-09-03"]
    assert len(shared) == 1 and len(shared[0]["groups"]) == 4
    groups = (
        await db.scalars(select(UniversityGroup).order_by(UniversityGroup.title))
    ).all()
    student = await make.user(group=groups[-1])
    calendar = await api.query(CALENDAR, student)
    labs = [
        lesson
        for lesson in calendar["lessons"]
        if lesson["day"] == "2026-10-01" and lesson["start"] == "15:50"
    ]
    assert {lesson["subgroup"] for lesson in labs} == {"А", "Б"}
    await AuthService(db).update(student.id, university_group_id=groups[1].id)
    assert await api.query(CALENDAR, student) != calendar
    again = await preview(api, admin, 2)
    assert not again["files"][0]["added"]
    assert (await confirm(api, admin, again))["createdLessons"] == 0
    assert await count(db, Lesson) == 907
    stale = await preview(api, admin, 2)
    change = await preview(api, admin, 2)
    file = change["files"][0]
    index, record = next(
        (i, r)
        for i, r in enumerate(file["records"])
        if r["teacher"] == "Примерова Г.Д." and r["kind"] == "LECTURE"
    )
    edit = dict(record, index=index, fileId=file["fileId"], room="0909")
    changed = await api.mutate(
        f"""scheduleImportReview(id:{change["id"]},revision:1,
        groups:[],edits:[$edit],teachers:[]){{{REPORT}}}""",
        admin,
        declare="($edit:RecordCorrection!)",
        variables={"edit": edit},
    )
    assert changed["files"][0]["changed"] > 0
    await confirm(api, admin, changed)
    assert await count(db, LessonGroup) == 1183
    assert await count(db, Lesson) > 907
    await confirm(api, admin, stale, error="изменились")
    await AuthService(db).update(teacher.id, role=UserRole.STUDENT)
    assert not await db.scalar(
        select(ScheduleTeacherSubject.teacher_id).where(
            ScheduleTeacherSubject.user_id == teacher.id
        )
    )


async def test_permissions_and_cancellation(api, make, db):
    user = await make.user()
    admin = await make.admin()
    await api.query(CALENDAR, user, error="группа не назначена")
    await api.query(
        'mySchedule(groupId:1,start:"2026-09-01",end:"2026-09-01"){available}',
        user,
        error="Unknown argument",
    )
    await api.query("scheduleSubjects", user, error="not admin")
    await api.mutate("scheduleImportCancel(id:1,revision:1)", user, error="not admin")
    draft = await preview(api, admin, 1, 7)
    assert draft["files"][1]["errors"]
    await confirm(api, admin, draft, error="Исправьте ошибки")
    assert await api.mutate(f"scheduleImportCancel(id:{draft['id']},revision:1)", admin)
    assert await count(db, Lesson) == 0
    assert await count(db, UniversityGroup) == 0


async def test_rollback(api, make, db, monkeypatch):
    admin = await make.admin()
    draft = await preview(api, admin, 6)

    async def fail(*args, **kwargs):
        raise RuntimeError("chat failure")

    monkeypatch.setattr("server.services.chats.ChatService.create", fail)
    await confirm(api, admin, draft, error="chat failure")
    for model in [Lesson, Subject, ScheduleTeacher, UniversityGroup, Chat]:
        assert await count(db, model) == 0


async def test_directory_and_removals(api, make, db):
    admin = await make.admin()
    teacher = await make.user(role=UserRole.TEACHER)
    student = await make.user()
    assert await api.query(CALENDAR, teacher) == {"available": False, "lessons": []}
    original = await preview(api, admin, 2, 3)
    await confirm(api, admin, original)
    signatures = await api.query("scheduleTeachers {id name subjectId userId}", admin)
    row = next(t for t in signatures if t["name"] == "Примерова Г.Д.")
    link = f"scheduleTeacherLink(id:{row['id']},subjectId:{row['subjectId']},userId:"
    await api.mutate(f"{link}{student.id})", admin, error="аккаунт преподавателя")
    assert await api.mutate(f"{link}{teacher.id})", admin)
    lessons = (await api.query(CALENDAR, teacher))["lessons"]
    assert any(len(item["groups"]) == 2 for item in lessons)
    assert await api.mutate(f"{link}null)", admin)
    assert not (await api.query(CALENDAR, teacher))["available"]
    assert await api.mutate(f"{link}{teacher.id})", admin)
    draft = await preview(api, admin, 2)
    file = draft["files"][0]
    index, record = next(
        (i, r)
        for i, r in enumerate(file["records"])
        if r["teacher"] == "Примерова Г.Д." and "-" in r["rule"]
    )
    edit = dict(record, index=index, fileId=file["fileId"], rule=record["rule"][:5])
    changed = await api.mutate(
        f"""scheduleImportReview(id:{draft["id"]},revision:1,
        groups:[],edits:[$edit],teachers:[]){{{REPORT}}}""",
        admin,
        declare="($edit:RecordCorrection!)",
        variables={"edit": edit},
    )
    assert changed["files"][0]["removed"] > 0
    await api.mutate(
        f"""scheduleImportConfirm(id:{draft["id"]},revision:2,
        approveCreation:true,approveRemoval:false,acceptConflicts:true){{id}}""",
        admin,
        error="Подтвердите удаление",
    )
    await confirm(api, admin, changed)
    group = await db.scalar(
        select(UniversityGroup).where(UniversityGroup.title == file["group"])
    )
    assert group
    await UniversityGroupService(db).delete(group.id)
    assert await count(db, Lesson) == 192
    remaining = (await api.query(CALENDAR, teacher))["lessons"]
    assert all(len(item["groups"]) == 1 for item in remaining)
    assert remaining
    await AuthService(db).delete(teacher.id)
    assert not await db.scalar(
        select(ScheduleTeacherSubject.teacher_id).where(
            ScheduleTeacherSubject.user_id == teacher.id
        )
    )
    assert await count(db, Lesson) == 192


async def test_duplicate_group_mapping_and_unsigned_lectures(api, make, db):
    admin = await make.admin()
    draft = await preview(api, admin, 6, 6)
    assert draft["files"][1]["errors"]
    second = draft["files"][1]["fileId"]
    corrected = await api.mutate(
        f"""scheduleImportReview(id:{draft["id"]},revision:1,
        groups:[{{fileId:{second},group:"ТЕСТ-00-09"}}],edits:[],teachers:[])
        {{{REPORT}}}""",
        admin,
    )
    assert all(not f["errors"] for f in corrected["files"])
    assert all(f["conflicts"] for f in corrected["files"])
    await confirm(api, admin, draft, error="Черновик недоступен")
    await api.mutate(
        f"""scheduleImportConfirm(id:{draft["id"]},revision:2,
        approveCreation:true,approveRemoval:true,acceptConflicts:false){{id}}""",
        admin,
        error="Проверьте пересечения",
    )
    await confirm(api, admin, corrected)
    unsigned = await db.scalar(
        select(func.count())
        .select_from(Lesson)
        .where(Lesson.teacher_id.is_(None), Lesson.kind == "LECTURE")
    )
    assert unsigned == 4
    group = await db.scalar(
        select(UniversityGroup).where(UniversityGroup.title == "ТЕСТ-00-09")
    )
    student = await make.user(group=group)
    calendar = await api.query(CALENDAR, student)
    assert any(
        item["teacher"] == "Преподаватель не указан" for item in calendar["lessons"]
    )


async def test_combined_directory(api, make):
    admin = await make.admin()
    response = await api.client.post(
        "/api",
        json={
            "query": """query ScheduleDirectory {
            scheduleTeachers { name } scheduleSubjects
            universityGroups {id title}
            scheduleTeacherAccounts {id name email}
            scheduleLimits {maxFiles maxFileSize}
        }"""
        },
        headers={"Authorization": f"Bearer {access_token(admin)}"},
    )
    result = response.json()
    assert "errors" not in result, result
    assert result["data"]["scheduleLimits"] == {"maxFiles": 50, "maxFileSize": 5242880}
    assert result["data"]["scheduleTeacherAccounts"][0]["id"] == admin.id


async def test_scheduled_group_ids_only_include_published_semester(api, make, db):
    admin = await make.admin()
    empty = await make.group()
    field = "scheduledGroupIds(year:2026,term:AUTUMN)"
    await api.query(field, None, error="not authenticated")
    await api.query(field, await make.user(), error="not admin")
    draft = await preview(api, admin, 1, 6)
    assert await api.query(field, admin) == []
    await confirm(api, admin, draft)
    ids = list(
        await db.scalars(
            select(UniversityGroup.id)
            .where(UniversityGroup.id != empty.id)
            .order_by(UniversityGroup.id)
        )
    )
    assert len(ids) == 2
    assert await api.query(field, admin) == ids
    assert await api.query("scheduledGroupIds(year:2026,term:SPRING)", admin) == []
    assert await api.query("scheduledGroupIds(year:2025,term:AUTUMN)", admin) == []
    await UniversityGroupService(db).delete(ids[0])
    assert await api.query(field, admin) == ids[1:]


async def test_admin_can_view_any_group_as_a_student(api, make, db):
    admin = await make.admin()
    empty = await make.group()
    await confirm(api, admin, await preview(api, admin, 1, 6))
    query = CALENDAR.replace("mySchedule(", "adminGroupSchedule(groupId:$group,")

    async def view(user, group_id, error=None):
        return await api.query(
            query,
            user,
            declare="($group:Int!)",
            variables={"group": group_id},
            error=error,
        )

    assert await view(admin, empty.id) == {"available": False, "lessons": []}
    groups = await db.scalars(
        select(UniversityGroup)
        .where(UniversityGroup.id != empty.id)
        .order_by(UniversityGroup.title)
    )
    first, second = groups.all()
    student = await make.user(group=first)
    await view(None, second.id, "not authenticated")
    await view(student, second.id, "not admin")
    await view(await make.user(role=UserRole.TEACHER), second.id, "not admin")
    await view(admin, -1, "not found")
    assert await view(admin, first.id) == await api.query(CALENDAR, student)
    other = await view(admin, second.id)
    assert other == await api.query(CALENDAR, await make.user(group=second))
    assert other != await api.query(CALENDAR, student)
    assert {"А", "Б"} <= {item["subgroup"] for item in other["lessons"]}
    assert all(not item["groups"] for item in other["lessons"])
    assert await api.query(CALENDAR, admin) == {"available": False, "lessons": []}


async def test_directory_search(api, make, db):
    admin = await make.admin()
    account = await make.user(
        role=UserRole.TEACHER,
        surname="Иванова",
        name="Ирина",
        email="teacher_1@example.com",
    )
    databases = Subject(name="Базы данных", normalized="базы данных")
    web = Subject(name="Основы Web-технологий", normalized="основы web-технологий")
    first = ScheduleTeacher(name="Смирнова И.А.", normalized="смирнова и.а.")
    second = ScheduleTeacher(name="Соколов А.В.", normalized="соколов а.в.")
    db.add_all([databases, web, first, second])
    await db.flush()
    db.add_all(
        [
            ScheduleTeacherSubject(
                teacher_id=first.id, subject_id=databases.id, user_id=account.id
            ),
            ScheduleTeacherSubject(teacher_id=second.id, subject_id=web.id),
        ]
    )
    await db.flush()

    async def search(field, query):
        return await api.query(
            field,
            admin,
            declare="($query:String)",
            variables={"query": query},
        )

    subjects = "scheduleSubjects(searchQuery:$query)"
    teachers = "scheduleTeachers(searchQuery:$query) { name }"
    assert await search(subjects, "  ДАННЫХ ") == ["Базы данных"]
    assert await search(subjects, "WEB- тех") == ["Основы Web-технологий"]
    assert await search(subjects, "%") == []
    assert await search(subjects, "  ") == await api.query("scheduleSubjects", admin)
    assert await search(teachers, "сокол") == [{"name": "Соколов А.В."}]
    for query in ["  СМИРНОВА ", "ИВАНОВА  ир", "TEACHER_1@"]:
        assert await search(teachers, query) == [{"name": "Смирнова И.А."}]
    assert await search(teachers, "teacher%") == []
    assert await search(teachers, "Базы данных") == [{"name": "Смирнова И.А."}]
    candidate = await make.user(
        role=UserRole.TEACHER, surname="Соколов", name="Андрей", patronymic=None
    )
    await make.user(surname="Соколов", name="Андрей", patronymic="Викторович")
    assert await api.query(
        "scheduleTeachers(onlyWithoutAccount:true){name userId candidates}", admin
    ) == [{"name": "Соколов А.В.", "userId": None, "candidates": [candidate.id]}]
    assert await search(teachers, "  ") == await api.query(
        "scheduleTeachers {name}", admin
    )
    await api.query(
        'scheduleTeachers(searchQuery:"Ирина"){name}', account, error="not admin"
    )


async def test_same_signature_independent_accounts_per_subject(api, make, db):
    admin = await make.admin()
    first = await make.user(role=UserRole.TEACHER)
    second = await make.user(role=UserRole.TEACHER)
    draft = await preview(api, admin, 1, 6)
    choices = {"Дисциплина 2": first.id, "Дисциплина 17": second.id}
    reviewed = await api.mutate(
        f"""scheduleImportReview(id:{draft["id"]},revision:1,
        groups:[],edits:[],teachers:$choices){{{REPORT}}}""",
        admin,
        declare="($choices:[TeacherChoice!]!)",
        variables={
            "choices": [
                dict(name="Автор3 И.О.", subject=subject, userId=user)
                for subject, user in choices.items()
            ]
        },
    )
    assert await count(db, ScheduleTeacherSubject) == 0
    await confirm(api, admin, reviewed)
    assert await count(db, ScheduleTeacherSubject) == len(draft["teachers"])

    async def subjects(user):
        return {row["subject"] for row in (await api.query(CALENDAR, user))["lessons"]}

    assert await subjects(first) == {"Дисциплина 2"}
    assert await subjects(second) == {"Дисциплина 17"}
    query = 'scheduleTeachers(searchQuery:"Автор3 И.О."){id subjectId subject userId}'
    rows = await api.query(query, admin)
    assert len(rows) == 2 and rows[0]["id"] == rows[1]["id"]
    assert {row["subject"]: row["userId"] for row in rows} == choices
    repeated = await preview(api, admin, 1, 6)
    assert all(not t["isNew"] for t in repeated["teachers"])
    assert (await confirm(api, admin, repeated))["createdLessons"] == 0
    assert await api.query(query, admin) == rows
    stale = await preview(api, admin, 1)
    row = next(r for r in rows if r["userId"] == first.id)
    link = f"scheduleTeacherLink(id:{row['id']},subjectId:{row['subjectId']},userId:"
    await api.mutate(f"{link}null)", first, error="not admin")
    await api.mutate(
        f"scheduleTeacherLink(id:{row['id']},subjectId:-1,userId:null)",
        admin,
        error="не найден",
    )
    await api.mutate(f"{link}null)", admin)
    unlinked = 'scheduleTeachers(searchQuery:"Автор3 И.О.",onlyWithoutAccount:true)'
    assert await api.query(f"{unlinked}{{subject}}", admin) == [
        {"subject": row["subject"]}
    ]
    await confirm(api, admin, stale, error="изменились")
    assert not (await api.query(CALENDAR, first))["available"]
    assert await subjects(second) == {"Дисциплина 17"}
    await api.mutate(f"{link}{second.id})", admin)
    assert await api.query(f"{unlinked}{{subject}}", admin) == []
    assert await subjects(second) == set(choices)
    await AuthService(db).update(second.id, role=UserRole.STUDENT)
    assert all(r["userId"] is None for r in await api.query(query, admin))
