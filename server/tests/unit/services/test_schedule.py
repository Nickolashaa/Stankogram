from collections import Counter
from datetime import date
from pathlib import Path

import pytest

from server.services.schedule.parser import Term, expand, parse_pdf, parse_record
from server.services.schedule.schemas import TeacherAccount
from server.services.schedule.service import matches

FIXTURES = Path(__file__).parents[2] / "fixtures" / "schedule"
ORIGINALS = Path(__file__).parents[4] / "dev" / "Примеры расписаний"


@pytest.mark.parametrize(
    ("signature", "expected"),
    [
        ("Семёнов", [1, 2, 3]),
        (" СЕМЕНОВ   И. ", [1, 2]),
        ("Семёнов И. П.", [1, 2]),
        ("СемёновИ.П.", [1, 2]),
        ("СемёновИП", [1]),
        ("Семёнов И.В.", [2]),
        ("Семёнов Иван", [1]),
        ("Семенов Иван Петрович", [1]),
        ("Семенов А.П.", []),
        ("Семёнова", []),
        ("Семёнова И.", []),
        ("Семён", []),
    ],
)
def test_teacher_candidates(signature, expected):
    accounts = [
        TeacherAccount(1, "Семёнов Иван Петрович", "ivan@example.com"),
        TeacherAccount(2, "Семенов Илья", "ilya@example.com"),
        TeacherAccount(3, "Семёнов Пётр Иванович", "petr@example.com"),
    ]
    assert [a.id for a in accounts if matches(signature, a)] == expected


@pytest.mark.parametrize("folder", [FIXTURES, ORIGINALS])
def test_control_totals(folder):
    if folder == ORIGINALS and not folder.exists():
        pytest.skip("Local source PDFs")
    files = sorted(folder.rglob("*.pdf"))
    groups = []
    for path in files:
        result = parse_pdf(path.read_bytes(), 2026, Term.AUTUMN)
        if path.name.startswith("rasp_") or path.name == "7.pdf":
            assert "преподавателя" in result.error
        else:
            assert not result.error
            groups.append(result)
    assert len(files) == (7 if folder == FIXTURES else 12)
    assert [(len(g.records), sum(len(r.dates) for r in g.records)) for g in groups] == [
        (28, 196),
        (30, 192),
        (31, 192),
        (32, 192),
        (23, 163),
        (41, 248),
    ]
    rows = [r for g in groups for r in g.records]
    assert all(not r.error for r in rows)
    assert len({r.subject for r in rows}) == 22
    assert len({r.teacher for r in rows if r.teacher}) == 30
    assert {"240(а)", "0806", "501-7", "Фрезер С/З 1", "313", ""} <= {
        r.room for r in rows
    }
    assert any(not r.teacher for r in rows)
    assert any(r.teacher in ("Пример Имя", "Юсеф Фарах") for r in rows)
    events = Counter(
        (d, r.first, r.last, r.subject, r.teacher, r.kind, r.room)
        for r in rows
        for d in r.dates
    )
    assert Counter(events.values()) == {1: 815, 4: 92}
    signature = "Волкова Г.Д." if folder == ORIGINALS else "Примерова Г.Д."
    assert [
        count
        for (day, _, _, _, teacher, kind, _), count in events.items()
        if day == date(2026, 9, 3) and teacher == signature and kind == "LECTURE"
    ] == [4]
    group = groups[-1]
    labs = [r for r in group.records if r.kind == "LABORATORY"]
    single = [r for r in labs if r.first == r.last]
    assert single and all(r.first == 7 for r in single)
    assert group.times[6][0].isoformat() == "19:40:00"
    assert group.times[6][1].isoformat() == "21:10:00"
    double = [r for r in labs if date(2026, 10, 1) in r.dates]
    assert {r.subgroup for r in double} == {"А", "Б"}
    for r in double:
        assert group.times[r.first - 1][0].isoformat() == "15:50:00"
        assert group.times[r.last - 1][1].isoformat() == "19:30:00"


def test_invalid_files_and_dates():
    assert parse_pdf(b"bad", 2026, Term.AUTUMN).error
    wrong = parse_pdf((FIXTURES / "6.pdf").read_bytes(), 2025, Term.AUTUMN)
    assert all("день недели" in r.error for r in wrong.records)
    with pytest.raises(ValueError, match="семестра"):
        expand("01.09", 2026, Term.SPRING, 1)
    assert len(expand("21.10, 11.11-09.12 ч.н., 11.11", 2026, Term.AUTUMN, 2)) == 4
    record = parse_record(
        "Основы Web- технологий. Лекция. 0804(КК). [01.09]", 1, 1, 1, 2026, Term.AUTUMN
    )
    assert record.room == "0804(КК)" and record.subject == "Основы Web-технологий"


def test_conflicts_and_parallel_subgroups():
    from dataclasses import replace
    from datetime import time

    from server.services.schedule.comparison import Event, check_overlaps
    from server.services.schedule.schemas import GroupReview

    lab = Event(
        date(2026, 10, 1),
        time(15, 50),
        time(19, 30),
        5,
        6,
        "Тест",
        "Автор А.А.",
        "LABORATORY",
        "",
    )
    seminar = replace(lab, kind="SEMINAR", teacher="Автор Б.Б.", start=time(18))
    review = GroupReview(1, "group.pdf", "А", None, 0, [])
    incoming = {"А": {(lab, "А"), (seminar, "Б")}}
    check_overlaps([review], incoming, {}, {})
    assert not review.conflicts
    check_overlaps([review], incoming, {"Б": {(lab, "")}}, {})
    assert len(review.conflicts) == 1
    review.conflicts.clear()
    check_overlaps([review], incoming, {}, {lab.assignment: 1, seminar.assignment: 1})
    assert len(review.conflicts) == 1
    for subgroup in ("", "А"):
        review.conflicts.clear()
        check_overlaps([review], {"А": {(lab, "А"), (seminar, subgroup)}}, {}, {})
        assert len(review.conflicts) == 1

    other = replace(lab, subject="Физика")
    review.conflicts.clear()
    overlapping = {"А": {(lab, "А"), (other, "Б")}}
    check_overlaps([review], overlapping, {}, {lab.assignment: 1, other.assignment: 2})
    assert not review.conflicts
    check_overlaps([review], overlapping, {}, {lab.assignment: 1, other.assignment: 1})
    assert len(review.conflicts) == 1
