from dataclasses import dataclass, field
from datetime import date

from pydantic import TypeAdapter


@dataclass
class TeacherAccount:
    id: int
    name: str
    email: str


@dataclass
class TeacherMatch:
    id: int | None
    name: str
    user_id: int | None
    candidates: list[int]
    previous_user_id: int | None
    subject: str
    subject_id: int | None
    is_new: bool


@dataclass
class ScheduleRecord:
    raw: str
    day: int
    first: int
    last: int
    subject: str
    teacher: str
    kind: str
    room: str
    subgroup: str
    rule: str
    error: str


@dataclass
class GroupReview:
    file_id: int
    filename: str
    group: str
    group_id: int | None
    version: int
    records: list[ScheduleRecord]
    total: int = 0
    added: int = 0
    changed: int = 0
    removed: int = 0
    differences: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)


@dataclass
class ImportReport:
    id: int
    revision: int
    files: list[GroupReview]
    new_subjects: list[str]
    new_groups: list[str]
    teachers: list[TeacherMatch]
    created_lessons: int = 0
    deleted_lessons: int = 0


report_adapter = TypeAdapter(ImportReport)


@dataclass
class CalendarLesson:
    id: int
    day: date
    start: str
    end: str
    first: int
    last: int
    subject: str
    teacher: str
    kind: str
    format: str
    room: str
    subgroup: str
    groups: list[str]


@dataclass
class PersonalSchedule:
    available: bool
    lessons: list[CalendarLesson]
