from __future__ import annotations

import base64
import tempfile
import unittest
from pathlib import Path

import fitz

from pdf_parser.config import PipelineConfig
from pdf_parser.pipeline import PDFPipeline


PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a5Q0AAAAASUVORK5CYII="
)


class PDFPipelineSmokeTest(unittest.TestCase):
    def test_pipeline_builds_reconstruction_ready_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_pdf = root / "sample.pdf"
            image_path = root / "sample.png"
            output_root = root / "processed"

            image_path.write_bytes(PNG_BYTES)
            self._build_sample_pdf(input_pdf, image_path)

            extraction = PDFPipeline(
                PipelineConfig(input_pdf=input_pdf, output_root=output_root)
            ).run()

            self.assertEqual(extraction.schema_version, "2.0")
            self.assertTrue(extraction.validation is not None)
            self.assertTrue(extraction.validation.is_valid)
            self.assertEqual(extraction.page_count, 1)
            self.assertTrue(extraction.pages[0].blocks)
            self.assertTrue(extraction.pages[0].image_placements)
            self.assertTrue(extraction.image_resources)
            self.assertIn("Hello reconstruction world", extraction.full_text)

            document_dir = output_root / "sample"
            self.assertTrue((document_dir / "text" / "document.json").exists())
            self.assertTrue((document_dir / "images" / "images.json").exists())
            self.assertTrue((document_dir / "reports" / "validation.json").exists())

    def _build_sample_pdf(self, output_pdf: Path, image_path: Path) -> None:
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 40), "Sample Header", fontsize=10)
        page.insert_text((72, 90), "Hello reconstruction world", fontsize=18)
        page.insert_text((72, 120), "1. First bullet", fontsize=12)
        page.insert_text((72, 780), "12", fontsize=10)
        page.insert_image(fitz.Rect(72, 160, 132, 220), filename=str(image_path))
        doc.save(output_pdf)
        doc.close()


if __name__ == "__main__":
    unittest.main()
