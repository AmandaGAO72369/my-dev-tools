from pathlib import Path
from core.filename_generator import FilenameGenerator


def test_filename_generation_and_sanitization():
    generator = FilenameGenerator("Spring 2027")
    assert generator.generate("Jane Smith") == "Jane Smith_Spring 2027.docx"
    assert "/" not in generator.generate("A/B")


def test_unique_path(tmp_path: Path):
    generator = FilenameGenerator()
    existing = tmp_path / "Jane.docx"
    existing.touch()
    assert generator.unique_path(tmp_path, "Jane.docx").name == "Jane_2.docx"
