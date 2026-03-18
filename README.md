# PDF Parser Pipeline

This project extracts reconstruction-ready document data from PDFs using `PyMuPDF`.

It is designed for a two-stage workflow:

- stage 1: parse a source PDF into structured JSON and reusable assets
- stage 2: use that extracted data to generate custom PDFs of your own

## What the pipeline captures

The extractor now preserves much more than plain text:

- page width, height, and rotation
- text blocks, lines, and spans
- reading order
- bounding boxes for text, images, and vector drawings
- font name, size, flags, color, and origin
- image placement on the page
- deduplicated image resources
- schema version, stable IDs, provenance, warnings, and validation output

That makes the output far more useful for rebuilding layouts later.

## Project structure

```text
pdf_parser/
|-- README.md
|-- pyproject.toml
|-- requirements.txt
|-- data/
|   |-- raw/
|   `-- processed/
|-- src/
|   `-- pdf_parser/
|       |-- cli.py
|       |-- config.py
|       |-- gui.py
|       |-- models.py
|       |-- pipeline.py
|       |-- extractors/
|       |   |-- images.py
|       |   `-- text.py
|       |-- normalizers/
|       |   `-- text.py
|       |-- utils/
|       |   |-- fs.py
|       |   `-- ids.py
|       |-- validators/
|       |   `-- document.py
|       `-- writers/
|           `-- manifest.py
`-- tests/
    `-- test_pipeline_smoke.py
```

## Output layout

Each input PDF gets its own output directory:

```text
data/processed/sample/
|-- text/
|   |-- document.txt
|   |-- pages.json
|   `-- document.json
|-- images/
|   |-- image_001_<hash>.png
|   `-- images.json
|-- reports/
|   |-- processing_report.json
|   `-- validation.json
`-- manifest.json
```

## What each file is for

- `text/document.txt`: clean body text for search, indexing, and LLM usage
- `text/pages.json`: page-level text summaries with geometry and warnings
- `text/document.json`: full reconstruction-ready schema with pages, blocks, spans, assets, and metadata
- `images/`: deduplicated image binaries written once and referenced by ID
- `images/images.json`: metadata for each reusable image resource
- `reports/validation.json`: structural validation results for downstream generation
- `reports/processing_report.json`: summary counts and warnings
- `manifest.json`: top-level map of all produced artifacts

## Why this is better for custom PDF generation

If you want to create new PDFs from extracted data, plain text is not enough. You need:

- where content was positioned
- how text was styled
- which assets were reused
- which elements belong to headers, footers, lists, or headings
- whether extraction succeeded cleanly

This pipeline now keeps that information so your PDF builder can work from structured data instead of reparsing the original PDF every time.

## Improvements implemented

These upgrade points are now covered in the code:

- preserve layout coordinates for text, images, and drawings
- extract structured text using blocks, lines, and spans
- store page dimensions and rotation
- keep image placement metadata separate from reusable image resources
- build a reconstruction-friendly JSON schema
- preserve font and style information
- sort blocks into reading order
- classify likely headers, footers, page numbers, headings, paragraphs, and list items
- deduplicate repeated images
- keep resource hashes and image technical metadata
- assign stable IDs across document, page, block, line, span, image, and drawing records
- add schema versioning
- include provenance-like identifiers and source references
- validate extracted output before downstream use
- emit warnings for image-only or text-empty pages
- keep extraction, normalization, validation, and writing separated in the codebase
- add a Tkinter GUI for selecting PDFs visually
- add a smoke test for the end-to-end pipeline

## Install

```powershell
env\Scripts\python.exe -m pip install -r requirements.txt
env\Scripts\python.exe -m pip install -e .
```

The editable install is what makes commands like `python -m pdf_parser.gui` and `pdf-parser-gui` work cleanly.

## Run

CLI:

```powershell
env\Scripts\python.exe -m pdf_parser.cli --input data/raw/sample.pdf
```

GUI:

```powershell
env\Scripts\python.exe -m pdf_parser.gui
```

Installed GUI command:

```powershell
pdf-parser-gui
```

Optional custom output root:

```powershell
env\Scripts\python.exe -m pdf_parser.cli --input data/raw/sample.pdf --output-root data/processed
```

## Testing

Run the smoke test with:

```powershell
$env:PYTHONPATH="src"
env\Scripts\python.exe -m unittest tests.test_pipeline_smoke
```

## Notes

- This pipeline intentionally does not use OCR.
- It works best on digital PDFs that already contain embedded text.
- For scanned PDFs, image extraction will still work, but body text may be empty.
