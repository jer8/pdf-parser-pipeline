from __future__ import annotations

from pdf_parser.config import PipelineConfig
from pdf_parser.models import DocumentExtraction


def build_manifest(
    config: PipelineConfig,
    extraction: DocumentExtraction,
) -> dict[str, object]:
    return {
        "schema_version": extraction.schema_version,
        "document_id": extraction.document_id,
        "source_pdf": extraction.source_pdf,
        "document_name": config.document_name,
        "page_count": extraction.page_count,
        "image_resource_count": len(extraction.image_resources),
        "placed_image_count": sum(len(page.image_placements) for page in extraction.pages),
        "drawing_count": sum(len(page.drawings) for page in extraction.pages),
        "warnings": extraction.warnings,
        "outputs": {
            "text_file": str(config.text_output_dir / "document.txt"),
            "page_json": str(config.text_output_dir / "pages.json"),
            "document_json": str(config.text_output_dir / "document.json"),
            "images_directory": str(config.image_output_dir),
            "images_json": str(config.image_output_dir / "images.json"),
            "validation_json": str(config.reports_output_dir / "validation.json"),
            "processing_report_json": str(config.reports_output_dir / "processing_report.json"),
        },
        "metadata": extraction.metadata,
        "validation": None if extraction.validation is None else extraction.validation.to_dict(),
    }
