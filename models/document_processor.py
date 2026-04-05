from __future__ import annotations

from pathlib import Path
from typing import Any

from nlp.gpt_extractor import GPTExtractor
from ocr.ocr_engine import OCREngine
from utils.helpers import detect_document_type


class DocumentProcessor:
    def __init__(
        self,
        config: dict[str, Any],
        ocr_engine: OCREngine | None = None,
        gpt_extractor: GPTExtractor | None = None,
    ) -> None:
        self.config = config
        self.ocr_engine = ocr_engine or OCREngine(config)
        self.gpt_extractor = gpt_extractor or GPTExtractor(config)

    def process(self, file_path: str | Path) -> dict[str, Any]:
        path = Path(file_path)
        text = self.ocr_engine.extract_text(path)
        document_type_hint = detect_document_type(text)
        structured_data = self.gpt_extractor.extract(
            text=text,
            document_type_hint=document_type_hint,
            source_name=path.name,
        )
        return {
            "source_file": path.name,
            "document_type_hint": document_type_hint,
            "ocr_text": text,
            "structured_data": structured_data,
        }
