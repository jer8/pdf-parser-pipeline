from __future__ import annotations

import json

from pdf_parser.config import PipelineConfig
from pdf_parser.extractors.images import PDFImageExtractor
from pdf_parser.extractors.text import PDFTextExtractor
from pdf_parser.models import DocumentExtraction
from pdf_parser.normalizers.text import normalize_document_pages
from pdf_parser.utils.ids import slugify
from pdf_parser.utils.fs import ensure_directories
from pdf_parser.validators.document import validate_document
from pdf_parser.writers.manifest import build_manifest


class PDFPipeline:
    def __init__(self, config: PipelineConfig) -> None:
        self.config = config
        self.text_extractor = PDFTextExtractor()
        self.image_extractor = PDFImageExtractor()

    def run(self) -> DocumentExtraction:
        ensure_directories(
            [
                self.config.output_root,
                self.config.document_output_dir,
                self.config.text_output_dir,
                self.config.image_output_dir,
                self.config.reports_output_dir,
            ]
        )

        pages, metadata, text_warnings = self.text_extractor.extract(self.config.input_pdf)
        normalized_pages = normalize_document_pages(pages)
        image_resources, placements_by_page, image_warnings = self.image_extractor.extract(
            self.config.input_pdf,
            self.config.image_output_dir,
        )
        for page in normalized_pages:
            page.image_placements = placements_by_page.get(page.page_number, [])

        extraction = DocumentExtraction(
            schema_version=self.config.schema_version,
            document_id=slugify(self.config.document_name),
            source_pdf=str(self.config.input_pdf),
            page_count=len(normalized_pages),
            pages=normalized_pages,
            image_resources=image_resources,
            metadata=metadata,
            warnings=[*text_warnings, *image_warnings],
        )
        extraction.validation = validate_document(extraction)
        self._write_outputs(extraction)
        return extraction

    def _write_outputs(self, extraction: DocumentExtraction) -> None:
        text_dir = self.config.text_output_dir
        image_dir = self.config.image_output_dir
        doc_dir = self.config.document_output_dir
        reports_dir = self.config.reports_output_dir

        (text_dir / "document.txt").write_text(extraction.full_text, encoding="utf-8")
        (text_dir / "pages.json").write_text(
            json.dumps(
                [
                    {
                        "id": page.id,
                        "page_number": page.page_number,
                        "width": page.width,
                        "height": page.height,
                        "rotation": page.rotation,
                        "text": page.text,
                        "warnings": page.warnings,
                    }
                    for page in extraction.pages
                ],
                indent=2,
            ),
            encoding="utf-8",
        )
        (text_dir / "document.json").write_text(
            json.dumps(extraction.to_dict(), indent=2),
            encoding="utf-8",
        )
        (image_dir / "images.json").write_text(
            json.dumps([image.to_dict() for image in extraction.image_resources], indent=2),
            encoding="utf-8",
        )
        (reports_dir / "validation.json").write_text(
            json.dumps(extraction.validation.to_dict() if extraction.validation else {}, indent=2),
            encoding="utf-8",
        )
        (reports_dir / "processing_report.json").write_text(
            json.dumps(
                {
                    "schema_version": extraction.schema_version,
                    "document_id": extraction.document_id,
                    "page_count": extraction.page_count,
                    "image_resource_count": len(extraction.image_resources),
                    "warnings": extraction.warnings,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        (doc_dir / "manifest.json").write_text(
            json.dumps(build_manifest(self.config, extraction), indent=2),
            encoding="utf-8",
        )
