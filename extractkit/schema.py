"""Declarative extraction schema.

A ``Schema`` is just a named list of ``Field``s. We compile it into (a) a prompt
fragment that tells the LLM exactly what to pull out, and (b) a validator that
coerces and checks the LLM's JSON so callers get clean, typed Python values.
"""
from __future__ import annotations

from dataclasses import dataclass

FIELD_TYPES = {"string", "number", "integer", "boolean", "string[]"}


@dataclass
class Field:
    name: str
    type: str = "string"
    description: str = ""
    required: bool = True

    def __post_init__(self) -> None:
        if self.type not in FIELD_TYPES:
            raise ValueError(
                f"Field '{self.name}': type '{self.type}' invalid. "
                f"Choose one of {sorted(FIELD_TYPES)}."
            )


@dataclass
class Schema:
    name: str
    fields: list[Field]

    def __post_init__(self) -> None:
        if not self.fields:
            raise ValueError("A schema needs at least one field.")
        names = [f.name for f in self.fields]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate field names in schema.")

    # --- prompt side -----------------------------------------------------
    def describe(self) -> str:
        lines = []
        for f in self.fields:
            req = "required" if f.required else "optional (use null if absent)"
            desc = f" — {f.description}" if f.description else ""
            lines.append(f'  • "{f.name}" ({f.type}, {req}){desc}')
        return "\n".join(lines)

    def json_example(self) -> str:
        sample = {f.name: _example_value(f.type) for f in self.fields}
        import json

        return json.dumps(sample)

    # --- validation side -------------------------------------------------
    def validate_row(self, row: dict) -> dict:
        """Coerce/validate a single extracted record against the schema."""
        out: dict = {}
        for f in self.fields:
            val = row.get(f.name, None)
            if val is None or val == "":
                if f.required:
                    out[f.name] = None  # keep the key; mark as missing, don't crash
                else:
                    out[f.name] = None
                continue
            out[f.name] = _coerce(val, f.type, f.name)
        return out

    @classmethod
    def from_dict(cls, data: dict) -> "Schema":
        """Build a Schema from a plain dict (e.g. loaded from JSON/YAML)."""
        fields = [
            Field(
                name=f["name"],
                type=f.get("type", "string"),
                description=f.get("description", ""),
                required=f.get("required", True),
            )
            for f in data["fields"]
        ]
        return cls(name=data.get("name", "Record"), fields=fields)


def _example_value(t: str):
    return {
        "string": "text",
        "number": 0,
        "integer": 0,
        "boolean": True,
        "string[]": ["a", "b"],
    }[t]


def _coerce(val, t: str, field_name: str):
    try:
        if t == "string":
            return str(val)
        if t == "integer":
            return int(float(val))
        if t == "number":
            return float(val)
        if t == "boolean":
            if isinstance(val, str):
                return val.strip().lower() in {"true", "yes", "1", "y"}
            return bool(val)
        if t == "string[]":
            if isinstance(val, list):
                return [str(x) for x in val]
            return [s.strip() for s in str(val).split(",") if s.strip()]
    except (ValueError, TypeError):
        # Coercion failed — return the raw value rather than dropping data.
        return val
    return val
