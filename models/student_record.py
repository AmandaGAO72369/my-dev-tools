from dataclasses import dataclass
from typing import Any


@dataclass
class StudentRecord:
    name: str
    values: dict[str, Any]
    source_row: int

    def as_dict(self) -> dict[str, Any]:
        result = dict(self.values)
        result["name"] = self.name
        return result
