from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from models.student_record import StudentRecord


class ExcelDataManager:
    """Reads worksheet headers and selected column values from an XLSX file."""

    def __init__(self, excel_path: str | Path):
        self.excel_path = Path(excel_path)
        self._workbook = None

    def load(self):
        if self.excel_path.suffix.lower() != ".xlsx":
            raise ValueError("Only .xlsx Excel files are supported in version 1.0.")
        if not self.excel_path.is_file():
            raise FileNotFoundError(f"Excel file not found: {self.excel_path}")
        self._workbook = load_workbook(
            self.excel_path, read_only=True, data_only=True
        )
        return self.get_sheet_names()

    def get_sheet_names(self) -> list[str]:
        if self._workbook is None:
            self.load()
        return list(self._workbook.sheetnames)

    def get_columns(self, sheet_name: str) -> list[str]:
        ws = self._get_sheet(sheet_name)
        first_row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), ())
        headers = []
        seen = {}
        for index, value in enumerate(first_row, start=1):
            label = str(value).strip() if value is not None else ""
            if not label:
                label = f"Column {get_column_letter(index)}"
            count = seen.get(label, 0) + 1
            seen[label] = count
            if count > 1:
                label = f"{label} ({count})"
            headers.append(label)
        return headers

    def _get_sheet(self, sheet_name: str):
        if self._workbook is None:
            self.load()
        if sheet_name not in self._workbook.sheetnames:
            raise ValueError(f"Worksheet not found: {sheet_name}")
        return self._workbook[sheet_name]

    def get_records(
        self, sheet_name: str, name_column: str, selected_columns: list[str]
    ) -> list[StudentRecord]:
        ws = self._get_sheet(sheet_name)
        headers = self.get_columns(sheet_name)
        if name_column not in headers:
            raise ValueError("The selected name column is not present.")
        columns = list(dict.fromkeys([name_column, *selected_columns]))
        indices = [headers.index(column) for column in columns]
        records = []

        for row_number, row in enumerate(
            ws.iter_rows(min_row=2, values_only=True), start=2
        ):
            name_value = row[headers.index(name_column)] if headers.index(name_column) < len(row) else None
            if name_value is None or not str(name_value).strip():
                continue

            values = {}
            for column, index in zip(columns, indices):
                value = row[index] if index < len(row) else None
                values[column] = value

            records.append(
                StudentRecord(
                    name=str(name_value).strip(),
                    values=values,
                    source_row=row_number,
                )
            )
        return records

    def close(self):
        if self._workbook is not None:
            self._workbook.close()
            self._workbook = None
