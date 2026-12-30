from contextlib import asynccontextmanager
from dataclasses import asdict
from datetime import date
from typing import cast

import strawberry
from starlette.datastructures import UploadFile
from strawberry.file_uploads import Upload
from strawberry.permission import BasePermission

from ...config import settings
from ...services.exceptions import InvalidInput
from ...services.messages.history import HistoryRecorder
from ...services.schedule.parser import Term
from ...services.schedule.schemas import (
    CalendarLesson,
    GroupReview,
    ImportReport,
    PersonalSchedule,
    ScheduleRecord,
    TeacherAccount,
    TeacherMatch,
)
from ..context import AuthorizedAppInfo
from ..permissions.auth import IsAdmin, IsAuthenticated

ADMIN: list[type[BasePermission]] = [IsAuthenticated, IsAdmin]
strawberry.enum(Term, name="ScheduleTerm")
for model in (
    TeacherAccount,
    TeacherMatch,
    ScheduleRecord,
    GroupReview,
    ImportReport,
    CalendarLesson,
    PersonalSchedule,
):
    strawberry.type(model)


@strawberry.type
class ScheduleLimits:
    max_files: int
    max_file_size: int


@strawberry.input
class GroupCorrection:
    file_id: int
    group: str


@strawberry.input
class RecordCorrection:
    file_id: int
    index: int
    first: int
    last: int
    subject: str
    teacher: str
    kind: str
    subgroup: str
    room: str
    rule: str


@strawberry.input
class TeacherChoice:
    name: str
    subject: str
    user_id: int | None


@strawberry.type
class ScheduleQuery:
    @strawberry.field(permission_classes=[IsAuthenticated])
    async def my_schedule(
        self, info: AuthorizedAppInfo, start: date, end: date
    ) -> PersonalSchedule:
        return await info.context.services.schedule_service.personal(
            info.context.current_user, start, end
        )

    @strawberry.field(permission_classes=ADMIN)
    def schedule_limits(self) -> ScheduleLimits:
        return ScheduleLimits(
            max_files=settings.SCHEDULE_MAX_FILES,
            max_file_size=settings.SCHEDULE_MAX_FILE_SIZE,
        )

    @strawberry.field(permission_classes=ADMIN)
    async def scheduled_group_ids(
        self, info: AuthorizedAppInfo, year: int, term: Term
    ) -> list[int]:
        return await info.context.services.schedule_service.scheduled_group_ids(
            year, term
        )

    @strawberry.field(permission_classes=ADMIN)
    async def admin_group_schedule(
        self, info: AuthorizedAppInfo, group_id: int, start: date, end: date
    ) -> PersonalSchedule:
        await info.context.services.university_group_service.get(group_id)
        return await info.context.services.schedule_service.group_schedule(
            group_id, start, end
        )

    @strawberry.field(permission_classes=ADMIN)
    async def schedule_subjects(
        self, info: AuthorizedAppInfo, search_query: str | None = None
    ) -> list[str]:
        return await info.context.services.schedule_service.subjects(search_query)

    @strawberry.field(permission_classes=ADMIN)
    async def schedule_teachers(
        self,
        info: AuthorizedAppInfo,
        search_query: str | None = None,
        only_without_account: bool = False,
    ) -> list[TeacherMatch]:
        return await info.context.services.schedule_service.teachers(
            search_query, only_without_account=only_without_account
        )

    @strawberry.field(permission_classes=ADMIN)
    async def schedule_teacher_accounts(
        self, info: AuthorizedAppInfo
    ) -> list[TeacherAccount]:
        return await info.context.services.schedule_service.accounts()


@asynccontextmanager
async def transaction(info: AuthorizedAppInfo, history: HistoryRecorder | None = None):
    try:
        yield info.context.services.schedule_service
        if history is not None:
            await history.commit()
        else:
            await info.context.session.commit()
    except Exception:
        await info.context.session.rollback()
        raise


@strawberry.type
class ScheduleMutation:
    @strawberry.mutation(permission_classes=ADMIN)
    async def schedule_import_preview(
        self, info: AuthorizedAppInfo, year: int, term: Term, files: list[Upload]
    ) -> ImportReport:
        if not 1 <= len(files) <= settings.SCHEDULE_MAX_FILES:
            raise InvalidInput(f"Выберите от 1 до {settings.SCHEDULE_MAX_FILES} PDF")
        uploads = []
        for upload in files:
            file = cast(UploadFile, upload)
            content = await file.read(settings.SCHEDULE_MAX_FILE_SIZE + 1)
            if len(content) > settings.SCHEDULE_MAX_FILE_SIZE:
                raise InvalidInput(f"Слишком большой файл — {file.filename}")
            uploads.append((file.filename or "schedule.pdf", content))
        async with transaction(info) as service:
            return await service.preview(
                info.context.current_user.id, year, term, uploads
            )

    @strawberry.mutation(permission_classes=ADMIN)
    async def schedule_import_review(
        self,
        info: AuthorizedAppInfo,
        id: int,
        revision: int,
        groups: list[GroupCorrection],
        edits: list[RecordCorrection],
        teachers: list[TeacherChoice],
    ) -> ImportReport:
        async with transaction(info) as service:
            batch = await service.draft(info.context.current_user.id, id, revision)
            return await service.review(
                batch,
                {g.file_id: g.group for g in groups},
                {(e.file_id, e.index): asdict(e) for e in edits},
                {(t.name, t.subject): t.user_id for t in teachers},
            )

    @strawberry.mutation(permission_classes=ADMIN)
    async def schedule_import_confirm(
        self,
        info: AuthorizedAppInfo,
        id: int,
        revision: int,
        approve_creation: bool,
        approve_removal: bool,
        accept_conflicts: bool,
    ) -> ImportReport:
        history = info.context.history()
        async with transaction(info, history) as service:
            batch = await service.draft(info.context.current_user.id, id, revision)
            return await service.confirm(
                batch, approve_creation, approve_removal, accept_conflicts, history
            )

    @strawberry.mutation(permission_classes=ADMIN)
    async def schedule_import_cancel(
        self, info: AuthorizedAppInfo, id: int, revision: int
    ) -> bool:
        async with transaction(info) as service:
            batch = await service.draft(info.context.current_user.id, id, revision)
            batch.status = "CANCELLED"
            return True

    @strawberry.mutation(permission_classes=ADMIN)
    async def schedule_teacher_link(
        self, info: AuthorizedAppInfo, id: int, subject_id: int, user_id: int | None
    ) -> bool:
        async with transaction(info) as service:
            await service.link(id, subject_id, user_id)
            return True
