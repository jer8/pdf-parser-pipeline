from __future__ import annotations

import re

from pdf_parser.models import PageContent, TextBlock


def normalize_whitespace(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def classify_block_role(
    text: str,
    bbox_top: float,
    bbox_bottom: float,
    page_height: float,
    max_font_size: float,
) -> str:
    stripped = text.strip()
    if not stripped:
        return "empty"
    if stripped.isdigit() and len(stripped) <= 4:
        return "page_number"
    if bbox_top < page_height * 0.08 and max_font_size <= 12:
        return "header"
    if bbox_bottom > page_height * 0.92 and max_font_size <= 12:
        return "footer"
    if re.match(r"^[-*]\s+\S+", stripped) or re.match(r"^\d+\.\s+\S+", stripped):
        return "list_item"
    if max_font_size >= 15:
        return "heading"
    return "paragraph"


def normalize_block(block: TextBlock, page_height: float) -> TextBlock:
    normalized_lines = []
    max_font_size = 0.0

    for line in block.lines:
        normalized_spans = []
        for span in line.spans:
            cleaned = normalize_whitespace(span.text)
            max_font_size = max(max_font_size, span.font_size)
            normalized_spans.append(
                type(span)(
                    id=span.id,
                    text=cleaned,
                    bbox=span.bbox,
                    font=span.font,
                    font_size=span.font_size,
                    flags=span.flags,
                    color=span.color,
                    alpha=span.alpha,
                    ascender=span.ascender,
                    descender=span.descender,
                    origin=span.origin,
                    char_flags=span.char_flags,
                    bidi=span.bidi,
                )
            )
        normalized_lines.append(
            type(line)(
                id=line.id,
                bbox=line.bbox,
                direction=line.direction,
                writing_mode=line.writing_mode,
                spans=normalized_spans,
            )
        )

    normalized_block = TextBlock(
        id=block.id,
        bbox=block.bbox,
        block_number=block.block_number,
        block_type=block.block_type,
        role=block.role,
        reading_order=block.reading_order,
        lines=normalized_lines,
    )

    normalized_block.role = classify_block_role(
        normalized_block.text,
        normalized_block.bbox.y0,
        normalized_block.bbox.y1,
        page_height,
        max_font_size,
    )
    return normalized_block


def normalize_document_pages(pages: list[PageContent]) -> list[PageContent]:
    normalized_pages: list[PageContent] = []
    for page in pages:
        normalized_pages.append(
            PageContent(
                id=page.id,
                page_number=page.page_number,
                width=page.width,
                height=page.height,
                rotation=page.rotation,
                blocks=[
                    normalize_block(block, page.height)
                    if block.block_type == "text"
                    else block
                    for block in page.blocks
                ],
                image_placements=page.image_placements,
                drawings=page.drawings,
                warnings=page.warnings,
            )
        )
    return normalized_pages
