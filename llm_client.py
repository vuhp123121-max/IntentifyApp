"""Intent classification adapter built on the shared Ollama client."""

from dataclasses import dataclass

from ollama_client import INTENTS, request_json


@dataclass
class IntentPrediction:
    intent: str | None
    self_reported_confidence: float | None
    reasoning: str
    status: str = "ok"
    error: str | None = None


def classify_intent(
    sentence: str,
    input_language: str = "English",
    output_language: str = "English",
    allowed_intents=None,
    suggested_intent: str | None = None,
    suggested_confidence: float | None = None,
) -> IntentPrediction:
    """Classify text; Ollama's self-reported confidence is informational only."""
    if not sentence.strip():
        raise ValueError("The input sentence cannot be empty.")
    allowed_intents = tuple(allowed_intents or INTENTS)
    if not allowed_intents or any(label not in INTENTS for label in allowed_intents):
        raise ValueError("Allowed intents must be selected from the supported labels.")

    prompt = (
        "Classify the user's complete text into exactly one primary intent. For a paragraph, "
        "use its main purpose rather than a mentioned keyword. The input language is "
        f"{input_language}. Supported intents: "
        "book_flight: search, compare, or make a new flight booking; "
        "book_hotel: search for or book lodging; cancel_order: cancel an existing booking; "
        "check_weather: ask about weather; get_directions: ask for a route; "
        "rent_car: rent a vehicle; travel_alert: travel warnings, advisories, safety risks, "
        "or disruptions; check_visa: ask about visa or entry-permit requirements; "
        "plan_trip: choose destinations, activities, or an itinerary; check_baggage: ask about "
        "luggage allowance, size, weight, carry-on rules, or fees; modify_booking: change an "
        "existing reservation's date, time, passenger, seat, or other details; "
        "out_of_scope: no supported intent is the main purpose or the text is ambiguous. "
        f"Choose exactly one of: {', '.join(allowed_intents)}. Return a confidence estimate "
        f"from 0 to 1 and a brief explanation in {output_language}. Do not provide private "
        "chain-of-thought; give only a short reason."
    )
    if suggested_intent is not None:
        prompt += (
            f" A local TF-IDF model predicted '{suggested_intent}' with score "
            f"{float(suggested_confidence or 0):.4f}; independently review the full text."
        )

    schema = {
        "type": "object",
        "properties": {
            "intent": {"type": "string", "enum": list(allowed_intents)},
            "self_reported_confidence": {"type": "number", "minimum": 0, "maximum": 1},
            "reasoning": {"type": "string"},
        },
        "required": ["intent", "self_reported_confidence", "reasoning"],
        "additionalProperties": False,
    }

    def validate(data):
        intent = data.get("intent")
        confidence = data.get("self_reported_confidence")
        reasoning = data.get("reasoning")
        if intent not in allowed_intents:
            raise ValueError(f"Unsupported intent: {intent!r}")
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise ValueError("self_reported_confidence must be a number from 0 to 1.")
        if not isinstance(reasoning, str):
            raise ValueError("reasoning must be a string.")

    result = request_json(
        [
            {"role": "system", "content": prompt},
            {"role": "user", "content": sentence.strip()},
        ],
        schema,
        validate,
        temperature=0,
    )
    if result.status != "ok":
        return IntentPrediction(None, None, "", status="invalid", error=result.error)
    data = result.data
    return IntentPrediction(
        intent=data["intent"],
        self_reported_confidence=float(data["self_reported_confidence"]),
        reasoning=data["reasoning"],
    )
