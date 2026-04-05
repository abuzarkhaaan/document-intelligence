from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.helpers import load_config, resolve_path


def main() -> None:
    config = load_config()
    output_dir = resolve_path(config["paths"]["output_dir"])
    files = sorted(output_dir.glob("*.json"))
    records = [json.loads(path.read_text(encoding="utf-8")) for path in files]
    summary = {
        "documents": len(records),
        "document_types": _count_document_types(records),
        "flagged_documents": sum(1 for record in records if record["structured_data"]["flags"]),
    }
    print(json.dumps(summary, indent=2))


def _count_document_types(records: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        key = record["structured_data"]["document_type"]
        counts[key] = counts.get(key, 0) + 1
    return counts


if __name__ == "__main__":
    main()
