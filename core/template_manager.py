from pathlib import Path
from docx import Document


class TemplateManager:
    """Version 1.0 DOCX template loader."""

    def __init__(self, template_path: str | Path):
        self.template_path = Path(template_path)

    def validate_template(self):
        if self.template_path.suffix.lower() != ".docx":
            raise ValueError("Version 1.0 supports .docx templates only.")
        if not self.template_path.is_file():
            raise FileNotFoundError(f"Template not found: {self.template_path}")
        try:
            Document(str(self.template_path))
        except Exception as exc:
            raise ValueError(f"Unable to open DOCX template: {exc}") from exc
        return True

    def load_fresh_document(self):
        self.validate_template()
        # Always reload the original template for each student.
        return Document(str(self.template_path))
