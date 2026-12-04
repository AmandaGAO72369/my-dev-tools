from docx import Document
from core.template_manager import TemplateManager
from core.document_generator import DocumentGenerator
from core.content_processor import ContentProcessor
from core.filename_generator import FilenameGenerator
from models.student_record import StudentRecord


def test_generates_one_fresh_docx_per_record(tmp_path):
    template = tmp_path / "template.docx"
    doc = Document()
    doc.add_paragraph("Template content")
    doc.save(template)

    output = tmp_path / "out"
    records = [
        StudentRecord("Alex", {"Name": "Alex"}, 2),
        StudentRecord("Sam", {"Name": "Sam"}, 3),
    ]
    generator = DocumentGenerator(
        TemplateManager(template),
        ContentProcessor(),
        FilenameGenerator("Test"),
    )
    summary = generator.generate(records, output)
    assert summary.succeeded == 2
    assert (output / "Alex_Test.docx").exists()
    assert (output / "Sam_Test.docx").exists()
    assert Document(output / "Alex_Test.docx").paragraphs[0].text == "Template content"
