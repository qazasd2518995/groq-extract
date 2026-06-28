"""Extractor wiring tests with the LLM mocked (no network, no API key)."""
from extractkit import Schema, Field, Extractor
from extractkit import extractor as extractor_mod
from extractkit.export import to_csv


SCHEMA = Schema("Product", [
    Field("name", "string", "product name"),
    Field("price", "number", "price in USD"),
    Field("in_stock", "boolean", "availability", required=False),
])


def test_extract_single(monkeypatch):
    monkeypatch.setattr(
        extractor_mod.llm, "chat_json",
        lambda *a, **k: {"name": "Widget", "price": "19.99", "in_stock": "true"},
    )
    row = Extractor(SCHEMA).extract("The Widget costs $19.99 and is in stock.")
    assert row == {"name": "Widget", "price": 19.99, "in_stock": True}


def test_extract_many_and_csv(monkeypatch):
    monkeypatch.setattr(
        extractor_mod.llm, "chat_json",
        lambda *a, **k: {"records": [
            {"name": "A", "price": 1, "in_stock": True},
            {"name": "B", "price": 2, "in_stock": False},
        ]},
    )
    rows = Extractor(SCHEMA).extract_many("A is $1, B is $2.")
    assert len(rows) == 2
    csv_out = to_csv(rows, SCHEMA)
    assert "name,price,in_stock" in csv_out
    assert "A,1.0,True" in csv_out


def test_extract_unwraps_record_key(monkeypatch):
    # Some models wrap the answer under a "record" key — we should unwrap it.
    monkeypatch.setattr(
        extractor_mod.llm, "chat_json",
        lambda *a, **k: {"record": {"name": "X", "price": 5}},
    )
    row = Extractor(SCHEMA).extract("X is $5")
    assert row["name"] == "X" and row["price"] == 5.0
