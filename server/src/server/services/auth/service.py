import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path
from secrets import choice
from string import Template, ascii_letters, digits
from typing import NoReturn, Sequence, Unpack
from uuid import UUID, uuid4

import bcrypt
import jwt
from pydantic import TypeAdapter, ValidationError
from pydantic.networks import EmailStr
from sqlalchemy import Select, delete, func, insert, or_, select, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import selectinload

from ...config import settings
from ...database.models.auth import CancelledToken, Student, User
from ...database.models.schedule import ScheduleTeacherSubject
from ...database.models.universities import UniversityGroup
from ...enums.users import UserRole
from ...utils.smtp import send_email
from ...utils.xlsx import (
    add_column_choices,
    add_column_sheet_choices,
    add_fields_sheet,
    add_table_sheet,
    add_text_sheet,
    apply_code_style,
    apply_failure_style,
    apply_success_style,
    create_workbook,
    read_rows,
    to_bytes,
)
from ..base import BasePagination, BaseService
from ..exceptions import (
    InvalidInput,
    ObjectAlreadyExists,
    ObjectNotFound,
    TooManyRequests,
    Unauthorized,
)
from ..password_reset import PasswordResetService
from .schemas import (
    CreatedUserSchema,
    JWTPayload,
    JWTsSchema,
    UserImportResultSchema,
    UserImportRowSchema,
    UserResponse,
    UsersImportReportSchema,
    XlsxFileSchema,
)
from .types import (
    UserCreateParams,
    UserCredentials,
    UserGetListFilters,
    UserUpdateParams,
)

_PASSWORD_RESET_EMAIL_TEMPLATE = Template(
    (Path(__file__).resolve().parent / "password_reset_email.html").read_text(
        encoding="utf-8"
    )
)
_PASSWORD_RESET_CONFIRM_EMAIL_TEMPLATE = Template(
    (Path(__file__).resolve().parent / "password_reset_confirm_email.html").read_text(
        encoding="utf-8"
    )
)

_EMAIL_ADAPTER = TypeAdapter(EmailStr)

_IMPORT_TEMPLATE_FILENAME = "Шаблон импорта сотрудников.xlsx"
_IMPORT_REPORT_FILENAME = "Результат импорта сотрудников.xlsx"

_IMPORT_HEADERS = ("Фамилия", "Имя", "Отчество", "Почта", "Роль", "Группа")
_IMPORT_RESULT_HEADERS = ("Результат", "Пароль", "Причина")
_IMPORT_SUCCESS = "ОК"
_IMPORT_FAILURE = "Ошибка"

_IMPORT_ROLE_LABELS = {
    UserRole.STUDENT: "Студент",
    UserRole.TEACHER: "Преподаватель",
}
_IMPORT_ROLES = {
    label.casefold(): role for role, label in _IMPORT_ROLE_LABELS.items()
} | {role.value.casefold(): role for role in UserRole}

_IMPORT_ROLE_HINT = " или ".join(
    f"{label} ({role.value})" for role, label in _IMPORT_ROLE_LABELS.items()
)
_IMPORT_HEADER_HINTS = {
    "Отчество": "если есть",
    "Почта": "ivanov@example.ru",
    "Роль": _IMPORT_ROLE_HINT,
    "Группа": "если есть",
}
_IMPORT_DISPLAY_HEADERS = tuple(
    title
    if title not in _IMPORT_HEADER_HINTS
    else f"{title} — {_IMPORT_HEADER_HINTS[title]}"
    for title in _IMPORT_HEADERS
)

_IMPORT_SHEET_TITLE = "Сотрудники"
_IMPORT_SUMMARY_SHEET_TITLE = "Итоги"
_IMPORT_GUIDE_SHEET_TITLE = "Инструкция"
_IMPORT_GROUPS_SHEET_TITLE = "Группы"

_IMPORT_TEMPLATE_WIDTHS = (22, 22, 26, 34, 34, 26)

_IMPORT_GUIDE_LINES = (
    f"Заполните лист «{_IMPORT_SHEET_TITLE}», начиная со второй строки.",
    "Укажите фамилию, имя и отчество (если есть). Почта и роль обязательны.",
    "Почта должна быть корректной и не должна повторяться.",
    f"Роль выбирается из списка в ячейке: {_IMPORT_ROLE_HINT}.",
    "Группу можно выбрать только для студента. Он сразу попадёт в её чат. "
    "Для преподавателя оставьте ячейку пустой.",
    "Строки без данных пропускаются.",
    f"За один раз можно загрузить не больше {settings.USERS_IMPORT_MAX_ROWS} строк.",
    "В ответ вернётся тот же файл с колонками «Результат», «Пароль» и «Причина».",
    "Пароли показываются один раз — сохраните файл и передайте их сотрудникам.",
    "Забытый пароль восстанавливается через «Забыли пароль?» на странице входа "
    "или сбрасывается администратором в карточке сотрудника.",
)


_TEACHER_GROUP_ERROR = "Учебную группу можно назначить только студенту"
_INVALID_CREDENTIALS_MESSAGE = "Неверный email или пароль"
_BLOCKED_USER_MESSAGE = "Учётная запись заблокирована, обратитесь к администратору"

_AVATAR_SIGNATURE = b"\xff\xd8\xff"


class AuthService(BaseService):
    @staticmethod
    def validate_avatar(content: bytes) -> None:
        if not content or len(content) > settings.AVATAR_MAX_SIZE:
            raise InvalidInput(
                f"Avatar size must be between 1 and {settings.AVATAR_MAX_SIZE} bytes"
            )

        if not content.startswith(_AVATAR_SIGNATURE):
            raise InvalidInput("Avatar must be a JPEG image")

    @staticmethod
    def avatar_key(user_id: int) -> str:
        return f"avatars/{user_id}.jpg"

    @staticmethod
    def _generate_password() -> str:
        return "".join(
            choice(ascii_letters + digits) for _ in range(settings.PASSWORD_LEN)
        )

    @staticmethod
    def _hash_password(password: str) -> str:
        return bcrypt.hashpw(password=password.encode(), salt=bcrypt.gensalt()).decode()

    @staticmethod
    def _generate_password_reset_code() -> str:
        return "".join(choice(digits) for _ in range(settings.PASSWORD_RESET_CODE_LEN))

    @staticmethod
    def _generate_password_reset_email(user_id: int, code: str) -> str:
        url = f"{settings.APP_BASE_URL}/reset-password-confirm?id={user_id}&code={code}"
        return _PASSWORD_RESET_EMAIL_TEMPLATE.substitute(url=url)

    @staticmethod
    def _generate_password_reset_confirm_email(email: str, password: str) -> str:
        return _PASSWORD_RESET_CONFIRM_EMAIL_TEMPLATE.substitute(
            email=email, password=password, app_url=settings.APP_BASE_URL
        )

    @staticmethod
    def generate_jwts(id: int, is_admin: bool) -> JWTsSchema:
        return JWTsSchema(
            access_token=JWTPayload(
                id=id,
                is_admin=is_admin,
                jti=str(uuid4()),
                type="access",
                exp=datetime.now(UTC)
                + timedelta(minutes=settings.JWT_ACCESS_EXP_MINUTES),
            ).generate_token(),
            refresh_token=JWTPayload(
                id=id,
                is_admin=is_admin,
                jti=str(uuid4()),
                type="refresh",
                exp=datetime.now(UTC) + timedelta(days=settings.JWT_REFRESH_EXP_DAYS),
            ).generate_token(),
        )

    async def cancel_token(self, jti: UUID) -> None:
        stmt = insert(CancelledToken).values(jti=jti)
        try:
            await self._execute(stmt)
        except IntegrityError:
            raise ObjectAlreadyExists(f"Token with jti {jti} already exists")

        await self._drop_expired_cancelled_tokens()

    async def _drop_expired_cancelled_tokens(self) -> None:
        stmt = delete(CancelledToken).where(
            CancelledToken.created_at
            < datetime.now(UTC) - timedelta(days=settings.JWT_REFRESH_EXP_DAYS)
        )
        await self._execute(stmt)

    @staticmethod
    def _raise_integrity_error(
        e: IntegrityError,
        email: str | None,
        university_group_id: int | None,
    ) -> NoReturn:
        if "fk_students_university_group_id_university_groups" in str(e.orig):
            raise ObjectNotFound(
                f"University group with id {university_group_id} not found"
            )
        raise ObjectAlreadyExists(f"User with email {email} already exists")

    @staticmethod
    def _set_student_profile(user: User, role: UserRole, group_id: int | None) -> None:
        if role != UserRole.STUDENT:
            if group_id is not None:
                raise InvalidInput(_TEACHER_GROUP_ERROR)
            user.student = None
        elif user.student is None:
            user.student = Student(university_group_id=group_id)
        else:
            user.student.university_group_id = group_id

    async def _insert_user(
        self, hashed_password: str, **values: Unpack[UserCreateParams]
    ) -> UserResponse:
        group_id = values.pop("university_group_id", None)
        user = User(hashed_password=hashed_password, **values)
        self._set_student_profile(user, user.role, group_id)
        self._session.add(user)
        await self._session.flush()
        return UserResponse.model_validate(user)

    async def create(
        self,
        **values: Unpack[UserCreateParams],
    ) -> CreatedUserSchema:
        password = self._generate_password()
        try:
            user = await self._insert_user(self._hash_password(password), **values)
        except IntegrityError as e:
            self._raise_integrity_error(
                e, values.get("email"), values.get("university_group_id")
            )
        return CreatedUserSchema(user=user, password=password)

    async def get(
        self,
        id: int,
    ) -> UserResponse:
        stmt = select(User).where(User.id == id)
        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(
                f"User with id {id} not found",
            )
        return UserResponse.model_validate(instance)

    @staticmethod
    def _apply_filters(
        stmt: Select[tuple[User]],
        **filters: Unpack[UserGetListFilters],
    ) -> Select[tuple[User]]:
        if (search_query := filters.get("search_query")) is not None:
            stmt = stmt.where(
                or_(
                    User.name.icontains(search_query),
                    User.surname.icontains(search_query),
                    User.patronymic.icontains(search_query),
                    User.email.icontains(search_query),
                )
            )

        if (role := filters.get("role")) is not None:
            stmt = stmt.where(User.role == role)

        if (is_admin := filters.get("is_admin")) is not None:
            stmt = stmt.where(User.is_admin == is_admin)

        if (is_blocked := filters.get("is_blocked")) is not None:
            stmt = stmt.where(User.is_blocked == is_blocked)

        if (ids := filters.get("ids")) is not None:
            stmt = stmt.where(User.id.in_(ids))

        if "university_group_id" in filters:
            university_group_id = filters["university_group_id"]
            if university_group_id is None:
                stmt = stmt.where(
                    ~User.student.has(Student.university_group_id.is_not(None))
                )
            else:
                stmt = stmt.where(
                    User.student.has(Student.university_group_id == university_group_id)
                )

        return stmt

    async def get_list(
        self,
        pagination: BasePagination | None = None,
        **filters: Unpack[UserGetListFilters],
    ) -> list[UserResponse]:
        stmt = select(User).order_by(User.id)

        stmt = self._apply_filters(stmt=stmt, **filters)

        stmt = self._apply_pagination(stmt=stmt, pagination=pagination)

        res = await self._execute(stmt)

        return [
            UserResponse.model_validate(instance) for instance in res.scalars().all()
        ]

    async def count(
        self,
        **filters: Unpack[UserGetListFilters],
    ) -> int:
        stmt = select(User)

        stmt = self._apply_filters(stmt=stmt, **filters)

        stmt = self._get_count_stmt(stmt)

        res = await self._execute(stmt)

        return res.scalar_one()

    async def get_by_email(
        self,
        email: str,
    ) -> UserResponse:
        stmt = select(User).where(User.email == email)
        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(
                f"User with email {email} not found",
            )
        return UserResponse.model_validate(instance)

    async def login(
        self,
        **credentials: Unpack[UserCredentials],
    ) -> UserResponse:
        try:
            user = await self.get_by_email(credentials.get("email"))
        except ObjectNotFound:
            raise ObjectNotFound(_INVALID_CREDENTIALS_MESSAGE)

        if not bcrypt.checkpw(
            credentials.get("password").encode(), user.hashed_password.encode()
        ):
            raise ObjectNotFound(_INVALID_CREDENTIALS_MESSAGE)

        if user.is_blocked:
            raise Unauthorized(_BLOCKED_USER_MESSAGE)

        return user

    async def delete(
        self,
        id: int,
    ) -> None:
        stmt = delete(User).where(User.id == id)
        await self._execute(stmt)

    async def update(
        self,
        id: int,
        **values: Unpack[UserUpdateParams],
    ) -> UserResponse:
        _, user = await self.update_with_previous_group(id, **values)
        return user

    async def update_with_previous_group(
        self,
        id: int,
        *,
        require_student: bool = False,
        **values: Unpack[UserUpdateParams],
    ) -> tuple[int | None, UserResponse]:
        # Read the profile after locking the account so concurrent transfers
        # leave the chat and queues of the actual previous group.
        stmt = (
            select(User)
            .where(User.id == id)
            .with_for_update()
            .options(selectinload(User.student))
        )
        user = (await self._execute(stmt)).scalar_one_or_none()
        if user is None:
            raise ObjectNotFound(f"User with id {id} not found")

        if require_student and user.student is None:
            raise InvalidInput(_TEACHER_GROUP_ERROR)

        old_group_id = user.student.university_group_id if user.student else None
        role = values.get("role", user.role)
        group_id = values.pop(
            "university_group_id", old_group_id if role == UserRole.STUDENT else None
        )
        self._set_student_profile(user, role, group_id)
        if old_group_id != group_id:
            user.updated_at = datetime.now(UTC)
        for key, value in values.items():
            setattr(user, key, value)
        try:
            await self._session.flush()
        except IntegrityError as e:
            self._raise_integrity_error(e, values.get("email"), group_id)

        if values.get("role") == UserRole.STUDENT:
            await self._execute(
                update(ScheduleTeacherSubject)
                .where(ScheduleTeacherSubject.user_id == id)
                .values(user_id=None)
            )
        return old_group_id, UserResponse.model_validate(user)

    async def reset_password_request(
        self,
        email: str,
        codes: PasswordResetService,
    ) -> None:
        try:
            user = await self.get_by_email(email)
        except ObjectNotFound:
            return

        if user.is_blocked:
            return

        if await codes.in_cooldown(user.id):
            raise TooManyRequests("Письмо уже отправлено, повторите запрос позже")

        code = self._generate_password_reset_code()
        await codes.store(user_id=user.id, code=code)

        await send_email(
            to_email=user.email,
            subject="Stankogram:Подтверждение сброса пароля",
            body=self._generate_password_reset_email(
                user_id=user.id,
                code=code,
            ),
        )

    async def reset_password_confirm(
        self,
        id: int,
        code: str,
        codes: PasswordResetService,
    ) -> None:
        user = await self.get(id)

        if not await codes.verify(user_id=user.id, code=code):
            raise ObjectNotFound(
                f"Valid password reset code for user {user.id} not found"
            )

        new_password = self._generate_password()
        new_hashed_password = self._hash_password(new_password)

        stmt = (
            update(User)
            .where(User.id == id)
            .values(hashed_password=new_hashed_password)
        )

        await self._execute(stmt)

        await send_email(
            to_email=user.email,
            subject="Stankogram:Данные для входа",
            body=self._generate_password_reset_confirm_email(
                email=user.email,
                password=new_password,
            ),
        )

    async def reset_password(
        self,
        id: int,
    ) -> CreatedUserSchema:
        password = self._generate_password()
        hashed_password = await asyncio.to_thread(self._hash_password, password)
        await self._execute(
            update(User).where(User.id == id).values(hashed_password=hashed_password)
        )
        return CreatedUserSchema(user=await self.get(id), password=password)

    async def get_from_token(
        self,
        token: str,
    ) -> UserResponse:
        try:
            payload = JWTPayload.from_token(token)
        except jwt.ExpiredSignatureError:
            raise Unauthorized("Expired token")
        except jwt.InvalidTokenError:
            raise Unauthorized("Invalid token")

        if payload.type == "refresh":
            raise Unauthorized("Invalid token type")

        user = await self.get(payload.id)
        if user.is_blocked:
            raise Unauthorized("User is blocked")

        return user

    @staticmethod
    def _parse_import_role(value: str) -> UserRole | None:
        return _IMPORT_ROLES.get(value.casefold())

    @classmethod
    def _validate_import_row(cls, row: UserImportRowSchema) -> str | None:
        if not row.surname:
            return "Не указана фамилия"
        if not row.name:
            return "Не указано имя"
        if not row.email:
            return "Не указана почта"
        for label, value in (
            ("Фамилия", row.surname),
            ("Имя", row.name),
            ("Отчество", row.patronymic or ""),
            ("Почта", row.email),
            ("Группа", row.university_group or ""),
        ):
            if len(value) > settings.USERS_IMPORT_MAX_VALUE_LEN:
                return f"{label} длиннее {settings.USERS_IMPORT_MAX_VALUE_LEN} символов"
        try:
            _EMAIL_ADAPTER.validate_python(row.email)
        except ValidationError:
            return "Некорректный формат почты"
        if not row.role:
            return "Не указана роль"
        role = cls._parse_import_role(row.role)
        if role is None:
            return "Неизвестная роль, допустимо: " + ", ".join(
                _IMPORT_ROLE_LABELS.values()
            )
        if role != UserRole.STUDENT and row.university_group:
            return _TEACHER_GROUP_ERROR
        return None

    @staticmethod
    def _import_failure(
        row: UserImportRowSchema,
        reason: str,
    ) -> UserImportResultSchema:
        return UserImportResultSchema(row=row, is_success=False, reason=reason)

    async def _rollback_quietly(self) -> None:
        try:
            await self._session.rollback()
        except SQLAlchemyError:
            pass

    @staticmethod
    def _normalize_import_header(cell: str) -> str:
        return cell.partition("—")[0].strip().casefold()

    @classmethod
    def _is_import_header_valid(cls, cells: Sequence[str]) -> bool:
        return [cls._normalize_import_header(cell) for cell in cells] == [
            title.casefold() for title in _IMPORT_HEADERS
        ]

    @classmethod
    def _parse_import_rows(cls, content: bytes) -> list[UserImportRowSchema]:
        cells_rows = read_rows(content, len(_IMPORT_HEADERS))
        rows: list[UserImportRowSchema] = []

        try:
            header = next(cells_rows, None)
            if header is None or not cls._is_import_header_valid(header):
                raise InvalidInput(
                    "Первая строка файла должна содержать столбцы в таком порядке: "
                    + ", ".join(_IMPORT_HEADERS)
                )

            for number, cells in enumerate(cells_rows, start=2):
                if number > settings.USERS_IMPORT_MAX_SCAN_ROWS:
                    raise InvalidInput(
                        f"В файле больше {settings.USERS_IMPORT_MAX_SCAN_ROWS} строк"
                    )

                if not any(cells):
                    continue

                if len(rows) == settings.USERS_IMPORT_MAX_ROWS:
                    raise InvalidInput(
                        f"В файле больше {settings.USERS_IMPORT_MAX_ROWS} "
                        "строк с сотрудниками"
                    )

                surname, name, patronymic, email, role, university_group = cells
                rows.append(
                    UserImportRowSchema(
                        surname=surname,
                        name=name,
                        patronymic=patronymic or None,
                        email=email,
                        role=role,
                        university_group=university_group or None,
                    )
                )
        finally:
            cells_rows.close()

        if not rows:
            raise InvalidInput("В файле нет ни одного сотрудника")

        return rows

    @classmethod
    def _read_import_rows(cls, content: bytes) -> list[UserImportRowSchema]:
        if len(content) > settings.USERS_IMPORT_MAX_FILE_SIZE:
            raise InvalidInput(
                f"Файл больше {settings.USERS_IMPORT_MAX_FILE_SIZE // 1024 // 1024} МБ"
            )

        try:
            return cls._parse_import_rows(content)
        except InvalidInput:
            raise
        except Exception:
            raise InvalidInput(
                "Не удалось прочитать файл, ожидается таблица формата xlsx"
            )

    @staticmethod
    def _build_import_report(results: Sequence[UserImportResultSchema]) -> bytes:
        workbook = create_workbook()

        sheet = add_table_sheet(
            workbook,
            title=_IMPORT_SHEET_TITLE,
            headers=_IMPORT_DISPLAY_HEADERS + _IMPORT_RESULT_HEADERS,
            rows=[
                (
                    result.row.surname,
                    result.row.name,
                    result.row.patronymic or "",
                    result.row.email,
                    result.row.role,
                    result.row.university_group or "",
                    _IMPORT_SUCCESS if result.is_success else _IMPORT_FAILURE,
                    result.password or "",
                    result.reason or "",
                )
                for result in results
            ],
        )

        for number, result in enumerate(results, start=2):
            cell = sheet.cell(row=number, column=len(_IMPORT_HEADERS) + 1)
            if result.is_success:
                apply_success_style(cell)
            else:
                apply_failure_style(cell)

            apply_code_style(sheet.cell(row=number, column=len(_IMPORT_HEADERS) + 2))

        succeeded = sum(1 for result in results if result.is_success)
        summary = add_fields_sheet(
            workbook,
            title=_IMPORT_SUMMARY_SHEET_TITLE,
            heading="Итоги импорта",
            fields=(
                ("Всего строк", len(results)),
                ("Зарегистрировано", succeeded),
                ("С ошибками", len(results) - succeeded),
            ),
        )
        apply_success_style(summary.cell(row=4, column=2))
        apply_failure_style(summary.cell(row=5, column=2))

        return to_bytes(workbook)

    async def build_import_template(self) -> XlsxFileSchema:
        res = await self._execute(
            select(UniversityGroup.title).order_by(UniversityGroup.title)
        )
        university_groups = list(res.scalars().all())

        workbook = create_workbook()

        sheet = add_table_sheet(
            workbook,
            title=_IMPORT_SHEET_TITLE,
            headers=_IMPORT_DISPLAY_HEADERS,
            widths=_IMPORT_TEMPLATE_WIDTHS,
        )
        add_column_choices(
            sheet,
            column=_IMPORT_HEADERS.index("Роль") + 1,
            choices=list(_IMPORT_ROLE_LABELS.values()),
            rows=settings.USERS_IMPORT_MAX_ROWS,
            prompt=f"Допустимые значения: {_IMPORT_ROLE_HINT}",
        )
        add_text_sheet(
            workbook,
            title=_IMPORT_GUIDE_SHEET_TITLE,
            heading="Импорт сотрудников",
            lines=_IMPORT_GUIDE_LINES,
        )
        if university_groups:
            add_column_sheet_choices(
                workbook,
                sheet,
                column=_IMPORT_HEADERS.index("Группа") + 1,
                title=_IMPORT_GROUPS_SHEET_TITLE,
                choices=university_groups,
                rows=settings.USERS_IMPORT_MAX_ROWS,
                prompt="Выберите учебную группу из списка или оставьте пустым",
            )

        return XlsxFileSchema(
            filename=_IMPORT_TEMPLATE_FILENAME,
            content=to_bytes(workbook),
        )

    async def import_users(
        self,
        content: bytes,
    ) -> UsersImportReportSchema:
        results = await self._register_import_rows(self._read_import_rows(content))
        succeeded = sum(1 for result in results if result.is_success)

        return UsersImportReportSchema(
            users=[result.user for result in results if result.user is not None],
            file=XlsxFileSchema(
                filename=_IMPORT_REPORT_FILENAME,
                content=self._build_import_report(results),
            ),
            total=len(results),
            succeeded=succeeded,
            failed=len(results) - succeeded,
        )

    async def _get_existing_emails(self, emails: Sequence[str]) -> set[str]:
        if not emails:
            return set()

        stmt = select(User.email).where(func.lower(User.email).in_(emails))
        res = await self._execute(stmt)

        return {email.casefold() for email in res.scalars().all()}

    async def _get_university_group_ids(self) -> dict[str, int]:
        res = await self._execute(select(UniversityGroup.id, UniversityGroup.title))

        return {title.casefold(): id for id, title in res.all()}

    async def _create_import_user(
        self,
        row: UserImportRowSchema,
        password: str,
        university_group_id: int | None,
    ) -> UserResponse:
        hashed_password = await asyncio.to_thread(self._hash_password, password)

        role = self._parse_import_role(row.role)
        assert role is not None
        instance = await self._insert_user(
            hashed_password,
            name=row.name,
            surname=row.surname,
            patronymic=row.patronymic,
            email=row.email,
            role=role,
            university_group_id=university_group_id,
        )
        await self._session.commit()

        return instance

    async def _register_import_rows(
        self,
        rows: Sequence[UserImportRowSchema],
    ) -> list[UserImportResultSchema]:
        results: list[UserImportResultSchema] = []
        pending: list[int] = []
        emails: set[str] = set()

        for row in rows:
            reason = self._validate_import_row(row)
            if reason is None and row.email.casefold() in emails:
                reason = "Почта повторяется в файле"

            if reason is None:
                emails.add(row.email.casefold())
                pending.append(len(results))
                results.append(
                    UserImportResultSchema(row=row, is_success=True, reason=None)
                )
                continue

            results.append(self._import_failure(row, reason))

        existing = await self._get_existing_emails(sorted(emails))
        university_group_ids = await self._get_university_group_ids()

        for index in pending:
            row = results[index].row

            if row.email.casefold() in existing:
                results[index] = self._import_failure(
                    row, "Пользователь с такой почтой уже зарегистрирован"
                )
                continue

            university_group_id: int | None = None
            if row.university_group is not None:
                university_group_id = university_group_ids.get(
                    row.university_group.casefold()
                )
                if university_group_id is None:
                    results[index] = self._import_failure(
                        row, "Учебная группа не найдена"
                    )
                    continue

            password = self._generate_password()
            try:
                user = await self._create_import_user(
                    row, password, university_group_id
                )
            except IntegrityError:
                await self._rollback_quietly()
                results[index] = self._import_failure(
                    row, "Пользователь с такой почтой уже зарегистрирован"
                )
                continue
            except Exception:
                await self._rollback_quietly()
                results[index] = self._import_failure(
                    row, "Не удалось сохранить сотрудника"
                )
                continue

            results[index] = UserImportResultSchema(
                row=row,
                is_success=True,
                reason=None,
                password=password,
                user=user,
            )

        return results
