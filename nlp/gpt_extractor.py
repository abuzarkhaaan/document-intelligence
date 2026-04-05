from __future__ import annotations

import json
from typing import Any

from openai import OpenAI


class GPTExtractor:
    def __init__(self, config: dict[str, Any]) -> None:
        self.client = OpenAI()
        self.model = config["openai"]["model"]
        self.temperature = config["openai"].get("temperature", 0.1)

    def extract(
        self,
        text: str,
        document_type_hint: str,
        source_name: str | None = None,
    ) -> dict[str, Any]:
        if not text.strip():
            return self._empty_payload(document_type_hint, source_name)
        response = self.client.responses.create(
            model=self.model,
            temperature=self.temperature,
            input=[
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": (
                                "You extract structured enterprise document data. "
                                "Use the type hint when it is correct, but infer the true document type from the text. "
                                "Return valid JSON only."
                            ),
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": (
                                f"Source: {source_name or 'unknown'}\n"
                                f"Document type hint: {document_type_hint}\n\n"
                                "Extract invoice fields, contract clauses, a concise summary, named entities, and any review flags.\n\n"
                                f"Document text:\n{text}"
                            ),
                        }
                    ],
                },
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "document_extraction",
                    "strict": True,
                    "schema": self._schema(),
                }
            },
        )
        if not getattr(response, "output_text", "").strip():
            raise ValueError("Empty response from model")
        return json.loads(response.output_text)

    def _empty_payload(
        self, document_type_hint: str, source_name: str | None
    ) -> dict[str, Any]:
        return {
            "source_name": source_name,
            "document_type": document_type_hint,
            "summary": "",
            "confidence": 0,
            "invoice": {
                "invoice_number": None,
                "vendor_name": None,
                "customer_name": None,
                "invoice_date": None,
                "due_date": None,
                "currency": None,
                "total_amount": None,
                "line_items": [],
            },
            "contract": {
                "title": None,
                "effective_date": None,
                "expiration_date": None,
                "parties": [],
                "governing_law": None,
                "payment_terms": None,
                "termination_clause": None,
                "confidentiality_clause": None,
                "renewal_clause": None,
            },
            "entities": [],
            "flags": ["No OCR text extracted"],
        }

    def _schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "source_name": {"type": ["string", "null"]},
                "document_type": {
                    "type": "string",
                    "enum": ["invoice", "contract", "generic"],
                },
                "summary": {"type": "string"},
                "confidence": {"type": "number"},
                "invoice": {
                    "type": "object",
                    "properties": {
                        "invoice_number": {"type": ["string", "null"]},
                        "vendor_name": {"type": ["string", "null"]},
                        "customer_name": {"type": ["string", "null"]},
                        "invoice_date": {"type": ["string", "null"]},
                        "due_date": {"type": ["string", "null"]},
                        "currency": {"type": ["string", "null"]},
                        "total_amount": {"type": ["string", "null"]},
                        "line_items": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                    },
                    "required": [
                        "invoice_number",
                        "vendor_name",
                        "customer_name",
                        "invoice_date",
                        "due_date",
                        "currency",
                        "total_amount",
                        "line_items",
                    ],
                    "additionalProperties": False,
                },
                "contract": {
                    "type": "object",
                    "properties": {
                        "title": {"type": ["string", "null"]},
                        "effective_date": {"type": ["string", "null"]},
                        "expiration_date": {"type": ["string", "null"]},
                        "parties": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "governing_law": {"type": ["string", "null"]},
                        "payment_terms": {"type": ["string", "null"]},
                        "termination_clause": {"type": ["string", "null"]},
                        "confidentiality_clause": {"type": ["string", "null"]},
                        "renewal_clause": {"type": ["string", "null"]},
                    },
                    "required": [
                        "title",
                        "effective_date",
                        "expiration_date",
                        "parties",
                        "governing_law",
                        "payment_terms",
                        "termination_clause",
                        "confidentiality_clause",
                        "renewal_clause",
                    ],
                    "additionalProperties": False,
                },
                "entities": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "flags": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": [
                "source_name",
                "document_type",
                "summary",
                "confidence",
                "invoice",
                "contract",
                "entities",
                "flags",
            ],
            "additionalProperties": False,
        }
