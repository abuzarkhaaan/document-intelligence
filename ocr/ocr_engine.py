from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pytesseract
from pdf2image import convert_from_path
from PIL import Image


class OCREngine:
    image_suffixes = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}

    def __init__(self, config: dict) -> None:
        self.language = config["ocr"].get("language", "eng")
        self.tesseract_cmd = config["ocr"].get("tesseract_cmd")
        if self.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = self.tesseract_cmd

    def extract_text(self, file_path: str | Path) -> str:
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            pages = convert_from_path(str(path))
            return self._merge(self._image_to_text(page) for page in pages)
        if suffix in self.image_suffixes:
            with Image.open(path) as image:
                return self._image_to_text(image)
        raise ValueError(f"Unsupported file type: {path.suffix}")

    def _image_to_text(self, image: Image.Image) -> str:
        return pytesseract.image_to_string(image, lang=self.language).strip()

    def _merge(self, chunks: Iterable[str]) -> str:
        return "\n\n".join(chunk.strip() for chunk in chunks if chunk.strip())
