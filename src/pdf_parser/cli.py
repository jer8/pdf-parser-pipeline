from __future__ import annotations

import argparse
from pathlib import Path

from pdf_parser.config import PipelineConfig
from pdf_parser.pipeline import PDFPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract text and images from a PDF into a structured output folder."
    )
    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Path to the source PDF file.",
    )
    parser.add_argument(
        "--output-root",
        default=Path("data/processed"),
        type=Path,
        help="Directory where extracted artifacts will be written.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    config = PipelineConfig(
        input_pdf=args.input,
        output_root=args.output_root,
    )
    pipeline = PDFPipeline(config)
    result = pipeline.run()

    print(f"Processed: {config.input_pdf}")
    print(f"Pages extracted: {result.page_count}")
    print(f"Image resources extracted: {len(result.image_resources)}")
    print(
        "Validation: "
        + ("passed" if result.validation and result.validation.is_valid else "failed")
    )
    print(f"Output directory: {config.document_output_dir}")


if __name__ == "__main__":
    main()
