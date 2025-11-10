from openpyxl import Workbook, load_workbook
from pathlib import Path

class ExcelStorage:
    def __init__(self, filename="parsed_results.xlsx"):
        self.filename = Path(filename)

    def save(self, data: dict):
        if not data:
            return

        if self.filename.exists():
            wb = load_workbook(self.filename)
            ws = wb.active
        else:
            wb = Workbook()
            ws = wb.active
            ws.append(list(data.keys()))

        headers = [cell.value for cell in ws[1]]
        new_keys = [k for k in data.keys() if k not in headers]
        if new_keys:
            for k in new_keys:
                headers.append(k)
                ws.cell(row=1, column=len(headers)).value = k

        row = [data.get(col, "") for col in headers]
        ws.append(row)

        wb.save(self.filename)
