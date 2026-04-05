# Enterprise Document Intelligence

Automated contract analysis and invoice processing pipeline built with OCR and GPT-based extraction.

## Features

- OCR for PDFs and image documents
- GPT extraction for invoice fields and contract clauses
- JSON outputs for downstream systems
- Modular, production-style Python structure

## Quick Start

```bash
pip install -r requirements.txt
```

Set `OPENAI_API_KEY`, install Tesseract OCR and Poppler, place files in `data/raw/`, then run:

```bash
python scripts/run_pipeline.py
```

Outputs are written to `results/outputs/`.
