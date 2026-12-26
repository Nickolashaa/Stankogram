import pytest

from server.config import settings
from server.services.auth import AuthService
from server.services.exceptions import InvalidInput
from server.utils.xlsx import read_rows
from tests.helpers.xlsx import spreadsheet

ROW = ("Smith", " Alice ", "", "a@example.com", "Студент")


def test_read_rows_pads_trims_and_ignores_extra_columns():
    content = spreadsheet((" a ", None, 2.0, "ignored"), headers=("short",))
    assert list(read_rows(content, 3)) == [["short", "", ""], ["a", "", "2"]]


def test_import_skips_blank_rows_and_normalizes_optional_fields():
    (row,) = AuthService._read_import_rows(spreadsheet((), ROW))
    assert (row.surname, row.name) == ("Smith", "Alice")
    assert row.patronymic is row.university_group is None
    assert AuthService._validate_import_row(row) is None


@pytest.mark.parametrize(
    "content,error",
    [
        (b"not a workbook", "формата xlsx"),
        (spreadsheet(headers=("wrong",)), "Первая строка"),
        (
            spreadsheet(
                headers=("Имя", "Фамилия", "Отчество", "Почта", "Роль", "Группа")
            ),
            "Фамилия, Имя, Отчество",
        ),
        (spreadsheet(), "нет ни одного"),
    ],
)
def test_rejects_invalid_files(content, error):
    with pytest.raises(InvalidInput, match=error):
        AuthService._read_import_rows(content)


@pytest.mark.parametrize(
    "limit,maximum",
    [
        ("USERS_IMPORT_MAX_FILE_SIZE", 10),
        ("USERS_IMPORT_MAX_ROWS", 1),
        ("USERS_IMPORT_MAX_SCAN_ROWS", 2),
    ],
)
def test_import_limits(monkeypatch, limit, maximum):
    monkeypatch.setattr(settings, limit, maximum)
    with pytest.raises(InvalidInput, match="больше"):
        AuthService._read_import_rows(spreadsheet(ROW, (), ROW))


@pytest.mark.parametrize(
    "field,value,error",
    [
        ("name", "", "имя"),
        ("surname", "", "фамилия"),
        ("email", "", "почта"),
        ("email", "invalid", "формат"),
        ("role", "", "роль"),
        ("role", "unknown", "Неизвестная"),
        ("patronymic", "x" * (settings.USERS_IMPORT_MAX_VALUE_LEN + 1), "длиннее"),
    ],
)
def test_import_row_validation(field, value, error):
    (row,) = AuthService._read_import_rows(spreadsheet(ROW))
    setattr(row, field, value)
    reason = AuthService._validate_import_row(row)
    assert reason and error in reason
