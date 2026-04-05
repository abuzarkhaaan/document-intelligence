from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipelines.pipeline import DocumentPipeline
from utils.helpers import load_config


def main() -> None:
    config = load_config()
    pipeline = DocumentPipeline(config)
    results = pipeline.run()
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
