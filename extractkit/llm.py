"""Groq chat client with JSON-mode, plus env config."""
from __future__ import annotations

import json
import os
import time

import requests

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
CHAT_MODEL = os.getenv("EXTRACT_MODEL", "llama-3.3-70b-versatile")


class GroqError(RuntimeError):
    pass


def _api_key() -> str:
    key = os.getenv("GROQ_API_KEY", "")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not set. Copy .env.example to .env and add your key.")
    return key


def chat_json(messages: list[dict], *, model: str | None = None, max_tokens: int = 2048,
              max_retries: int = 3) -> dict:
    url = f"{GROQ_BASE_URL}/chat/completions"
    payload = {
        "model": model or CHAT_MODEL,
        "messages": messages,
        "temperature": 0.0,  # deterministic extraction
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }
    headers = {"Authorization": f"Bearer {_api_key()}", "Content-Type": "application/json"}

    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=120)
            if resp.status_code in (429, 500, 502, 503):
                raise GroqError(f"transient {resp.status_code}")
            resp.raise_for_status()
            return json.loads(resp.json()["choices"][0]["message"]["content"])
        except (requests.RequestException, GroqError, json.JSONDecodeError) as exc:
            last_err = exc
            if attempt < max_retries - 1:
                time.sleep(2**attempt)
    raise GroqError(f"Groq JSON request failed after {max_retries} attempts: {last_err}")
