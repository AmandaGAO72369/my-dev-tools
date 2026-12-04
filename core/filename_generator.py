import re
from pathlib import Path


class FilenameGenerator:
    INVALID_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')

    def __init__(self, suffix: str = ""):
        self.suffix = suffix.strip()

    def sanitize(self, value: str) -> str:
        cleaned = self.INVALID_CHARS.sub("_", str(value)).strip().rstrip(". ")
        cleaned = re.sub(r"\s+", " ", cleaned)
        return cleaned or "Unnamed"

    def generate(self, name: str) -> str:
        safe_name = self.sanitize(name)
        safe_suffix = self.sanitize(self.suffix) if self.suffix else ""
        stem = f"{safe_name}_{safe_suffix}" if safe_suffix else safe_name
        return f"{stem}.docx"

    def unique_path(self, output_folder: Path, filename: str) -> Path:
        candidate = output_folder / filename
        if not candidate.exists():
            return candidate
        stem, suffix = candidate.stem, candidate.suffix
        counter = 2
        while True:
            candidate = output_folder / f"{stem}_{counter}{suffix}"
            if not candidate.exists():
                return candidate
            counter += 1
