from __future__ import annotations

import re


def slugify(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return normalized or "document"


def build_id(*parts: object) -> str:
    return "-".join(str(part) for part in parts if part is not None)
