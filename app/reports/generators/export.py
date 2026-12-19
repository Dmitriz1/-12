import csv
from io import BytesIO, StringIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

HEADERS = ["Категория", "Операций", "Сумма, ₽", "Средняя сумма, ₽"]


def generate_csv(rows):
    output = StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(HEADERS)
    yield "\ufeff" + output.getvalue()
    for row in rows:
        output.seek(0)
        output.truncate()
        category = row["category"]
        if category.lstrip().startswith(("=", "+", "-", "@")):
            category = "'" + category
        writer.writerow([category, row["count"], f'{row["total"]:.2f}', f'{row["average"]:.2f}'])
        yield output.getvalue()


def generate_excel(rows):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "По категориям"
    sheet.freeze_panes = "A2"
    sheet.append(HEADERS)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9E1F2")

    for index, row in enumerate(rows, start=2):
        sheet.append([row["category"], row["count"], row["total"], row["average"]])
        sheet.cell(index, 1).data_type = "s"
        for col in (3, 4):
            sheet.cell(index, col).number_format = "#,##0.00"

    for column in sheet.columns:
        width = max(len(str(cell.value)) for cell in column)
        sheet.column_dimensions[column[0].column_letter].width = min(width + 5, 65)

    output = BytesIO()
    workbook.save(output)
    return output.getvalue()
