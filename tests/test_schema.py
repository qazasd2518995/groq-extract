"""Schema validation + type coercion tests (no network)."""
import pytest

from extractkit.schema import Schema, Field


def test_rejects_unknown_type():
    with pytest.raises(ValueError):
        Field("x", "datetime")


def test_rejects_duplicate_fields():
    with pytest.raises(ValueError):
        Schema("S", [Field("a"), Field("a")])


def test_rejects_empty_schema():
    with pytest.raises(ValueError):
        Schema("S", [])


def test_coercion_of_types():
    schema = Schema("Rec", [
        Field("count", "integer"),
        Field("price", "number"),
        Field("active", "boolean"),
        Field("tags", "string[]"),
        Field("name", "string"),
    ])
    row = schema.validate_row(
        {"count": "12", "price": "9.99", "active": "yes", "tags": "a, b, c", "name": 42}
    )
    assert row["count"] == 12 and isinstance(row["count"], int)
    assert row["price"] == 9.99
    assert row["active"] is True
    assert row["tags"] == ["a", "b", "c"]
    assert row["name"] == "42"


def test_missing_required_field_becomes_none():
    schema = Schema("Rec", [Field("vendor", "string", required=True)])
    assert schema.validate_row({})["vendor"] is None


def test_from_dict_roundtrip():
    data = {"name": "Person", "fields": [
        {"name": "full_name", "type": "string", "description": "name"},
        {"name": "age", "type": "integer", "required": False},
    ]}
    schema = Schema.from_dict(data)
    assert schema.name == "Person"
    assert schema.fields[1].required is False
