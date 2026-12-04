from dataclasses import dataclass
from pathlib import Path


@dataclass
class GenerationItemResult:
    source_row: int
    student_name: str
    output_path: Path | None
    success: bool
    message: str


@dataclass
class GenerationSummary:
    results: list[GenerationItemResult]

    @property
    def succeeded(self) -> int:
        return sum(item.success for item in self.results)

    @property
    def failed(self) -> int:
        return sum(not item.success for item in self.results)
