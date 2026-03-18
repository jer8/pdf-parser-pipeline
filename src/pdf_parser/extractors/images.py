from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from pdf_parser.models import BoundingBox, ImagePlacement, ImageResource
from pdf_parser.utils.ids import build_id, slugify


class PDFImageExtractor:
    def extract(
        self,
        pdf_path: Path,
        output_dir: Path,
    ) -> tuple[list[ImageResource], dict[int, list[ImagePlacement]], list[str]]:
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError(
                "Missing dependency 'PyMuPDF'. Install it with: pip install PyMuPDF"
            ) from exc

        warnings: list[str] = []
        resources: list[ImageResource] = []
        placements_by_page: dict[int, list[ImagePlacement]] = {}
        resource_by_key: dict[tuple[int | None, str], ImageResource] = {}

        document = fitz.open(pdf_path)
        document_slug = slugify(pdf_path.stem)

        try:
            for page_number, page in enumerate(document, start=1):
                placements: list[ImagePlacement] = []
                image_infos = page.get_image_info(xrefs=True)

                for placement_index, info in enumerate(image_infos, start=1):
                    xref = _optional_int(info.get("xref"))
                    digest = str(info.get("digest", ""))
                    resource_key = (xref, digest)

                    resource = resource_by_key.get(resource_key)
                    if resource is None:
                        resource = self._build_resource(
                            document=document,
                            document_slug=document_slug,
                            info=info,
                            xref=xref,
                            output_dir=output_dir,
                            resource_index=len(resources) + 1,
                        )
                        if resource is None:
                            warnings.append(
                                f"Skipped an image on page {page_number} because PyMuPDF could not extract the binary payload."
                            )
                            continue
                        resource_by_key[resource_key] = resource
                        resources.append(resource)

                    resource.occurrences += 1
                    bbox = _bbox_from_sequence(info["bbox"])
                    placements.append(
                        ImagePlacement(
                            id=build_id(
                                document_slug,
                                "page",
                                f"{page_number:03d}",
                                "image",
                                f"{placement_index:03d}",
                            ),
                            resource_id=resource.id,
                            page_number=page_number,
                            placement_index=placement_index,
                            bbox=bbox,
                            transform=_tuple_or_none(info.get("transform")),
                            displayed_width=bbox.width,
                            displayed_height=bbox.height,
                            xref=xref,
                        )
                    )

                placements_by_page[page_number] = placements

            return resources, placements_by_page, warnings
        finally:
            document.close()

    def _build_resource(
        self,
        document: Any,
        document_slug: str,
        info: dict[str, Any],
        xref: int | None,
        output_dir: Path,
        resource_index: int,
    ) -> ImageResource | None:
        if xref is None or xref <= 0:
            return None

        base_image = document.extract_image(xref)
        image_bytes = base_image.get("image")
        if image_bytes is None:
            return None

        extension = str(base_image.get("ext", "bin"))
        sha256 = hashlib.sha256(image_bytes).hexdigest()
        filename = f"image_{resource_index:03d}_{sha256[:12]}.{extension}"
        image_path = output_dir / filename
        if not image_path.exists():
            image_path.write_bytes(image_bytes)

        return ImageResource(
            id=build_id(document_slug, "asset", f"{resource_index:03d}"),
            filename=filename,
            extension=extension,
            sha256=sha256,
            width=_optional_int(base_image.get("width")),
            height=_optional_int(base_image.get("height")),
            colorspace=str(info.get("cs-name")) if info.get("cs-name") is not None else None,
            xres=_optional_int(info.get("xres")),
            yres=_optional_int(info.get("yres")),
            bits_per_component=_optional_int(info.get("bpc")),
            size_bytes=len(image_bytes),
            xref=xref,
            source_name=str(info.get("name")) if info.get("name") is not None else None,
        )


def _bbox_from_sequence(values: tuple[float, float, float, float] | list[float]) -> BoundingBox:
    x0, y0, x1, y1 = values
    return BoundingBox(float(x0), float(y0), float(x1), float(y1))


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    return int(value)


def _tuple_or_none(value: Any) -> tuple[float, ...] | None:
    if value is None:
        return None
    return tuple(float(item) for item in value)
