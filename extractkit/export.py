"""Export extracted records to CSV / JSON."""
from __future__ import annotations

import csv
import io
import json

from .schema import Schema


def to_csv(rows: list[dict], schema: Schema) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=[f.name for f in schema.fields])
    writer.writeheader()
    for row in rows:
        writer.writerow({k: _flatten(v) for k, v in row.items()})
    return buf.getvalue()


def to_json(rows: list[dict]) -> str:
    return json.dumps(rows, indent=2, ensure_ascii=False)


def _flatten(v):
    return ", ".join(map(str, v)) if isinstance(v, list) else v
