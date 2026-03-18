from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class PipelineConfig:
    input_pdf: Path
    output_root: Path = Path("data/processed")
    schema_version: str = "2.0"

    @property
    def document_name(self) -> str:
        return self.input_pdf.stem

    @property
    def document_output_dir(self) -> Path:
        return self.output_root / self.document_name

    @property
    def text_output_dir(self) -> Path:
        return self.document_output_dir / "text"

    @property
    def image_output_dir(self) -> Path:
        return self.document_output_dir / "images"

    @property
    def reports_output_dir(self) -> Path:
        return self.document_output_dir / "reports"
