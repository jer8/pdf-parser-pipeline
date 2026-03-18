from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class BoundingBox:
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def width(self) -> float:
        return self.x1 - self.x0

    @property
    def height(self) -> float:
        return self.y1 - self.y0

    def to_dict(self) -> dict[str, float]:
        return {
            "x0": self.x0,
            "y0": self.y0,
            "x1": self.x1,
            "y1": self.y1,
            "width": self.width,
            "height": self.height,
        }


@dataclass(slots=True)
class TextSpan:
    id: str
    text: str
    bbox: BoundingBox
    font: str
    font_size: float
    flags: int
    color: int
    alpha: int
    ascender: float
    descender: float
    origin: tuple[float, float]
    char_flags: int | None = None
    bidi: int | None = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["bbox"] = self.bbox.to_dict()
        return data


@dataclass(slots=True)
class TextLine:
    id: str
    bbox: BoundingBox
    direction: tuple[float, float]
    writing_mode: int
    spans: list[TextSpan] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "".join(span.text for span in self.spans).strip()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "bbox": self.bbox.to_dict(),
            "direction": self.direction,
            "writing_mode": self.writing_mode,
            "text": self.text,
            "spans": [span.to_dict() for span in self.spans],
        }


@dataclass(slots=True)
class TextBlock:
    id: str
    bbox: BoundingBox
    block_number: int
    block_type: str
    role: str
    reading_order: int
    lines: list[TextLine] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(line.text for line in self.lines if line.text).strip()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "bbox": self.bbox.to_dict(),
            "block_number": self.block_number,
            "block_type": self.block_type,
            "role": self.role,
            "reading_order": self.reading_order,
            "text": self.text,
            "lines": [line.to_dict() for line in self.lines],
        }


@dataclass(slots=True)
class DrawingAsset:
    id: str
    kind: str
    bbox: BoundingBox
    fill_opacity: float | None = None
    stroke_opacity: float | None = None
    fill_color: Any = None
    stroke_color: Any = None
    width: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "kind": self.kind,
            "bbox": self.bbox.to_dict(),
            "fill_opacity": self.fill_opacity,
            "stroke_opacity": self.stroke_opacity,
            "fill_color": self.fill_color,
            "stroke_color": self.stroke_color,
            "width": self.width,
        }


@dataclass(slots=True)
class ImageResource:
    id: str
    filename: str
    extension: str
    sha256: str
    width: int | None
    height: int | None
    colorspace: str | None
    xres: int | None
    yres: int | None
    bits_per_component: int | None
    size_bytes: int
    xref: int | None
    source_name: str | None = None
    occurrences: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ImagePlacement:
    id: str
    resource_id: str
    page_number: int
    placement_index: int
    bbox: BoundingBox
    transform: tuple[float, ...] | None
    displayed_width: float
    displayed_height: float
    xref: int | None = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["bbox"] = self.bbox.to_dict()
        return data


@dataclass(slots=True)
class PageContent:
    id: str
    page_number: int
    width: float
    height: float
    rotation: int
    blocks: list[TextBlock] = field(default_factory=list)
    image_placements: list[ImagePlacement] = field(default_factory=list)
    drawings: list[DrawingAsset] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        text_blocks = [
            block.text
            for block in self.blocks
            if block.block_type == "text" and block.role not in {"header", "footer", "page_number"}
        ]
        return "\n\n".join(filter(None, text_blocks)).strip()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "page_number": self.page_number,
            "width": self.width,
            "height": self.height,
            "rotation": self.rotation,
            "text": self.text,
            "blocks": [block.to_dict() for block in self.blocks],
            "image_placements": [placement.to_dict() for placement in self.image_placements],
            "drawings": [drawing.to_dict() for drawing in self.drawings],
            "warnings": self.warnings,
        }


@dataclass(slots=True)
class ValidationResult:
    is_valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class DocumentExtraction:
    schema_version: str
    document_id: str
    source_pdf: str
    page_count: int
    pages: list[PageContent] = field(default_factory=list)
    image_resources: list[ImageResource] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    validation: ValidationResult | None = None

    @property
    def full_text(self) -> str:
        return "\n\n".join(page.text for page in self.pages if page.text).strip()

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "document_id": self.document_id,
            "source_pdf": self.source_pdf,
            "page_count": self.page_count,
            "full_text": self.full_text,
            "metadata": self.metadata,
            "pages": [page.to_dict() for page in self.pages],
            "image_resources": [image.to_dict() for image in self.image_resources],
            "warnings": self.warnings,
            "validation": None if self.validation is None else self.validation.to_dict(),
        }
