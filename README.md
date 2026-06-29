# extractkit

[![CI](https://github.com/qazasd2518995/extractkit/actions/workflows/ci.yml/badge.svg)](https://github.com/qazasd2518995/extractkit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

Declarative structured-information extraction from unstructured text. Declare a
schema of typed fields once; the LLM extracts grounded values (null when not
stated), which are then coerced, validated, and exported as JSON or CSV.
Available as a library, a CLI, and a FastAPI server. Inference runs on the Groq
API.

Turning unstructured text (emails, invoices, product descriptions, resumes,
support tickets) into structured rows traditionally meant brittle regular
expressions or a custom-trained NER model. extractkit instead asks you to
describe the fields you want: their names, types, and an optional natural-language
description. The model performs the extraction grounded in the source text,
returning `null` for anything the text does not state rather than inventing a
value. The result is validated and coerced to real Python types before export.

## Features

- Declarative schemas with `string`, `number`, `integer`, `boolean`, and
  `string[]` field types, each required or optional.
- Grounded extraction: temperature 0 and an explicit instruction to use `null`
  when a field is not stated, rather than guessing.
- Type coercion and validation of model output: `"19.99"` becomes `19.99`,
  `"yes"` becomes `True`, `"a, b"` becomes `["a", "b"]`.
- Single-record (`extract`) and multi-record (`extract_many`) modes.
- JSON and CSV export.
- Three interfaces over the same core: Python library, command-line tool, and
  FastAPI HTTP server.
- Nine unit tests with the network mocked, so CI runs without an API key.

## How it works

```
schema (typed fields) ──> prompt fragment ──┐
                                             ├──> Groq JSON-mode (temp 0) ──> raw JSON
text ────────────────────────────────────────┘                                  │
                                                                                 v
                                              schema validator (coerce + check) ──> typed rows ──> JSON / CSV
```

A `Schema` is a named list of `Field`s. It compiles into two things: a prompt
fragment that tells the model exactly which fields to pull out, and a validator
that coerces and checks the returned JSON so callers receive clean, typed Python
values. Requests to the Groq chat API use JSON-mode at temperature 0 for
deterministic output, with bounded retries on transient errors.

## Installation

```bash
git clone https://github.com/qazasd2518995/extractkit.git
cd extractkit

python -m venv venv && source venv/bin/activate
pip install -e .

cp .env.example .env   # add your Groq API key (https://console.groq.com/keys)
```

## Usage

### Library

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

`samples/product_schema.json` declares the fields `name`, `price`, `category`,
and `in_stock`. Run it against the sample text and export CSV:

```bash
extractkit --schema samples/product_schema.json --file samples/products.txt --many --format csv
```

```csv
name,price,category,in_stock
AeroChair ergonomic office chair,249.0,Furniture,True
BrightDesk LED lamp,39.99,Lighting,
QuietType mechanical keyboard,89.5,Electronics,False
TrailPack 30L hiking backpack,120.0,Outdoor,True
```

`BrightDesk` has an empty `in_stock` because the source text did not state its
availability; the extractor left it `null` rather than guessing.

Other invocations:

```bash
# single record from a file
extractkit --schema schemas/invoice.json --file invoice.txt

# many records, read from stdin, written as CSV
cat catalogue.txt | extractkit --schema schemas/product.json --many --format csv
```

### API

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

The server also exposes `GET /healthz` for liveness checks.

### Schema format

A schema is a JSON object with a `name` and a list of `fields`. Each field has a
`name`, an optional `type` (default `string`), an optional `description`, and an
optional `required` flag (default `true`).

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
| `string` | any value | `"42"` |
| `integer` | numeric strings or floats | `12` |
| `number` | numeric strings | `19.99` |
| `boolean` | `yes` / `true` / `1` / `y` | `True` |
| `string[]` | a list or a comma-separated string | `["a", "b"]` |

## Configuration

Configuration is read from environment variables, optionally via a `.env` file.

| Variable | Required | Default | Description |
|---|---|---|---|
| `GROQ_API_KEY` | Yes | none | Groq API key used for inference. |
| `EXTRACT_MODEL` | No | `llama-3.3-70b-versatile` | Chat model used for extraction. |
| `GROQ_BASE_URL` | No | `https://api.groq.com/openai/v1` | Base URL for the Groq-compatible API. |

## Testing

```bash
pip install -e . pytest
pytest -q
```

The suite contains nine tests. The Groq client is mocked, so the tests require no
network access and no API key.

## Project layout

```
extractkit/
  schema.py     declarative schema: prompt fragment plus validator and coercion
  extractor.py  extract() and extract_many() over the Groq JSON-mode client
  export.py     JSON and CSV exporters
  llm.py        Groq client (JSON-mode, retries, env configuration)
  cli.py        command-line entry point
  api.py        FastAPI application
tests/          unit tests (network mocked)
samples/        example schema and text
```

## License

MIT. See [LICENSE](LICENSE).
