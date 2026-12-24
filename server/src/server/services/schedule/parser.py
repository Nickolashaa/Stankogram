import re
from datetime import date, time, timedelta
from enum import StrEnum
from io import BytesIO

import pdfplumber
from pydantic import BaseModel

DAYS = ("Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота")
KINDS = {"Лекция": "LECTURE", "Семинар": "SEMINAR", "Лабораторная": "LABORATORY"}


class Term(StrEnum):
    SPRING = "SPRING"
    AUTUMN = "AUTUMN"


def clean(value: str) -> str:
    return re.sub(r"-\s+", "-", " ".join(value.split()))


def normalize(value: str) -> str:
    return clean(value).casefold()


def expand(rule: str, year: int, term: Term, weekday: int) -> list[date]:
    def parse(value: str) -> date:
        day, month = map(int, value.split("."))
        try:
            result = date(year, month, day)
        except ValueError:
            raise ValueError(f"Некорректная дата {value}") from None
        if (month >= 8) != (term == Term.AUTUMN):
            raise ValueError(f"Дата {value} вне выбранного семестра")
        if result.weekday() != weekday:
            raise ValueError(f"{result:%d.%m.%Y} — другой день недели. Проверьте год")
        return result

    dates = set()
    for part in re.sub(r"\s", "", rule).split(","):
        match = re.fullmatch(r"(\d\d\.\d\d)(?:-(\d\d\.\d\d)([кч])\.н\.)?", part)
        if not match:
            raise ValueError(f"Не удалось разобрать даты [{rule}]")
        start, end, frequency = match.groups()
        current = parse(start)
        until = parse(end) if end else current
        step = 14 if frequency == "ч" else 7
        if until < current or (until - current).days % step:
            raise ValueError(f"Проверьте границы диапазона {part}")
        while current <= until:
            dates.add(current)
            if current == until:
                break
            current += timedelta(days=step)
    return sorted(dates)


class Record(BaseModel):
    day: int
    first: int
    last: int
    raw: str
    subject: str = ""
    teacher: str = ""
    kind: str = ""
    subgroup: str = ""
    room: str = ""
    rule: str = ""
    dates: list[date] = []
    error: str = ""

    def validate_record(self, year: int, term: Term) -> None:
        self.dates = []
        self.error = ""
        try:
            if not (0 <= self.day < 6 and 1 <= self.first <= self.last <= 8):
                raise ValueError("Проверьте день и номера пар")
            if (
                not self.subject
                or self.kind not in KINDS.values()
                or self.subgroup not in ("", "А", "Б")
            ):
                raise ValueError("Проверьте предмет, тип и подгруппу")
            self.dates = expand(self.rule, year, term, self.day)
        except ValueError as exc:
            self.error = str(exc)


class ParsedFile(BaseModel):
    group: str = ""
    times: list[tuple[time, time]] = []
    records: list[Record] = []
    error: str = ""


def parse_record(
    raw: str, day: int, first: int, last: int, year: int, term: Term
) -> Record:
    record = Record(raw=raw, day=day, first=first, last=last)
    match = re.fullmatch(
        r"([^.\[\]]+)\.\s*(.*?)\b(Лекция|Семинар|Лабораторная)\.\s*"
        r"(?:\(([АБ])\)\.\s*)?([^\[\]]*?)\.\s*\[([^\[\]]+)\]",
        clean(raw),
    )
    if (
        not match
        or re.search(r"[\[\]]", match[2])
        or re.match(r"\([^)]*\)\.", match[5])
        or re.search(r"(?:Лекция|Лабораторная|Семинар)\.", match[5])
    ):
        record.error = "Не удалось разобрать запись. Заполните поля по оригиналу"
        return record
    subject, teacher, kind, subgroup, room, rule = match.groups()
    record.subject = subject.strip()
    record.teacher = teacher.strip()
    record.kind = KINDS[kind]
    record.subgroup = subgroup or ""
    record.room = room.strip()
    record.rule = rule
    record.validate_record(year, term)
    return record


def parse_pdf(content: bytes, year: int, term: Term) -> ParsedFile:
    if not content.startswith(b"%PDF-"):
        return ParsedFile(error="Ожидается файл PDF")
    try:
        with pdfplumber.open(BytesIO(content)) as pdf:
            if len(pdf.pages) != 1:
                return ParsedFile(error="Нужна одна страница с расписанием группы")
            return _read_page(pdf.pages[0], year, term)
    except Exception:
        # Corrupt streams, encrypted documents and unsupported table layouts.
        return ParsedFile(error="Не удалось прочитать PDF или структуру таблицы")


def _read_page(page, year: int, term: Term) -> ParsedFile:
    if not page.chars:
        return ParsedFile(error="Нет текстового слоя. Сканы не поддерживаются")
    tables = page.find_tables()
    if len(tables) != 1:
        return ParsedFile(error="Не найдена единая таблица расписания")
    table = tables[0]
    title = clean(page.crop((0, 0, page.width, table.bbox[1])).extract_text())
    if not re.fullmatch(r"[А-ЯЁA-Z]+(?:-\w+)*-\d+(?:\(\d+\))?", title):
        return ParsedFile(error=f"Расписание преподавателя не поддерживается ({title})")
    parsed = ParsedFile(group=re.sub(r"\(\d+\)$", "", title))
    rows = table.extract(x_tolerance=1, y_tolerance=1)
    header = table.rows[0].cells
    if len(header) != 9 or not all(header):
        return ParsedFile(error="Ожидается таблица из восьми пар")
    boundaries = [box[0] for box in header[1:]] + [header[-1][2]]
    for value in rows[0][1:]:
        start, end = (time.fromisoformat(s.strip().zfill(5)) for s in value.split("-"))
        if start >= end or (parsed.times and start < parsed.times[-1][1]):
            return ParsedFile(error="Неверное время пар")
        parsed.times.append((start, end))
    day = -1
    # The first column spans all the split rows of the corresponding day.
    # Require complete tiling so a broken border cannot silently drop a lesson.
    area = 0
    for boxes, texts in zip(table.rows[1:], rows[1:], strict=True):
        if boxes.cells[0]:
            day += 1
            label = "".join(texts[0].split())
            if day >= 6 or DAYS[day] not in (label, label[::-1]):
                return ParsedFile(error="Не удалось определить дни недели")
            day_bottom = boxes.cells[0][3]
        for box, value in zip(boxes.cells[1:], texts[1:], strict=True):
            if box is None:
                continue
            left, top, right, bottom = box
            if day < 0 or bottom > day_bottom:
                return ParsedFile(error="Не удалось определить границы дня")
            area += (right - left) * (bottom - top)
            first, last = boundaries.index(left) + 1, boundaries.index(right)
            for raw in re.split(r"(?<=\])", value):
                if raw.strip():
                    parsed.records.append(
                        parse_record(raw.strip(), day, first, last, year, term)
                    )
    expected = (boundaries[-1] - boundaries[0]) * (table.bbox[3] - header[1][3])
    if day != 5 or abs(area - expected) > 0.1 or not parsed.records:
        parsed.error = "Неполная или пустая таблица расписания"
    return parsed
