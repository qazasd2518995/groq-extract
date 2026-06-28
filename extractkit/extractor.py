"""The Extractor: schema + text → validated structured records.

Two modes:
  • extract()      — pull ONE record matching the schema from a piece of text.
  • extract_many() — pull a LIST of records (e.g. every product in a catalogue).

Both use Groq JSON-mode at temperature 0 for deterministic output, then run the
LLM's JSON through the schema validator so callers get clean typed values.
"""
from __future__ import annotations

from . import llm
from .schema import Schema


class ExtractionError(RuntimeError):
    pass


_SYSTEM = """You are a precise information-extraction engine. Extract the requested
fields from the user's text. Rules:
- Use ONLY information present in the text. If a field is not stated, use null.
- Do not guess, infer beyond the text, or hallucinate values.
- Respect the requested type of each field.
Respond ONLY with a JSON object in the exact shape requested."""


class Extractor:
    def __init__(self, schema: Schema, *, model: str | None = None) -> None:
        self.schema = schema
        self.model = model

    # --- single record ---------------------------------------------------
    def extract(self, text: str) -> dict:
        prompt = (
            f"Extract a single {self.schema.name} record with these fields:\n"
            f"{self.schema.describe()}\n\n"
            f'Return JSON shaped like: {self.schema.json_example()}\n\n'
            f"TEXT:\n{text}"
        )
        data = self._call(prompt)
        # The model may wrap the record; accept either {field:...} or {"record":{...}}.
        record = data.get("record", data) if isinstance(data, dict) else {}
        return self.schema.validate_row(record)

    # --- many records ----------------------------------------------------
    def extract_many(self, text: str) -> list[dict]:
        prompt = (
            f"Extract EVERY {self.schema.name} record found in the text. "
            f"Each record has these fields:\n{self.schema.describe()}\n\n"
            f'Return JSON as {{"records": [ {self.schema.json_example()}, ... ]}}.\n'
            f"If none are found, return an empty list.\n\n"
            f"TEXT:\n{text}"
        )
        data = self._call(prompt)
        records = data.get("records", []) if isinstance(data, dict) else []
        if not isinstance(records, list):
            raise ExtractionError("Model did not return a list of records.")
        return [self.schema.validate_row(r) for r in records if isinstance(r, dict)]

    def _call(self, prompt: str) -> dict:
        try:
            return llm.chat_json(
                [
                    {"role": "system", "content": _SYSTEM},
                    {"role": "user", "content": prompt},
                ],
                model=self.model,
            )
        except llm.GroqError as exc:  # pragma: no cover - network path
            raise ExtractionError(str(exc)) from exc
