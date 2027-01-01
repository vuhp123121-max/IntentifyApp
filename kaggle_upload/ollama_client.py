"""Shared, validated client for structured responses from a local Ollama server."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


ENV_PATH = Path(__file__).resolve().parent / ".env"
DEFAULT_HOST = "http://localhost:11434"
DEFAULT_MODEL = "qwen3:1.7b"
MAX_RETRIES = 2

# This is the single source of truth for supported intent labels.
INTENTS = (
    "book_flight",
    "book_hotel",
    "cancel_order",
    "check_weather",
    "get_directions",
    "rent_car",
    "travel_alert",
    "check_visa",
    "plan_trip",
    "check_baggage",
    "modify_booking",
    "out_of_scope",
)


@dataclass
class JsonResult:
    status: str
    data: dict[str, Any] | None = None
    error: str | None = None
    attempts: int = 0


def request_json(
    messages: list[dict[str, str]],
    schema: dict[str, Any],
    validator,
    *,
    temperature: float = 0,
    timeout: float = 180,
) -> JsonResult:
    """Request and validate JSON; retry invalid outputs twice, then return status=invalid."""
    load_dotenv(ENV_PATH, override=True)
    host = os.getenv("OLLAMA_HOST", DEFAULT_HOST).rstrip("/")
    model_name = os.getenv("OLLAMA_MODEL", DEFAULT_MODEL)
    conversation = list(messages)

    for attempt in range(1, MAX_RETRIES + 2):
        try:
            response = requests.post(
                f"{host}/api/chat",
                json={
                    "model": model_name,
                    "messages": conversation,
                    "format": schema,
                    "stream": False,
                    "think": False,
                    # Keep the model loaded between requests to avoid repeated warm-up.
                    "keep_alive": os.getenv("OLLAMA_KEEP_ALIVE", "30m"),
                    "options": {"temperature": temperature},
                },
                timeout=timeout,
            )
            response.raise_for_status()
            content = response.json()["message"]["content"]
            data = json.loads(content)
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object.")
            validator(data)
            return JsonResult(status="ok", data=data, attempts=attempt)
        except (requests.RequestException, KeyError, TypeError, ValueError) as exc:
            error = str(exc) or exc.__class__.__name__
            if attempt <= MAX_RETRIES:
                conversation.append(
                    {"role": "assistant", "content": "The previous response was invalid."}
                )
                conversation.append(
                    {"role": "user", "content": f"Retry. Correct this validation error: {error}"}
                )

    return JsonResult(status="invalid", error=error, attempts=MAX_RETRIES + 1)
