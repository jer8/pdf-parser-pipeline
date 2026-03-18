from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from pdf_parser.config import PipelineConfig
from pdf_parser.pipeline import PDFPipeline


class PDFParserGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PDF Parser (PyMuPDF)")
        self.geometry("480x240")
        self.resizable(False, False)

        self.pdf_path: Path | None = None

        self._build_widgets()

    def _build_widgets(self) -> None:
        padding = {"padx": 10, "pady": 5}

        tk.Label(self, text="Source PDF").grid(row=0, column=0, sticky="w", **padding)
        self.pdf_label = tk.Label(self, text="No file selected", anchor="w", fg="gray")
        self.pdf_label.grid(row=1, column=0, columnspan=3, sticky="we", **padding)
        tk.Button(self, text="Choose PDF", command=self._choose_pdf).grid(
            row=0, column=2, sticky="e", **padding
        )

        tk.Label(self, text="Output root").grid(row=2, column=0, sticky="w", **padding)
        self.output_var = tk.StringVar(value=str(Path("data/processed").resolve()))
        self.output_entry = tk.Entry(self, textvariable=self.output_var, width=50)
        self.output_entry.grid(row=2, column=1, sticky="we", **padding)
        tk.Button(self, text="Browse", command=self._choose_output_root).grid(
            row=2, column=2, sticky="e", **padding
        )

        self.run_button = tk.Button(self, text="Run extraction", command=self._run_async)
        self.run_button.grid(row=3, column=2, sticky="e", **padding)

        self.status_var = tk.StringVar(value="Select a PDF to start.")
        self.status_label = tk.Label(self, textvariable=self.status_var, anchor="w", fg="blue")
        self.status_label.grid(row=4, column=0, columnspan=3, sticky="we", **padding)

        self.columnconfigure(1, weight=1)

    def _choose_pdf(self) -> None:
        path = filedialog.askopenfilename(
            title="Choose PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if path:
            self.pdf_path = Path(path)
            self.pdf_label.config(text=str(self.pdf_path), fg="black")
            self.status_var.set("Ready to extract.")

    def _choose_output_root(self) -> None:
        path = filedialog.askdirectory(title="Choose output root directory")
        if path:
            self.output_var.set(str(Path(path)))

    def _run_async(self) -> None:
        if not self.pdf_path:
            messagebox.showwarning("Missing PDF", "Please choose a PDF file first.")
            return

        self.run_button.config(state="disabled")
        self.status_var.set("Running extraction...")
        thread = threading.Thread(target=self._run_pipeline, daemon=True)
        thread.start()

    def _run_pipeline(self) -> None:
        try:
            output_root = Path(self.output_var.get())
            config = PipelineConfig(input_pdf=self.pdf_path, output_root=output_root)
            result = PDFPipeline(config).run()
            self.after(
                0,
                lambda: self.status_var.set(
                    "Done. Pages: "
                    f"{result.page_count}, image resources: {len(result.image_resources)}."
                ),
            )
            self.after(
                0,
                lambda: messagebox.showinfo(
                    "Extraction complete",
                    f"Output folder:\n{config.document_output_dir.resolve()}",
                ),
            )
        except Exception as exc:  # noqa: BLE001
            self.after(0, lambda: self.status_var.set("Failed. See message."))
            self.after(0, lambda: messagebox.showerror("Error", str(exc)))
        finally:
            self.after(0, lambda: self.run_button.config(state="normal"))


def main() -> None:
    app = PDFParserGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
