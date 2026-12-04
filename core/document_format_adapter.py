from abc import ABC, abstractmethod
from pathlib import Path


class DocumentFormatAdapter(ABC):
    """Future abstraction for reading/converting different Word formats."""

    @abstractmethod
    def to_editable_docx(self, source_path: Path) -> Path:
        """Return a DOCX path that python-docx can edit."""
        raise NotImplementedError


class LegacyDocAdapter(DocumentFormatAdapter):
    """
    Reserved extension point for legacy .doc support.

    Version 1.0 intentionally does not implement conversion. A later release
    may implement this with LibreOffice or another approved conversion service.
    """

    def to_editable_docx(self, source_path: Path) -> Path:
        raise NotImplementedError(
            "Legacy .doc conversion is not supported in version 1.0."
        )
