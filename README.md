# Word Batch Generator 1.0

A cross-platform desktop application for generating one DOCX document per Excel record.

## Features

- Select a `.docx` template.
- Select an `.xlsx` workbook and worksheet.
- Choose a required name column and optional additional data columns.
- Generate one document per non-empty name.
- Customize the filename suffix and output folder.
- Preview records before generation.
- Background generation with progress and a result summary.
- Modular processor architecture for future Word content modifications.
- A reserved legacy `.doc` adapter interface. Version 1.0 does not read or write `.doc`.

## Requirements

Python 3.13 is supported. Windows and macOS builds must be created on their respective operating systems.

## Run from source

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS:
```bash
source .venv/bin/activate
```

Install and run:
```bash
python -m pip install -r requirements.txt
python main.py
```

## Excel format

- `.xlsx` workbook.
- The first row of the selected worksheet is treated as the header row.
- Header names should be non-empty and unique. Empty headers are given column-letter names.
- Select the student/name column. Additional columns are optional.
- Completely empty name cells are skipped.

## Output naming

For suffix `Spring2027`, a row with name `Jane Smith` generates:

`Jane Smith_Spring2027.docx`

If a filename already exists, the application automatically adds `_2`, `_3`, etc. It never overwrites an existing output.

## DOC and DOCX

Version 1.0 supports `.docx` only. `LegacyDocAdapter` defines the future integration point for legacy `.doc` conversion. No DOC conversion is attempted in this release.

## Extension points

- `core/content_processor.py`: processor pipeline.
- `processors/base_processor.py`: abstract processor contract.
- `processors/student_level_processor.py`: reserved example for Chinese listening/speaking/reading/writing level mapping.
- `core/document_format_adapter.py`: future `.doc` adapter interface.

A processor receives:
- `document`: a `python-docx` Document object.
- `record`: a dictionary containing the selected Excel column values.
- `context`: generation context such as the source row number.

No content replacement is enabled by default in version 1.0.

## Build

Build on Windows:
```bash
pyinstaller --noconfirm --clean --windowed --name WordBatchGenerator main.py
```
Output: `dist/WordBatchGenerator/WordBatchGenerator.exe` (onedir build).

Build on macOS:
```bash
pyinstaller --noconfirm --clean --windowed --name WordBatchGenerator main.py
```
Output: `dist/WordBatchGenerator.app`

For public macOS distribution, sign and notarize the app. Build separately for Intel and Apple Silicon as required. PyInstaller is not a cross-compiler.

## Tests

```bash
pytest
```
