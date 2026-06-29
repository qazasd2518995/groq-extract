"""CLI for declarative extraction.

Define a schema in a small JSON file, then point it at text:

    python -m extractkit.cli --schema schemas/invoice.json --file invoice.txt
    cat resumes.txt | python -m extractkit.cli --schema schemas/person.json --many --format csv
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .export import to_csv, to_json
from .extractor import Extractor
from .schema import Schema


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(
        prog="extractkit",
        description="Extract structured data from text using a declarative schema (Groq).",
    )
    p.add_argument("--schema", required=True, help="path to a JSON schema file")
    p.add_argument("--file", help="text file to extract from (default: stdin)")
    p.add_argument("--many", action="store_true", help="extract a list of records")
    p.add_argument("--format", choices=["json", "csv"], default="json")
    p.add_argument("--version", action="version", version=f"extractkit {__version__}")
    args = p.parse_args(argv)

    schema = Schema.from_dict(json.loads(Path(args.schema).read_text(encoding="utf-8")))
    text = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
    if not text.strip():
        print("Error: no input text provided.", file=sys.stderr)
        sys.exit(1)

    extractor = Extractor(schema)
    if args.many:
        rows = extractor.extract_many(text)
    else:
        rows = [extractor.extract(text)]

    if args.format == "csv":
        print(to_csv(rows, schema), end="")
    else:
        print(to_json(rows))
    print(f"Extracted {len(rows)} record(s).", file=sys.stderr)


if __name__ == "__main__":
    main()
