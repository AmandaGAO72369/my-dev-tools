from dataclasses import dataclass
from pathlib import Path


@dataclass
class GenerationConfig:
    template_path: Path
    excel_path: Path
    sheet_name: str
    name_column: str
    selected_columns: list[str]
    suffix: str
    output_folder: Path
