from collections import defaultdict
from dataclasses import dataclass
from datetime import date, time

from .parser import DAYS, ParsedFile
from .schemas import GroupReview

type TeacherSubject = tuple[str, str]


@dataclass(frozen=True, order=True)
class Event:
    day: date
    start: time
    end: time
    first: int
    last: int
    subject: str
    teacher: str
    kind: str
    room: str

    @property
    def assignment(self) -> TeacherSubject:
        return self.teacher, self.subject

    @property
    def shared(self) -> bool:
        return self.kind == "LECTURE" and bool(self.teacher)

    def label(self, subgroup: str) -> str:
        kind = {
            "LECTURE": "Лекция",
            "SEMINAR": "Семинар",
            "LABORATORY": "Лабораторная",
        }[self.kind]
        return " · ".join(
            filter(
                None,
                [
                    f"{self.day:%d.%m} {self.start:%H:%M}–{self.end:%H:%M}",
                    self.subject,
                    kind,
                    subgroup,
                    self.teacher,
                    self.room or "Дистанционно",
                ],
            )
        )


type Entries = set[tuple[Event, str]]


def expand_file(data: ParsedFile, review: GroupReview) -> Entries:
    entries: Entries = set()
    for row in data.records:
        if row.error:
            review.errors.append(f"{DAYS[row.day]}, пара {row.first} — {row.error}")
            continue
        if not row.teacher:
            review.warnings.append(
                f"{DAYS[row.day]}, пара {row.first} — {row.subject}. "
                "Преподаватель не указан"
            )
        for day in row.dates:
            event = Event(
                day,
                data.times[row.first - 1][0],
                data.times[row.last - 1][1],
                row.first,
                row.last,
                row.subject,
                row.teacher,
                row.kind,
                row.room,
            )
            entry = (event, row.subgroup)
            if entry in entries:
                review.warnings.append("Повтор записи — " + event.label(row.subgroup))
            entries.add(entry)
    review.total = len(entries)
    return entries


def compare(review: GroupReview, old: Entries, new: Entries) -> None:
    added = new - old
    removed = old - new
    # Match edits by date, first period and subgroup. A move appears as -/+.
    slots = {(e.day, e.first, s): (e, s) for e, s in sorted(removed)}
    for entry in sorted(added):
        event, subgroup = entry
        previous = slots.pop((event.day, event.first, subgroup), None)
        if previous:
            removed.remove(previous)
            added.remove(entry)
            review.changed += 1
            review.differences.append(
                previous[0].label(subgroup) + " → " + event.label(subgroup)
            )
    review.added = len(added)
    review.removed = len(removed)
    if old:
        review.differences.extend("+ " + e.label(s) for e, s in sorted(added))
        review.differences.extend("− " + e.label(s) for e, s in sorted(removed))


def check_overlaps(
    files: list[GroupReview],
    incoming: dict[str, Entries],
    existing: dict[str, Entries],
    links: dict[TeacherSubject, int | None],
) -> None:
    by_day = defaultdict(list)
    reports = {f.group: f for f in files}
    for group, entries in (existing | incoming).items():
        for event, subgroup in entries:
            by_day[event.day].append((event, group, subgroup))
    for day in sorted(by_day):
        active = []
        for event, group, sub in sorted(by_day[day]):
            active = [item for item in active if item[0].end > event.start]
            for other, title, part in active:
                if title not in reports and group not in reports:
                    continue
                same_group = group == title and (not sub or not part or sub == part)
                account = links.get(event.assignment)
                same_teacher = event.teacher and (
                    event.assignment == other.assignment
                    or (account is not None and account == links.get(other.assignment))
                )
                if not same_group and (
                    not same_teacher or (event.shared and event == other)
                ):
                    continue
                reason = "Группа" if same_group else "Преподаватель"
                message = (
                    f"{reason} — {group} {event.label(sub)} "
                    f"/ {title} {other.label(part)}"
                )
                for name in {title, group}:
                    if name in reports:
                        reports[name].conflicts.append(message)
            active.append((event, group, sub))
