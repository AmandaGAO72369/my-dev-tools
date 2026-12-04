from pathlib import Path
from models.generation_result import GenerationItemResult, GenerationSummary
from core.filename_generator import FilenameGenerator
from core.template_manager import TemplateManager
from core.content_processor import ContentProcessor


class DocumentGenerator:
    def __init__(
        self,
        template_manager: TemplateManager,
        content_processor: ContentProcessor | None = None,
        filename_generator: FilenameGenerator | None = None,
    ):
        self.template_manager = template_manager
        self.content_processor = content_processor or ContentProcessor()
        self.filename_generator = filename_generator or FilenameGenerator()

    def generate(self, records, output_folder: str | Path, progress_callback=None):
        output_folder = Path(output_folder)
        output_folder.mkdir(parents=True, exist_ok=True)
        results = []
        total = len(records)

        for index, student in enumerate(records, start=1):
            record = student.as_dict() if hasattr(student, "as_dict") else dict(student)
            name = str(record.get("name", "")).strip()
            source_row = getattr(student, "source_row", index + 1)

            try:
                filename = self.filename_generator.generate(name)
                output_path = self.filename_generator.unique_path(
                    output_folder, filename
                )
                document = self.template_manager.load_fresh_document()
                self.content_processor.process_document(
                    document,
                    record,
                    {"source_row": source_row, "index": index, "total": total},
                )
                document.save(str(output_path))
                results.append(
                    GenerationItemResult(
                        source_row, name, output_path, True, "Generated successfully"
                    )
                )
            except Exception as exc:
                results.append(
                    GenerationItemResult(
                        source_row, name, None, False, str(exc)
                    )
                )

            if progress_callback:
                progress_callback(index, total, name)

        return GenerationSummary(results)
