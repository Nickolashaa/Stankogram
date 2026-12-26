from io import BytesIO

from openpyxl import Workbook

HEADERS = ("Фамилия", "Имя", "Отчество", "Почта", "Роль", "Группа")


def spreadsheet(*rows, headers=HEADERS):
    workbook = Workbook()
    sheet = workbook.worksheets[0]
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
    data = BytesIO()
    workbook.save(data)
    workbook.close()
    return data.getvalue()
