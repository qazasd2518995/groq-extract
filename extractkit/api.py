"""FastAPI server for on-demand extraction.

    uvicorn extractkit.api:app --reload

POST /extract  with  {"schema": {...}, "text": "...", "many": false}
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field as PField

from . import __version__
from .extractor import Extractor, ExtractionError
from .schema import Schema

app = FastAPI(
    title="extractkit API",
    version=__version__,
    description="Declarative structured-data extraction from text, powered by Groq.",
)


class FieldIn(BaseModel):
    name: str
    type: str = "string"
    description: str = ""
    required: bool = True


class SchemaIn(BaseModel):
    name: str = "Record"
    fields: list[FieldIn] = PField(..., min_length=1)


class ExtractIn(BaseModel):
    schema_: SchemaIn = PField(..., alias="schema")
    text: str = PField(..., min_length=1)
    many: bool = False

    model_config = {"populate_by_name": True}


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/extract")
def extract(body: ExtractIn) -> dict:
    try:
        schema = Schema.from_dict(body.schema_.model_dump())
        extractor = Extractor(schema)
        rows = extractor.extract_many(body.text) if body.many else [extractor.extract(body.text)]
    except (ValueError, ExtractionError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"count": len(rows), "records": rows}
