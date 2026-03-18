from __future__ import annotations

from pdf_parser.models import DocumentExtraction, ValidationResult


def validate_document(extraction: DocumentExtraction) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []

    if extraction.page_count != len(extraction.pages):
        errors.append("Document page_count does not match the number of extracted pages.")

    image_resource_ids = {resource.id for resource in extraction.image_resources}
    if len(image_resource_ids) != len(extraction.image_resources):
        errors.append("Duplicate image resource IDs were generated.")

    for page in extraction.pages:
        if page.width <= 0 or page.height <= 0:
            errors.append(f"Page {page.page_number} has an invalid page size.")
        if not page.text:
            warnings.append(
                f"Page {page.page_number} has no extracted body text. This may be expected for image-only pages."
            )
        for placement in page.image_placements:
            if placement.resource_id not in image_resource_ids:
                errors.append(
                    f"Page {page.page_number} references missing image resource '{placement.resource_id}'."
                )

    if not extraction.full_text:
        warnings.append("No document-level body text was extracted.")

    return ValidationResult(
        is_valid=not errors,
        errors=errors,
        warnings=warnings,
    )
