<div align="center">

# 🧩 extractkit — declarative info extraction from text

**Define the fields you want once. Point it at any messy text. Get back clean, typed, validated rows — as JSON or CSV.** Powered by Groq + LLM JSON-mode.

[![CI](https://github.com/qazasd2518995/groq-extract/actions/workflows/ci.yml/badge.svg)](https://github.com/qazasd2518995/groq-extract/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Groq](https://img.shields.io/badge/LLM-Groq-orange)

</div>

---

Turning unstructured text (emails, invoices, product blurbs, resumes, support
tickets) into structured rows used to mean brittle regexes or training a custom
NER model. `extractkit` lets you **declare a schema** — a few named, typed,
described fields — and the LLM does the extraction, **grounded in the text** (it
returns `null` rather than inventing values). Output is validated and coerced to
real Python types, then exported to JSON or CSV.

## ✨ Features

- 🧾 **Declarative schemas** — `string` / `number` / `integer` / `boolean` / `string[]`, required or optional.
- 🎯 **Grounded extraction** — temperature 0, "use null if not stated", no hallucinated values.
- 🔢 **Type coercion + validation** — `"19.99"` → `19.99`, `"yes"` → `True`, `"a, b"` → `["a","b"]`.
- 📦 **One or many** — pull a single record, or every record in a document.
- 📤 **JSON & CSV export** out of the box.
- 🧰 **Library, CLI and FastAPI** interfaces.
- ✅ **9 unit tests**, network mocked — CI runs with no API key.

## 🎬 Demo

`samples/product_schema.json` declares `name`, `price`, `category`, `in_stock`:

```bash
$ extractkit --schema samples/product_schema.json --file samples/products.txt --many --format csv
```

```csv
name,price,category,in_stock
AeroChair ergonomic office chair,249.0,Furniture,True
BrightDesk LED lamp,39.99,Lighting,
QuietType mechanical keyboard,89.5,Electronics,False
TrailPack 30L hiking backpack,120.0,Outdoor,True
```

> Note how `BrightDesk` has an empty `in_stock` — the source text was ambiguous,
> so the extractor correctly left it `null` instead of guessing.

## 🚀 Quickstart

```bash
git clone https://github.com/qazasd2518995/groq-extract.git
cd groq-extract

python -m venv venv && source venv/bin/activate
pip install -e .

cp .env.example .env        # paste your Groq key (https://console.groq.com/keys)
```

### Python library

```python
from extractkit import Schema, Field, Extractor

schema = Schema("Invoice", [
    Field("vendor",   "string", "company that issued the invoice"),
    Field("total",    "number", "grand total amount"),
    Field("due_date", "string", "payment due date", required=False),
])

row = Extractor(schema).extract(open("invoice.txt").read())
print(row)   # {'vendor': 'Acme', 'total': 1240.5, 'due_date': '2026-07-01'}
```

### CLI

```bash
# single record from a file
extractkit --schema schemas/invoice.json --file invoice.txt

# many records, piped in, as CSV
cat catalogue.txt | extractkit --schema schemas/product.json --many --format csv
```

### REST API

```bash
uvicorn extractkit.api:app --reload
```

```bash
curl -X POST localhost:8000/extract -H 'content-type: application/json' -d '{
  "schema": {"name":"Person","fields":[
    {"name":"full_name","type":"string"},
    {"name":"email","type":"string","required":false}
  ]},
  "text": "Contact Jane Doe at jane@example.com.",
  "many": false
}'
```

## 🗂️ Schema format

```json
{
  "name": "Product",
  "fields": [
    { "name": "name",  "type": "string", "description": "the product name" },
    { "name": "price", "type": "number", "description": "price in USD" },
    { "name": "in_stock", "type": "boolean", "required": false }
  ]
}
```

| Type | Coerced from | Example |
|---|---|---|
| `string` | anything | `"42"` |
| `integer` | numeric strings/floats | `12` |
| `number` | numeric strings | `19.99` |
| `boolean` | `yes/true/1/y` | `True` |
| `string[]` | list or comma-string | `["a","b"]` |

## 🧪 Tests

```bash
pip install -e . pytest
pytest -q     # 9 tests, network mocked — no API key required
```

## 🗂️ Layout

```
extractkit/
  schema.py     declarative schema: prompt fragment + validator/coercion
  extractor.py  extract() / extract_many() via Groq JSON-mode
  export.py     JSON / CSV exporters
  llm.py        Groq client (JSON-mode, retries)
  cli.py        `extractkit --schema … --file …`
  api.py        FastAPI endpoint
tests/          unit tests (network mocked)
samples/        example schema + text
```

## 📋 Roadmap

- [ ] Nested / object fields
- [ ] Confidence scores + source spans per field
- [ ] Batch files / directories with progress
- [ ] YAML schemas

## 📄 License

MIT © Justin
