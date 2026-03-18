from __future__ import annotations

from pathlib import Path
from typing import Any

from pdf_parser.models import BoundingBox, DrawingAsset, PageContent, TextBlock, TextLine, TextSpan
from pdf_parser.utils.ids import build_id, slugify


class PDFTextExtractor:
    def extract(self, pdf_path: Path) -> tuple[list[PageContent], dict[str, Any], list[str]]:
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError(
                "Missing dependency 'PyMuPDF'. Install it with: pip install PyMuPDF"
            ) from exc

        pages: list[PageContent] = []
        warnings: list[str] = []
        document = fitz.open(pdf_path)
        document_slug = slugify(pdf_path.stem)

        try:
            for page_index, page in enumerate(document, start=1):
                page_id = build_id(document_slug, "page", f"{page_index:03d}")
                layout = page.get_text("dict", sort=True)
                blocks: list[TextBlock] = []

                for reading_order, block in enumerate(layout.get("blocks", []), start=1):
                    if block.get("type", 0) != 0:
                        continue

                    block_id = build_id(page_id, "block", f"{reading_order:03d}")
                    lines: list[TextLine] = []

                    for line_index, line in enumerate(block.get("lines", []), start=1):
                        line_id = build_id(block_id, "line", f"{line_index:03d}")
                        spans: list[TextSpan] = []

                        for span_index, span in enumerate(line.get("spans", []), start=1):
                            span_id = build_id(line_id, "span", f"{span_index:03d}")
                            spans.append(
                                TextSpan(
                                    id=span_id,
                                    text=span.get("text", ""),
                                    bbox=_bbox_from_sequence(span["bbox"]),
                                    font=span.get("font", ""),
                                    font_size=float(span.get("size", 0.0)),
                                    flags=int(span.get("flags", 0)),
                                    color=int(span.get("color", 0)),
                                    alpha=int(span.get("alpha", 255)),
                                    ascender=float(span.get("ascender", 0.0)),
                                    descender=float(span.get("descender", 0.0)),
                                    origin=tuple(span.get("origin", (0.0, 0.0))),
                                    char_flags=_optional_int(span.get("char_flags")),
                                    bidi=_optional_int(span.get("bidi")),
                                )
                            )

                        lines.append(
                            TextLine(
                                id=line_id,
                                bbox=_bbox_from_sequence(line["bbox"]),
                                direction=tuple(line.get("dir", (1.0, 0.0))),
                                writing_mode=int(line.get("wmode", 0)),
                                spans=spans,
                            )
                        )

                    blocks.append(
                        TextBlock(
                            id=block_id,
                            bbox=_bbox_from_sequence(block["bbox"]),
                            block_number=int(block.get("number", reading_order - 1)),
                            block_type="text",
                            role="paragraph",
                            reading_order=reading_order,
                            lines=lines,
                        )
                    )

                drawings = self._extract_drawings(page, page_id)
                if not any(block.text for block in blocks):
                    warnings.append(
                        f"Page {page_index} contains no extractable text blocks. It may be image-only."
                    )

                pages.append(
                    PageContent(
                        id=page_id,
                        page_number=page_index,
                        width=float(page.rect.width),
                        height=float(page.rect.height),
                        rotation=int(page.rotation),
                        blocks=blocks,
                        drawings=drawings,
                        warnings=[],
                    )
                )

            metadata: dict[str, Any] = dict(document.metadata or {})
            metadata["page_count"] = document.page_count
            metadata["pdf_version"] = getattr(document, "pdf_version", None)
            metadata["is_reflowable"] = getattr(document, "is_reflowable", False)
            return pages, metadata, warnings
        finally:
            document.close()

    def _extract_drawings(self, page: Any, page_id: str) -> list[DrawingAsset]:
        drawings: list[DrawingAsset] = []
        for drawing_index, drawing in enumerate(page.get_drawings(), start=1):
            rect = drawing.get("rect")
            if rect is None:
                continue
            drawings.append(
                DrawingAsset(
                    id=build_id(page_id, "drawing", f"{drawing_index:03d}"),
                    kind=str(drawing.get("type", "unknown")),
                    bbox=BoundingBox(rect.x0, rect.y0, rect.x1, rect.y1),
                    fill_opacity=_optional_float(drawing.get("fill_opacity")),
                    stroke_opacity=_optional_float(drawing.get("stroke_opacity")),
                    fill_color=drawing.get("fill"),
                    stroke_color=drawing.get("color"),
                    width=_optional_float(drawing.get("width")),
                )
            )
        return drawings


def _bbox_from_sequence(values: tuple[float, float, float, float] | list[float]) -> BoundingBox:
    x0, y0, x1, y1 = values
    return BoundingBox(float(x0), float(y0), float(x1), float(y1))


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    return int(value)


def _optional_float(value: Any) -> float | None:
    if value is None:
        return None
    return float(value)
