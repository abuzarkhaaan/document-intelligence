from __future__ import annotations

from pathlib import Path
from typing import Any

from models.document_processor import DocumentProcessor
from utils.helpers import (
    ensure_dirs,
    list_documents,
    output_path_for,
    resolve_path,
    save_json,
)


class DocumentPipeline:
    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self.raw_dir = resolve_path(config["paths"]["raw_dir"])
        self.processed_dir = resolve_path(config["paths"]["processed_dir"])
        self.output_dir = resolve_path(config["paths"]["output_dir"])
        ensure_dirs(self.raw_dir, self.processed_dir, self.output_dir)
        self.processor = DocumentProcessor(config)

    def run(self) -> list[dict[str, str]]:
        documents = list_documents(
            self.raw_dir,
            self.config["documents"]["supported_extensions"],
        )
        results = []
        for file_path in documents:
            payload = self.processor.process(file_path)
            self._save_processed_text(file_path, payload["ocr_text"])
            output_path = output_path_for(file_path, self.output_dir)
            save_json(payload, output_path)
            results.append(
                {
                    "source_file": file_path.name,
                    "output_file": str(output_path),
                }
            )
        return results

    def _save_processed_text(self, file_path: Path, text: str) -> None:
        target = self.processed_dir / f"{file_path.stem}.txt"
        target.write_text(text, encoding="utf-8")
