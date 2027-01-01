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


VIETNAMESE_INTENT_REASONS = {
    "book_flight": "Yêu cầu này nói về việc tìm hoặc đặt chuyến bay.",
    "book_hotel": "Yêu cầu này liên quan đến đặt phòng hoặc tiện nghi lưu trú.",
    "cancel_order": "Người dùng muốn hủy một đặt chỗ hiện có hoặc hỏi về hoàn tiền.",
    "check_baggage": "Yêu cầu này hỏi về hành lý, hạn mức, kích thước hoặc phí.",
    "check_visa": "Yêu cầu này hỏi về visa, giấy tờ hoặc điều kiện nhập cảnh.",
    "check_weather": "Người dùng muốn biết tình hình hoặc dự báo thời tiết.",
    "get_directions": "Yêu cầu này hỏi đường đi, lộ trình hoặc thời gian di chuyển.",
    "modify_booking": "Người dùng muốn thay đổi chi tiết của một đặt chỗ hiện có.",
    "out_of_scope": "Nội dung này nằm ngoài các yêu cầu du lịch mà ứng dụng hỗ trợ.",
    "plan_trip": "Người dùng muốn lên lịch trình hoặc sắp xếp hoạt động cho chuyến đi.",
    "rent_car": "Yêu cầu này liên quan đến thuê xe, loại xe hoặc thời gian nhận trả.",
    "travel_alert": "Yêu cầu này liên quan đến cảnh báo, sự cố hoặc rủi ro khi đi du lịch.",
}


def _translate_reasoning_to_vietnamese(reasoning: str, intent: str) -> str:
    schema = {
        "type": "object",
        "properties": {"translation": {"type": "string"}},
        "required": ["translation"],
        "additionalProperties": False,
    }

    def validate(data):
        translation = data.get("translation")
        if not isinstance(translation, str) or not translation.strip():
            raise ValueError("translation must be a non-empty string.")

    result = request_json(
        [
            {
                "role": "system",
                "content": (
                    "Translate the supplied classification explanation into natural Vietnamese. "
                    "Use common, clear Vietnamese wording rather than a word-for-word translation. "
                    "For example, translate 'scams targeting tourists' as 'lừa đảo nhắm vào khách "
                    "du lịch'. Preserve the explanation's meaning and uncertainty; do not add or "
                    "remove reasons. Keep the canonical intent label, names, dates, and numbers "
                    "unchanged. Return only a concise Vietnamese translation."
                ),
            },
            {
                "role": "user",
                "content": f"Intent: {intent}\nExplanation to translate: {reasoning}",
            },
        ],
        schema,
        validate,
        temperature=0,
    )
    if result.status == "ok":
        translated = result.data["translation"].strip()
        if translated.casefold() != reasoning.strip().casefold():
            return translated
    return VIETNAMESE_INTENT_REASONS[intent]


def classify_intent(
    sentence: str,
    input_language: str = "English",
    output_language: str = "Tiếng Việt",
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
        "Classify the user's complete text by its main travel-related intent. Choose exactly "
        "one label; for a paragraph, use its main purpose rather than a mentioned keyword. "
        f"The input language is {input_language}. Intent definitions: "
        "book_flight: search for or purchase a new flight, or choose its route, dates, seat "
        "class, or one-way/return options; "
        "book_hotel: make a new hotel, resort, or homestay reservation, including room type, "
        "guests, nights, or amenities; "
        "cancel_order: the customer wants to cancel an existing travel reservation or order, "
        "or asks for its refund; "
        "check_baggage: ask about luggage allowance, size, weight, fees, restrictions, or "
        "handling; "
        "check_visa: ask about visa requirements, eligibility, documents, or entry permission; "
        "check_weather: ask about weather conditions or forecasts for a place or time; "
        "get_directions: ask for a route or how to reach a destination, including travel time "
        "or directions; "
        "modify_booking: change details of an existing reservation without cancelling it; "
        "out_of_scope: a request unrelated to travel services or travel information; "
        "plan_trip: ask for help planning an itinerary, destinations, activities, or a travel "
        "schedule; "
        "rent_car: hire a car or motorcycle, or ask about rental type, price, pickup, or return; "
        "travel_alert: any travel-related warning, safety risk affecting tourists, scams targeting "
        "travelers, disruption or closure, strike, natural disaster, flood or blocked road, fire "
        "or smoke impact, travel ban, "
        "or entry-rule change. "
        "Distinctions: cancelling the customer's reservation is cancel_order; changing an "
        "existing reservation is modify_booking; an official airline or authority disruption "
        "notice is travel_alert; a weather forecast is check_weather while an official travel "
        "warning is travel_alert; asking for directions is get_directions while hiring a vehicle "
        "is rent_car; a question only about luggage rules is check_baggage even if it mentions "
        "a flight. "
        "Decision rules: first identify the requested action, then select its service category. "
        "New ticket search, flight availability, fare, route, cabin class, or seat choice is "
        "book_flight. A new hotel, room, resort, guests, nights, check-in, or room amenity is "
        "book_hotel. A car or motorcycle plus rental type, pickup/drop-off, insurance, driver, "
        "accessory, or rental period is rent_car. Do not treat a new booking as a modification. "
        "For an already-existing reservation, changing a passenger, date, segment, room, seat, "
        "or rental detail while keeping it is modify_booking; move a return flight/date is also "
        "modify_booking. Choose cancel_order only for an explicit request to cancel an existing "
        "booking or obtain its refund. Luggage weight, allowance, fees, size, or restrictions is "
        "check_baggage; hotel room features such as a cot, lift, adjoining rooms, or quiet room "
        "are book_hotel, not baggage. Visa need, renewal, eligibility, or documents is check_visa; "
        "a newly announced entry-rule change, travel ban, official warning, safety notice, "
        "closure, strike, or disruption is travel_alert. A forecast is check_weather. A route "
        "between a stated origin and destination or its journey time is get_directions; suggesting "
        "an itinerary, sightseeing route around a city, or several flexible stops is plan_trip. "
        "A travel mention inside an unrelated factual or calculation request does not change its "
        "label from out_of_scope. In a long sentence, prioritize the main request, not background "
        "details or a single distracting keyword. Examples: find a new return flight -> book_flight; "
        "move the return date on an existing ticket -> modify_booking; cancel that ticket and "
        "refund it -> cancel_order; reserve a quiet hotel room with a cot -> book_hotel; ask how "
        "many kilograms of luggage are allowed -> check_baggage; ask whether a six-hour transit "
        "requires a visa -> check_visa; ask whether it will rain tomorrow -> check_weather; ask "
        "how to reach the station from the airport -> get_directions; plan three days of flexible "
        "sightseeing stops -> plan_trip; hire an automatic car at the airport -> rent_car; check "
        "an official airport closure notice -> travel_alert; ask for Estonia's capital -> "
        "out_of_scope. "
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
        reasoning=(
            _translate_reasoning_to_vietnamese(data["reasoning"], data["intent"])
            if output_language == "Tiếng Việt"
            else data["reasoning"]
        ),
    )
