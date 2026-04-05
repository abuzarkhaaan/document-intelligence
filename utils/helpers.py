from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    config_path = Path(path) if path else project_root() / "configs" / "config.yaml"
    with config_path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def resolve_path(relative_path: str) -> Path:
    return project_root() / relative_path


def ensure_dirs(*paths: Path) -> None:
    for path in paths:
        Path(path).mkdir(parents=True, exist_ok=True)


def list_documents(directory: Path, supported_extensions: list[str]) -> list[Path]:
    allowed = {suffix.lower() for suffix in supported_extensions}
    return sorted(
        path
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() in allowed
    )


def save_json(payload: dict[str, Any], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2, ensure_ascii=False)


def output_path_for(source_file: Path, output_dir: Path) -> Path:
    return output_dir / f"{source_file.stem}.json"


def detect_document_type(text: str) -> str:
    lowered = text.lower()
    invoice_terms = ("invoice", "bill to", "invoice number", "due date", "total")
    contract_terms = ("agreement", "parties", "term", "termination", "governing law")
    if sum(term in lowered for term in invoice_terms) >= 2:
        return "invoice"
    if sum(term in lowered for term in contract_terms) >= 2:
        return "contract"
    return "generic"
