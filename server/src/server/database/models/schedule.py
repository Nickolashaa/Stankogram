from datetime import date, time

from sqlalchemy import ForeignKey, ForeignKeyConstraint, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from ..connection import Base, Model


class Subject(Base):
    __tablename__ = "subjects"

    name: Mapped[str]
    normalized: Mapped[str] = mapped_column(unique=True)


class ScheduleTeacher(Base):
    __tablename__ = "schedule_teachers"

    name: Mapped[str]
    normalized: Mapped[str] = mapped_column(unique=True)


class ScheduleTeacherSubject(Model):
    __tablename__ = "schedule_teacher_subjects"
    __table_args__ = (Index("ix_schedule_teacher_subjects_user_id", "user_id"),)

    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("schedule_teachers.id"), primary_key=True
    )
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), primary_key=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )


class AcademicSemester(Base):
    __tablename__ = "academic_semesters"
    __table_args__ = (UniqueConstraint("year", "term"),)

    year: Mapped[int]
    term: Mapped[str]


class ScheduleImport(Base):
    __tablename__ = "schedule_imports"

    admin_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    year: Mapped[int]
    term: Mapped[str]
    status: Mapped[str]
    revision: Mapped[int]
    report: Mapped[dict] = mapped_column(JSONB)


class ScheduleImportFile(Base):
    __tablename__ = "schedule_import_files"
    __table_args__ = (
        Index("ix_schedule_import_files_import_id", "import_id"),
        Index("ix_schedule_import_files_group_id", "group_id"),
    )

    import_id: Mapped[int] = mapped_column(ForeignKey("schedule_imports.id"))
    filename: Mapped[str]
    checksum: Mapped[str]
    group_id: Mapped[int | None] = mapped_column(
        ForeignKey("university_groups.id", ondelete="SET NULL")
    )
    parsed: Mapped[dict] = mapped_column(JSONB)
    version: Mapped[int]


class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (
        ForeignKeyConstraint(
            ["teacher_id", "subject_id"],
            [
                "schedule_teacher_subjects.teacher_id",
                "schedule_teacher_subjects.subject_id",
            ],
        ),
        Index("ix_lessons_day", "day"),
        Index("ix_lessons_semester_date", "semester_id", "day"),
        Index("ix_lessons_teacher_date", "teacher_id", "day"),
    )

    semester_id: Mapped[int] = mapped_column(ForeignKey("academic_semesters.id"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    teacher_id: Mapped[int | None]
    day: Mapped[date]
    start: Mapped[time]
    end: Mapped[time]
    first: Mapped[int]
    last: Mapped[int]
    kind: Mapped[str]
    format: Mapped[str]
    room: Mapped[str]


class LessonGroup(Base):
    __tablename__ = "lesson_groups"
    __table_args__ = (
        Index("ix_lesson_groups_group_id", "group_id"),
        UniqueConstraint("lesson_id", "group_id", "subgroup"),
    )

    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"))
    group_id: Mapped[int] = mapped_column(
        ForeignKey("university_groups.id", ondelete="CASCADE")
    )
    subgroup: Mapped[str]
    file_id: Mapped[int] = mapped_column(ForeignKey("schedule_import_files.id"))
