from pathlib import Path


class Validator:
    @staticmethod
    def validate_inputs(template_path, excel_path, output_folder, sheet_name,
                        name_column, selected_columns):
        template = Path(template_path)
        excel = Path(excel_path)
        output = Path(output_folder)

        if not template.is_file():
            raise ValueError("Please select an existing DOCX template.")
        if template.suffix.lower() != ".docx":
            raise ValueError("Version 1.0 accepts .docx templates only.")
        if not excel.is_file():
            raise ValueError("Please select an existing Excel file.")
        if excel.suffix.lower() != ".xlsx":
            raise ValueError("Please select an .xlsx workbook.")
        if not sheet_name:
            raise ValueError("Please select a worksheet.")
        if not name_column:
            raise ValueError("Please select the name column.")
        if not output:
            raise ValueError("Please select an output folder.")
        if not selected_columns:
            selected_columns = []
        return True
