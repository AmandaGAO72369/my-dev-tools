from openpyxl import Workbook
from core.excel_data_manager import ExcelDataManager


def test_read_selected_columns(tmp_path):
    path = tmp_path / "students.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Students"
    ws.append(["Name", "Listening", "Speaking", "Reading", "Writing"])
    ws.append(["Alex", "L3", "L2", "L3", "L2"])
    ws.append([None, "L1", "L1", "L1", "L1"])
    wb.save(path)

    manager = ExcelDataManager(path)
    manager.load()
    headers = manager.get_columns("Students")
    records = manager.get_records("Students", "Name", ["Listening", "Reading"])
    assert headers[0] == "Name"
    assert len(records) == 1
    assert records[0].name == "Alex"
    assert records[0].values["Listening"] == "L3"
    manager.close()
