"""extractkit — declarative structured information extraction from text, via Groq.

Define the fields you want once, point it at any text, get back validated rows.

    from extractkit import Schema, Field, Extractor

    schema = Schema("Invoice", [
        Field("vendor", "string", "the company that issued the invoice"),
        Field("total", "number", "grand total amount"),
        Field("due_date", "string", "payment due date", required=False),
    ])
    rows = Extractor(schema).extract(text)
"""
from .schema import Schema, Field
from .extractor import Extractor, ExtractionError

__all__ = ["Schema", "Field", "Extractor", "ExtractionError"]
__version__ = "0.1.0"
