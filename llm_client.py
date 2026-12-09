"""Classify travel intents with a local Ollama model."""

import os
from dataclasses import dataclass
from pathlib import Path

import requests
from dotenv import load_dotenv


ENV_PATH = Path(__file__).resolve().parent / ".env"
DEFAULT_HOST = "http://localhost:11434"
DEFAULT_MODEL = "qwen3:8b"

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
class IntentPrediction:
    intent: str
    confidence: float
    reasoning: str


def classify_intent(
    sentence: str,
    input_language: str = "English",
    output_language: str = "English",
    allowed_intents=None,
    suggested_intent: str | None = None,
    suggested_confidence: float | None = None,
) -> IntentPrediction:
    """Return an intent, a model-estimated confidence, and a short explanation."""
    if not sentence.strip():
        raise ValueError("The input sentence cannot be empty.")
    allowed_intents = tuple(allowed_intents or INTENTS)
    if not allowed_intents:
        raise ValueError("At least one allowed intent must be provided.")

    # Reload configuration on each request so model/host changes take effect.
    load_dotenv(ENV_PATH, override=True)
    host = os.getenv("OLLAMA_HOST", DEFAULT_HOST).rstrip("/")
    model_name = os.getenv("OLLAMA_MODEL", DEFAULT_MODEL)

    system_prompt = (
        "Classify the user's complete text into exactly one primary intent. "
        "For a paragraph, infer its main purpose from the whole passage; do not classify "
        "only by a mentioned keyword. The input language is "
        f"{input_language}. Supported intents: "
        "book_flight means searching for, comparing, or making a new flight booking; "
        "book_hotel means searching for or booking lodging; "
        "cancel_order means cancelling an existing booking or order; "
        "check_weather means asking about weather conditions or forecasts; "
        "get_directions means asking for a route or navigation; "
        "rent_car means renting a car or other vehicle; "
        "travel_alert means travel warnings, advisories, safety risks, disruptions, "
        "or official information that helps travelers stay safe. A passage explaining "
        "why travel alerts matter belongs to travel_alert even if it mentions weather "
        "as an example. check_visa means asking about visa or entry-permit requirements, "
        "eligibility, documents, or application steps; it is about entry permission, "
        "not planning places to visit. plan_trip means creating or adjusting an itinerary, "
        "choosing activities, destinations, or a travel schedule; use get_directions for "
        "navigation to a specific place. check_baggage means asking about luggage allowance, "
        "bag size or weight, carry-on rules, or baggage fees. modify_booking means changing "
        "an existing reservation's date, time, passenger details, seat, or other booking "
        "details; use cancel_order when the user wants to cancel it. Use out_of_scope when "
        "no supported travel intent is the main "
        "purpose or the text is ambiguous. Choose only from these dataset labels: "
        f"{', '.join(allowed_intents)}. Return a confidence estimate from 0 to 1 "
        f"and a brief explanation written in {output_language}. Do not provide private "
        "chain-of-thought; give only a short reason based on the request."
    )
    if suggested_intent is not None:
        system_prompt += (
            f" A TF-IDF classifier predicted '{suggested_intent}' with confidence "
            f"{float(suggested_confidence or 0):.4f}. Independently review the full text; "
            "you may agree or choose a different allowed label."
        )
    schema = {
        "type": "object",
        "properties": {
            "intent": {"type": "string", "enum": list(allowed_intents)},
            "confidence": {"type": "number", "minimum": 0, "maximum": 1},
            "reasoning": {"type": "string"},
        },
        "required": ["intent", "confidence", "reasoning"],
    }

    try:
        response = requests.post(
            f"{host}/api/chat",
            json={
                "model": model_name,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": sentence.strip()},
                ],
                "format": schema,
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=180,
        )
    except requests.ConnectionError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama at " + host + ". Start Ollama and ensure the model "
            + model_name + " is installed (run: ollama pull " + model_name + ")."
        ) from exc
    except requests.Timeout as exc:
        raise RuntimeError("Ollama took too long to respond. Try again or use a smaller model.") from exc

    if response.status_code == 404:
        raise RuntimeError(
            f"Ollama model '{model_name}' was not found. Install it with: ollama pull {model_name}"
        )
    if not response.ok:
        raise RuntimeError(f"Ollama request failed ({response.status_code}): {response.text}")

    try:
        content = response.json()["message"]["content"]
        import json

        result = json.loads(content)
        intent = result["intent"]
        confidence = float(result["confidence"])
        reasoning = str(result["reasoning"])
    except (KeyError, TypeError, ValueError) as exc:
        raise RuntimeError("Ollama returned an invalid classification result.") from exc

    if intent not in allowed_intents or not 0.0 <= confidence <= 1.0:
        raise RuntimeError("Ollama returned an intent or confidence outside the expected range.")
    return IntentPrediction(intent, confidence, reasoning)
