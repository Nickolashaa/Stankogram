import asyncio
import hashlib
import re
from collections import defaultdict
from datetime import date

from sqlalchemy import ColumnElement, delete, func, insert, or_, select, tuple_

from ...database.models.auth import User
from ...database.models.schedule import (
    AcademicSemester,
    Lesson,
    LessonGroup,
    ScheduleImport,
    ScheduleImportFile,
    ScheduleTeacher,
    ScheduleTeacherSubject,
    Subject,
)
from ...database.models.universities import UniversityGroup
from ...enums.chats import ChatType
from ...enums.events import ServiceKind
from ...enums.users import UserRole
from ..auth.schemas import UserResponse
from ..base import BaseService
from ..chats import ChatService
from ..exceptions import InvalidInput
from ..messages.history import HistoryRecorder
from ..universities import UniversityGroupService
from .comparison import (
    Entries,
    Event,
    TeacherSubject,
    check_overlaps,
    compare,
    expand_file,
)
from .parser import ParsedFile, Term, clean, normalize, parse_pdf
from .schemas import (
    CalendarLesson,
    GroupReview,
    ImportReport,
    PersonalSchedule,
    ScheduleRecord,
    TeacherAccount,
    TeacherMatch,
    report_adapter,
)


def matches(name: str, account: TeacherAccount) -> bool:
    parts = normalize(account.name).replace("ё", "е").split()
    if len(parts) < 2:
        return False
    signature = normalize(name).replace("ё", "е")
    surname, _, rest = signature.partition(" ")
    initials = "".join(p[0] for p in parts[1:])
    if surname != parts[0]:
        # Some PDFs omit the space before the initials.
        if rest or not surname.startswith(parts[0]):
            return False
        rest = surname.removeprefix(parts[0])
        if "." not in rest:
            return len(rest) > 1 and rest in {initials, parts[1], "".join(parts[1:])}
    short = re.sub(r"[.\s]", "", rest)
    if short in {"", parts[1], "".join(parts[1:]), initials[:1], initials}:
        return True
    # Accounts without a patronymic can still match the first of two initials.
    return len(parts) == 2 and len(short) == 2 and short[0] == initials


class ScheduleService(BaseService):
    async def subjects(self, search_query: str | None = None) -> list[str]:
        stmt = select(Subject.name).order_by(Subject.name)
        if query := normalize(search_query or ""):
            stmt = stmt.where(Subject.normalized.contains(query, autoescape=True))
        return list((await self._execute(stmt)).scalars())

    async def accounts(self) -> list[TeacherAccount]:
        stmt = (
            select(User.id, User.full_name, User.email)
            .where(User.role == UserRole.TEACHER)
            .order_by(User.id)
        )
        return [TeacherAccount(*row) for row in await self._execute(stmt)]

    async def teachers(
        self, search_query: str | None = None, *, only_without_account: bool = False
    ) -> list[TeacherMatch]:
        stmt = (
            select(ScheduleTeacher, Subject, ScheduleTeacherSubject.user_id)
            .select_from(ScheduleTeacherSubject)
            .join(ScheduleTeacher)
            .join(Subject)
            .order_by(ScheduleTeacher.name, Subject.name)
        )
        if only_without_account:
            stmt = stmt.where(ScheduleTeacherSubject.user_id.is_(None))
        if query := normalize(search_query or ""):
            stmt = stmt.outerjoin(
                User, User.id == ScheduleTeacherSubject.user_id
            ).where(
                or_(
                    ScheduleTeacher.normalized.contains(query, autoescape=True),
                    Subject.normalized.contains(query, autoescape=True),
                    User.full_name.icontains(query, autoescape=True),
                    User.email.icontains(query, autoescape=True),
                )
            )
        rows = (await self._execute(stmt)).all()
        if not rows:
            return []
        accounts = await self.accounts()
        return [
            TeacherMatch(
                id=teacher.id,
                name=teacher.name,
                user_id=user_id,
                candidates=[a.id for a in accounts if matches(teacher.name, a)],
                previous_user_id=user_id,
                subject=subject.name,
                subject_id=subject.id,
                is_new=False,
            )
            for teacher, subject, user_id in rows
        ]

    async def _lock(self) -> None:
        # Serialize publication and directory updates until transaction commit.
        await self._execute(select(func.pg_advisory_xact_lock(73510421)))

    async def link(self, teacher_id: int, subject_id: int, user_id: int | None) -> None:
        await self._lock()
        if user_id is not None and not await self._session.scalar(
            select(User.id)
            .where(User.id == user_id, User.role == UserRole.TEACHER)
            .with_for_update(read=True)
        ):
            raise InvalidInput("Выберите аккаунт преподавателя")
        assignment = await self._session.get(
            ScheduleTeacherSubject, (teacher_id, subject_id)
        )
        if not assignment:
            raise InvalidInput("Предмет у преподавателя не найден")
        assignment.user_id = user_id

    async def draft(self, admin_id: int, id: int, revision: int) -> ScheduleImport:
        stmt = (
            select(ScheduleImport)
            .where(
                ScheduleImport.id == id,
                ScheduleImport.admin_id == admin_id,
                ScheduleImport.status == "DRAFT",
                ScheduleImport.revision == revision,
            )
            .with_for_update()
        )
        batch = (await self._execute(stmt)).scalar_one_or_none()
        if not batch:
            raise InvalidInput("Черновик недоступен или уже изменён")
        return batch

    async def preview(
        self, admin_id: int, year: int, term: Term, uploads: list[tuple[str, bytes]]
    ) -> ImportReport:
        if not 1 <= year <= 9999 or not uploads:
            raise InvalidInput("Проверьте год и выберите файлы")
        batch = ScheduleImport(
            admin_id=admin_id,
            year=year,
            term=term,
            status="DRAFT",
            revision=1,
            report={},
        )
        files = []
        for filename, content in uploads:
            parsed = await asyncio.to_thread(parse_pdf, content, year, term)
            files.append(
                ScheduleImportFile(
                    filename=filename,
                    checksum=hashlib.sha256(content).hexdigest(),
                    parsed=parsed.model_dump(mode="json"),
                    version=0,
                )
            )
        self._session.add(batch)
        await self._session.flush()
        for file in files:
            file.import_id = batch.id
        self._session.add_all(files)
        await self._session.flush()
        return await self._evaluate(batch, files, {})

    async def _files(self, batch: ScheduleImport) -> list[ScheduleImportFile]:
        stmt = (
            select(ScheduleImportFile)
            .where(ScheduleImportFile.import_id == batch.id)
            .order_by(ScheduleImportFile.id)
        )
        return list((await self._execute(stmt)).scalars())

    async def review(
        self,
        batch: ScheduleImport,
        groups: dict[int, str],
        edits: dict[tuple[int, int], dict],
        choices: dict[TeacherSubject, int | None],
    ) -> ImportReport:
        files = await self._files(batch)
        for file in files:
            data = ParsedFile.model_validate(file.parsed)
            if file.id in groups:
                data.group = clean(groups.pop(file.id))
                if "\x00" in data.group:
                    raise InvalidInput("Проверьте название группы")
            for i, row in enumerate(data.records):
                if edit := edits.pop((file.id, i), None):
                    for key in (
                        "subject",
                        "teacher",
                        "kind",
                        "room",
                        "subgroup",
                        "rule",
                    ):
                        value = clean(edit[key])
                        if len(value) > 500 or "\x00" in value:
                            raise InvalidInput("Недопустимое значение поля")
                        setattr(row, key, value)
                    row.first, row.last = edit["first"], edit["last"]
                    row.validate_record(batch.year, Term(batch.term))
            file.parsed = data.model_dump(mode="json")
        if edits or groups:
            raise InvalidInput("Не найдена запись для исправления")
        batch.revision += 1
        return await self._evaluate(batch, files, choices)

    async def confirm(
        self,
        batch: ScheduleImport,
        approve_creation: bool,
        approve_removal: bool,
        accept_conflicts: bool,
        history: HistoryRecorder,
    ) -> ImportReport:
        await self._lock()
        if any("subject" not in t for t in batch.report["teachers"]):
            raise InvalidInput("Обновите привязки по предметам и пересчитайте отчёт")
        previous = report_adapter.validate_python(batch.report)
        if any(f.errors for f in previous.files):
            raise InvalidInput("Исправьте ошибки перед публикацией")
        if not approve_creation and (
            previous.new_groups
            or previous.new_subjects
            or any(t.is_new for t in previous.teachers)
        ):
            raise InvalidInput("Подтвердите создание новых объектов")
        if not approve_removal and any(f.removed for f in previous.files):
            raise InvalidInput("Подтвердите удаление занятий")
        if not accept_conflicts and any(f.conflicts for f in previous.files):
            raise InvalidInput("Проверьте пересечения")
        choices = {(t.name, t.subject): t.user_id for t in previous.teachers}
        return await self._evaluate(
            batch, await self._files(batch), choices, publish_history=history
        )

    async def _evaluate(
        self,
        batch: ScheduleImport,
        files: list[ScheduleImportFile],
        choices: dict[TeacherSubject, int | None],
        publish_history: HistoryRecorder | None = None,
    ) -> ImportReport:
        session = self._session
        accounts = await self.accounts()
        parsed = [ParsedFile.model_validate(file.parsed) for file in files]
        titles = {data.group for data in parsed}
        group_query = select(UniversityGroup).where(UniversityGroup.title.in_(titles))
        if publish_history is not None:
            group_query = group_query.with_for_update(read=True)
        groups = {g.title: g.id for g in await session.scalars(group_query)}
        subjects = {s.normalized: s for s in await session.scalars(select(Subject))}
        teachers = {
            t.normalized: t for t in await session.scalars(select(ScheduleTeacher))
        }
        pairs = {
            (name, subject): pair
            for pair, name, subject in await session.execute(
                select(ScheduleTeacherSubject, ScheduleTeacher.name, Subject.name)
                .select_from(ScheduleTeacherSubject)
                .join(ScheduleTeacher)
                .join(Subject)
            )
        }
        links = {key: pair.user_id for key, pair in pairs.items()}
        versions = dict(
            (
                await session.execute(
                    select(
                        ScheduleImportFile.group_id,
                        func.max(ScheduleImportFile.version),
                    )
                    .join(ScheduleImport)
                    .where(
                        ScheduleImportFile.group_id.in_(list(groups.values())),
                        ScheduleImport.status == "PUBLISHED",
                        ScheduleImport.year == batch.year,
                        ScheduleImport.term == batch.term,
                    )
                    .group_by(ScheduleImportFile.group_id)
                )
            )
            .tuples()
            .all()
        )
        semester = await session.scalar(
            select(AcademicSemester).where(
                AcademicSemester.year == batch.year, AcademicSemester.term == batch.term
            )
        )
        reviews = []
        incoming: dict[str, Entries] = {}
        subject_names = {k: v.name for k, v in subjects.items()}
        teacher_names = {k: v.name for k, v in teachers.items()}
        used: set[TeacherSubject] = set()
        for file, data in zip(files, parsed, strict=True):
            title = data.group
            group_id = groups.get(title)
            for record in data.records:
                record.subject = subject_names.setdefault(
                    normalize(record.subject), record.subject
                )
                if record.teacher:
                    record.teacher = teacher_names.setdefault(
                        normalize(record.teacher), record.teacher
                    )
                    if record.subject:
                        used.add((record.teacher, record.subject))
            records = [
                ScheduleRecord(**r.model_dump(exclude={"dates"})) for r in data.records
            ]
            review = GroupReview(
                file.id,
                file.filename,
                title,
                group_id,
                versions.get(group_id, 0),
                records,
            )
            reviews.append(review)
            if data.error:
                review.errors.append(data.error)
                continue
            if not title or len(title) > 100 or title in incoming:
                review.errors.append("Проверьте название группы и повторы в пакете")
            entries = expand_file(data, review)
            incoming[title] = entries
        matches_found = []
        for key in sorted(used):
            name, subject_name = key
            teacher = teachers.get(normalize(name))
            subject = subjects.get(normalize(subject_name))
            current = links.get(key)
            selected = choices.get(key, current)
            if selected is not None and all(a.id != selected for a in accounts):
                raise InvalidInput(f"{name} — аккаунт преподавателя недоступен")
            links[key] = selected
            matches_found.append(
                TeacherMatch(
                    id=teacher.id if teacher else None,
                    name=name,
                    user_id=selected,
                    candidates=[a.id for a in accounts if matches(name, a)],
                    previous_user_id=current,
                    subject=subject_name,
                    subject_id=subject.id if subject else None,
                    is_new=key not in pairs,
                )
            )
        existing, ids = await self._published_entries(
            semester, groups, teachers, links, used
        )
        for review in reviews:
            if review.group in incoming:
                compare(
                    review, existing.get(review.group, set()), incoming[review.group]
                )
        check_overlaps(reviews, incoming, existing, links)
        report = ImportReport(
            batch.id,
            batch.revision,
            reviews,
            sorted(v for k, v in subject_names.items() if k and k not in subjects),
            sorted(g for g in incoming if g and g not in groups),
            matches_found,
        )
        if publish_history is not None:
            if report_adapter.dump_python(report, mode="json") != batch.report:
                raise InvalidInput(
                    "Расписание или справочники изменились. Повторите проверку"
                )
            selected_accounts = {
                m.user_id for m in matches_found if m.user_id is not None
            }
            locked = await session.scalars(
                select(User.id)
                .where(User.id.in_(selected_accounts), User.role == UserRole.TEACHER)
                .with_for_update(read=True)
            )
            if set(locked) != selected_accounts:
                raise InvalidInput("Аккаунты изменились. Повторите проверку")
            if not semester:
                semester = AcademicSemester(year=batch.year, term=batch.term)
                session.add(semester)
            for name in report.new_subjects:
                subject = Subject(name=name, normalized=normalize(name))
                subjects[subject.normalized] = subject
                session.add(subject)
            for match in matches_found:
                key = normalize(match.name)
                if key not in teachers:
                    teachers[key] = ScheduleTeacher(name=match.name, normalized=key)
                    session.add(teachers[key])
            await session.flush()
            for match in matches_found:
                pair = pairs.get((match.name, match.subject))
                if pair is None:
                    pair = ScheduleTeacherSubject(
                        teacher_id=teachers[normalize(match.name)].id,
                        subject_id=subjects[normalize(match.subject)].id,
                    )
                    session.add(pair)
                pair.user_id = match.user_id
            await session.flush()
            for title in report.new_groups:
                group = await UniversityGroupService(session).create(title)
                groups[title] = group.id
                chat = await ChatService(session).create(
                    type=ChatType.UNIVERSITY, title=title, university_group_id=group.id
                )
                await publish_history.record(
                    chat.id, ServiceKind.CHAT_CREATED, title=title
                )
            await self._synchronize(
                semester.id,
                files,
                report,
                groups,
                subjects,
                teachers,
                incoming,
                existing,
                ids,
            )
            batch.status = "PUBLISHED"
        batch.report = report_adapter.dump_python(report, mode="json")
        return report

    async def _published_entries(
        self,
        semester: AcademicSemester | None,
        groups: dict[str, int],
        teachers: dict[str, ScheduleTeacher],
        links: dict[TeacherSubject, int | None],
        used: set[TeacherSubject],
    ) -> tuple[dict[str, Entries], dict[tuple[Event, str, str], int]]:
        existing: dict[str, Entries] = defaultdict(set)
        ids: dict[tuple[Event, str, str], int] = {}
        if semester:
            # Other groups matter only if they share a teacher (or account)
            # with this batch. Their lectures can be reused across groups.
            account_ids = {links[key] for key in used if links[key] is not None}
            relevant = {
                name
                for (name, subject), user_id in links.items()
                if (name, subject) in used or user_id in account_ids
            }
            teacher_ids = [t.id for t in teachers.values() if t.name in relevant]
            stmt = (
                select(
                    Lesson,
                    UniversityGroup.title,
                    LessonGroup.subgroup,
                    Subject.name,
                    ScheduleTeacher.name,
                )
                .join(LessonGroup, LessonGroup.lesson_id == Lesson.id)
                .join(UniversityGroup, UniversityGroup.id == LessonGroup.group_id)
                .join(Subject, Subject.id == Lesson.subject_id)
                .outerjoin(ScheduleTeacher, ScheduleTeacher.id == Lesson.teacher_id)
                .where(
                    Lesson.semester_id == semester.id,
                    or_(
                        LessonGroup.group_id.in_(list(groups.values())),
                        Lesson.teacher_id.in_(teacher_ids),
                    ),
                )
            )
            for lesson, title, sub, subject, teacher in await self._execute(stmt):
                event = Event(
                    lesson.day,
                    lesson.start,
                    lesson.end,
                    lesson.first,
                    lesson.last,
                    subject,
                    teacher or "",
                    lesson.kind,
                    lesson.room,
                )
                existing[title].add((event, sub))
                ids[event, title, sub] = lesson.id

        return existing, ids

    async def _synchronize(
        self,
        semester_id: int,
        files: list[ScheduleImportFile],
        report: ImportReport,
        groups: dict[str, int],
        subjects: dict[str, Subject],
        teachers: dict[str, ScheduleTeacher],
        incoming: dict[str, Entries],
        existing: dict[str, Entries],
        ids: dict[tuple[Event, str, str], int],
    ) -> None:
        session = self._session
        shared = {event: id for (event, _, _), id in ids.items() if event.shared}
        new_events = []
        pending: list[dict] = []
        for file, review in zip(files, report.files, strict=True):
            group = review.group
            file.group_id = groups[group]
            file.version = review.version
            if incoming[group] == existing.get(group, set()):
                continue
            file.version += 1
            review.version = file.version
            await session.execute(
                delete(LessonGroup).where(
                    LessonGroup.group_id == file.group_id,
                    LessonGroup.lesson_id.in_(
                        select(Lesson.id).where(Lesson.semester_id == semester_id)
                    ),
                )
            )
            for event, sub in sorted(incoming[group]):
                lesson_id = (
                    shared.get(event) if event.shared else ids.get((event, group, sub))
                )
                if lesson_id is None:
                    new_events.append(
                        dict(
                            semester_id=semester_id,
                            subject_id=subjects[normalize(event.subject)].id,
                            teacher_id=teachers[normalize(event.teacher)].id
                            if event.teacher
                            else None,
                            day=event.day,
                            start=event.start,
                            end=event.end,
                            first=event.first,
                            last=event.last,
                            kind=event.kind,
                            format="IN_PERSON" if event.room else "REMOTE",
                            room=event.room,
                        )
                    )
                    # Negative references point into the ordered bulk insert result.
                    lesson_id = -len(new_events)
                    if event.shared:
                        shared[event] = lesson_id
                pending.append(
                    dict(
                        lesson_id=lesson_id,
                        subgroup=sub,
                        group_id=file.group_id,
                        file_id=file.id,
                    )
                )
        if new_events:
            created = (
                await session.scalars(
                    insert(Lesson).returning(Lesson.id, sort_by_parameter_order=True),
                    new_events,
                )
            ).all()
            report.created_lessons = len(created)
            for entry in pending:
                if entry["lesson_id"] < 0:
                    entry["lesson_id"] = created[-entry["lesson_id"] - 1]
        if pending:
            await session.execute(insert(LessonGroup), pending)
        removed = await session.scalars(
            delete(Lesson)
            .where(
                Lesson.semester_id == semester_id,
                ~select(LessonGroup.id)
                .where(LessonGroup.lesson_id == Lesson.id)
                .exists(),
            )
            .returning(Lesson.id)
        )
        report.deleted_lessons = len(removed.all())

    async def personal(
        self, user: UserResponse, start: date, end: date
    ) -> PersonalSchedule:
        if user.role == UserRole.TEACHER:
            assignments = select(
                ScheduleTeacherSubject.teacher_id, ScheduleTeacherSubject.subject_id
            ).where(ScheduleTeacherSubject.user_id == user.id)
            return await self._calendar(
                start,
                end,
                tuple_(Lesson.teacher_id, Lesson.subject_id).in_(assignments),
                teaching=True,
            )
        if user.university_group_id is None:
            raise InvalidInput("Учебная группа не назначена")
        return await self.group_schedule(user.university_group_id, start, end)

    async def scheduled_group_ids(self, year: int, term: Term) -> list[int]:
        stmt = (
            select(LessonGroup.group_id)
            .join(Lesson, Lesson.id == LessonGroup.lesson_id)
            .join(AcademicSemester, AcademicSemester.id == Lesson.semester_id)
            .where(AcademicSemester.year == year, AcademicSemester.term == term)
            .distinct()
            .order_by(LessonGroup.group_id)
        )
        return list((await self._execute(stmt)).scalars())

    async def group_schedule(
        self, group_id: int, start: date, end: date
    ) -> PersonalSchedule:
        return await self._calendar(start, end, LessonGroup.group_id == group_id)

    async def _calendar(
        self,
        start: date,
        end: date,
        scope: ColumnElement[bool],
        *,
        teaching: bool = False,
    ) -> PersonalSchedule:
        if end < start:
            raise InvalidInput("Дата окончания раньше начала периода")
        stmt = (
            select(
                Lesson,
                Subject.name,
                ScheduleTeacher.name,
                UniversityGroup.title,
                LessonGroup.subgroup,
            )
            .join(Subject, Subject.id == Lesson.subject_id)
            .outerjoin(ScheduleTeacher, ScheduleTeacher.id == Lesson.teacher_id)
            .join(LessonGroup, LessonGroup.lesson_id == Lesson.id)
            .join(UniversityGroup, UniversityGroup.id == LessonGroup.group_id)
            .where(scope)
        )
        rows = await self._execute(
            stmt.where(Lesson.day.between(start, end)).order_by(
                Lesson.day,
                Lesson.start,
                Lesson.end,
                LessonGroup.subgroup,
                UniversityGroup.title,
            )
        )
        lessons: dict[tuple[int, str], CalendarLesson] = {}
        for lesson, subject, teacher, group, subgroup in rows:
            key = (lesson.id, "" if teaching else subgroup)
            if key not in lessons:
                lessons[key] = CalendarLesson(
                    lesson.id,
                    lesson.day,
                    f"{lesson.start:%H:%M}",
                    f"{lesson.end:%H:%M}",
                    lesson.first,
                    lesson.last,
                    subject,
                    teacher or "Преподаватель не указан",
                    lesson.kind,
                    lesson.format,
                    lesson.room,
                    "" if teaching else subgroup,
                    [],
                )
            if teaching:
                lessons[key].groups.append(
                    f"{group} ({subgroup})" if subgroup else group
                )
        available = (
            bool(lessons) or (await self._execute(select(stmt.exists()))).scalar_one()
        )
        return PersonalSchedule(available, list(lessons.values()))
