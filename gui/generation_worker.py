from PySide6.QtCore import QThread, Signal
from core.document_generator import DocumentGenerator
from core.template_manager import TemplateManager
from core.content_processor import ContentProcessor
from core.filename_generator import FilenameGenerator


class GenerationWorker(QThread):
    progress = Signal(int, int, str)
    finished_summary = Signal(object)
    failed = Signal(str)

    def __init__(self, template_path, output_folder, suffix, records):
        super().__init__()
        self.template_path = template_path
        self.output_folder = output_folder
        self.suffix = suffix
        self.records = records

    def run(self):
        try:
            generator = DocumentGenerator(
                TemplateManager(self.template_path),
                ContentProcessor(),  # No content transformations in Phase 1.
                FilenameGenerator(self.suffix),
            )
            summary = generator.generate(
                self.records,
                self.output_folder,
                lambda current, total, name: self.progress.emit(
                    current, total, name
                ),
            )
            self.finished_summary.emit(summary)
        except Exception as exc:
            self.failed.emit(str(exc))
