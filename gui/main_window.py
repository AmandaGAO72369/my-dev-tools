from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QComboBox, QListWidget,
    QListWidgetItem, QMessageBox, QProgressBar, QGroupBox, QPlainTextEdit,
    QAbstractItemView
)

from core.excel_data_manager import ExcelDataManager
from core.validator import Validator
from gui.generation_worker import GenerationWorker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Word Batch Generator 1.0")
        self.resize(760, 700)
        self.excel_manager = None
        self.headers = []
        self.records = []
        self.worker = None
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        intro = QLabel(
            "Generate one Word document for each person listed in an Excel workbook."
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)

        files_group = QGroupBox("1. Input files")
        files_form = QFormLayout(files_group)

        self.template_edit = QLineEdit()
        self.template_edit.setPlaceholderText("Select a .docx template")
        template_row = QHBoxLayout()
        template_row.addWidget(self.template_edit)
        template_btn = QPushButton("Browse...")
        template_btn.clicked.connect(self._browse_template)
        template_row.addWidget(template_btn)
        files_form.addRow("Word template:", template_row)

        self.excel_edit = QLineEdit()
        self.excel_edit.setPlaceholderText("Select an .xlsx workbook")
        excel_row = QHBoxLayout()
        excel_row.addWidget(self.excel_edit)
        excel_btn = QPushButton("Browse...")
        excel_btn.clicked.connect(self._browse_excel)
        excel_row.addWidget(excel_btn)
        files_form.addRow("Excel workbook:", excel_row)
        layout.addWidget(files_group)

        data_group = QGroupBox("2. Excel data")
        data_form = QFormLayout(data_group)
        self.sheet_combo = QComboBox()
        self.sheet_combo.currentTextChanged.connect(self._load_columns)
        data_form.addRow("Worksheet:", self.sheet_combo)

        self.name_combo = QComboBox()
        data_form.addRow("Name column (required):", self.name_combo)

        self.columns_list = QListWidget()
        self.columns_list.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        self.columns_list.setMinimumHeight(125)
        data_form.addRow("Additional columns (optional):", self.columns_list)

        preview_row = QHBoxLayout()
        self.preview_btn = QPushButton("Preview records")
        self.preview_btn.clicked.connect(self._preview_records)
        preview_row.addWidget(self.preview_btn)
        self.record_count_label = QLabel("No records loaded")
        preview_row.addWidget(self.record_count_label)
        preview_row.addStretch()
        data_form.addRow("", preview_row)
        layout.addWidget(data_group)

        output_group = QGroupBox("3. Output settings")
        output_form = QFormLayout(output_group)

        self.suffix_edit = QLineEdit("Generated")
        output_form.addRow("Filename suffix:", self.suffix_edit)

        self.output_edit = QLineEdit()
        self.output_edit.setPlaceholderText("Choose an output folder")
        output_row = QHBoxLayout()
        output_row.addWidget(self.output_edit)
        output_btn = QPushButton("Browse...")
        output_btn.clicked.connect(self._browse_output)
        output_row.addWidget(output_btn)
        output_form.addRow("Output folder:", output_row)
        layout.addWidget(output_group)

        self.preview_box = QPlainTextEdit()
        self.preview_box.setReadOnly(True)
        self.preview_box.setPlaceholderText(
            "Record preview and generation results will appear here."
        )
        self.preview_box.setMaximumHeight(145)
        layout.addWidget(self.preview_box)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        buttons = QHBoxLayout()
        buttons.addStretch()
        self.generate_btn = QPushButton("Generate documents")
        self.generate_btn.setMinimumHeight(38)
        self.generate_btn.clicked.connect(self._start_generation)
        buttons.addWidget(self.generate_btn)
        layout.addLayout(buttons)

        self.statusBar().showMessage("Ready")

    def _browse_template(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Word template", "",
            "Word Documents (*.docx)"
        )
        if path:
            self.template_edit.setText(path)

    def _browse_excel(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Excel workbook", "",
            "Excel Workbooks (*.xlsx)"
        )
        if not path:
            return
        self.excel_edit.setText(path)
        try:
            if self.excel_manager:
                self.excel_manager.close()
            self.excel_manager = ExcelDataManager(path)
            sheets = self.excel_manager.load()
            self.sheet_combo.blockSignals(True)
            self.sheet_combo.clear()
            self.sheet_combo.addItems(sheets)
            self.sheet_combo.blockSignals(False)
            self._load_columns()
            self.statusBar().showMessage("Excel workbook loaded.")
        except Exception as exc:
            QMessageBox.critical(self, "Excel error", str(exc))

    def _load_columns(self, *_):
        if not self.excel_manager or not self.sheet_combo.currentText():
            return
        try:
            self.headers = self.excel_manager.get_columns(
                self.sheet_combo.currentText()
            )
            self.name_combo.clear()
            self.name_combo.addItems(self.headers)
            self.columns_list.clear()
            for header in self.headers:
                item = QListWidgetItem(header)
                self.columns_list.addItem(item)
            self.record_count_label.setText("Select columns and preview")
        except Exception as exc:
            QMessageBox.critical(self, "Worksheet error", str(exc))

    def _selected_columns(self):
        return [item.text() for item in self.columns_list.selectedItems()]

    def _load_selected_records(self):
        if not self.excel_manager:
            raise ValueError("Please select an Excel workbook.")
        name_column = self.name_combo.currentText()
        selected = self._selected_columns()
        # Name column is always included, even if not selected in the list.
        return self.excel_manager.get_records(
            self.sheet_combo.currentText(), name_column, selected
        )

    def _preview_records(self):
        try:
            self.records = self._load_selected_records()
            self.record_count_label.setText(f"{len(self.records)} records")
            lines = []
            for record in self.records[:20]:
                lines.append(
                    f"Excel row {record.source_row}: {record.name} | "
                    f"{record.values}"
                )
            if len(self.records) > 20:
                lines.append(f"... and {len(self.records) - 20} more records")
            self.preview_box.setPlainText("\n".join(lines) or "No names found.")
        except Exception as exc:
            QMessageBox.warning(self, "Preview error", str(exc))

    def _browse_output(self):
        folder = QFileDialog.getExistingDirectory(self, "Select output folder")
        if folder:
            self.output_edit.setText(folder)

    def _start_generation(self):
        try:
            Validator.validate_inputs(
                self.template_edit.text(),
                self.excel_edit.text(),
                self.output_edit.text(),
                self.sheet_combo.currentText(),
                self.name_combo.currentText(),
                self._selected_columns(),
            )
            records = self._load_selected_records()
            if not records:
                raise ValueError("No non-empty names were found in the selected column.")

            answer = QMessageBox.question(
                self,
                "Confirm generation",
                f"Generate {len(records)} DOCX files?\n"
                "Existing files will not be overwritten; numbered filenames will be used.",
            )
            if answer != QMessageBox.StandardButton.Yes:
                return

            self.generate_btn.setEnabled(False)
            self.progress.setValue(0)
            self.preview_box.setPlainText("Generation started...")
            self.worker = GenerationWorker(
                self.template_edit.text(),
                self.output_edit.text(),
                self.suffix_edit.text(),
                records,
            )
            self.worker.progress.connect(self._on_progress)
            self.worker.finished_summary.connect(self._on_finished)
            self.worker.failed.connect(self._on_failed)
            self.worker.start()
        except Exception as exc:
            QMessageBox.warning(self, "Cannot generate", str(exc))

    def _on_progress(self, current, total, name):
        self.progress.setMaximum(max(total, 1))
        self.progress.setValue(current)
        self.statusBar().showMessage(f"Processing {current}/{total}: {name}")

    def _on_finished(self, summary):
        self.generate_btn.setEnabled(True)
        lines = [
            f"Completed: {summary.succeeded} successful, {summary.failed} failed.",
            "",
        ]
        for item in summary.results:
            if item.success:
                lines.append(f"SUCCESS | {item.student_name} | {item.output_path}")
            else:
                lines.append(
                    f"FAILED | Excel row {item.source_row} | "
                    f"{item.student_name} | {item.message}"
                )
        self.preview_box.setPlainText("\n".join(lines))
        self.statusBar().showMessage("Generation completed.")
        QMessageBox.information(
            self, "Generation completed",
            f"Successful: {summary.succeeded}\nFailed: {summary.failed}"
        )

    def _on_failed(self, message):
        self.generate_btn.setEnabled(True)
        QMessageBox.critical(self, "Generation failed", message)
        self.statusBar().showMessage("Generation failed.")
