"""Route uncertain or Vietnamese PyTorch predictions to local Ollama."""

from __future__ import annotations

import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path


VIETNAMESE_MARKS = re.compile(r"[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]", re.I)
MULTI_INTENT_CUES = re.compile(r"\b(and|also|but|then|plus|as well as)\b|[,;]", re.I)


def classify_with_arbiter(
    sentence: str,
    input_language: str,
    output_language: str,
    primary_model,
    ollama_classifier,
    threshold: float = 0.70,
    log_path: Path | None = None,
    primary_name: str = "PyTorch",
    primary_key: str = "pytorch",
) -> dict:
    """Prefer the selected local classifier and route uncertain text to Ollama."""
    started = time.perf_counter()
    primary = primary_model.predict(sentence)
    route_reasons = []
    if primary["confidence"] < threshold:
        route_reasons.append(f"low_{primary_key}_confidence")
    if VIETNAMESE_MARKS.search(sentence) or input_language == "Tiếng Việt":
        route_reasons.append("vietnamese_input")
    if MULTI_INTENT_CUES.search(sentence):
        route_reasons.append("possible_multiple_intents")

    result = {
        "sentence": sentence,
        "intent": primary["intent"],
        "confidence": primary["confidence"],
        "primary_prediction": {
            "backend": primary_name,
            "intent": primary["intent"],
            "confidence": primary["confidence"],
        },
        "reasoning": f"Dự đoán bằng mô hình {primary_name} đã huấn luyện cục bộ.",
        "source": f"{primary_name} (local)",
        "scores": primary.get("scores", []),
        "status": "ok",
        "route_reason": route_reasons,
        "ollama_review": None,
    }
    ollama_intent = None
    if route_reasons:
        try:
            review = ollama_classifier(
                sentence,
                input_language=input_language,
                output_language=output_language,
                allowed_intents=primary_model.intents,
                suggested_intent=primary["intent"],
                suggested_confidence=primary["confidence"],
            )
            ollama_intent = review.intent
            result["ollama_review"] = {
                "intent": review.intent,
                "self_reported_confidence": review.self_reported_confidence,
                "reasoning": review.reasoning,
                "status": review.status,
                "error": review.error,
            }
            # Keep a high-confidence local prediction when Ollama disagrees; the
            # model's self-reported confidence is not calibrated enough to override it.
            review_is_accepted = (
                review.status == "ok"
                and review.intent in primary_model.intents
                and (primary["confidence"] < threshold or review.intent == primary["intent"])
            )
            if review_is_accepted:
                result.update(
                    intent=review.intent,
                    self_reported_confidence=review.self_reported_confidence,
                    reasoning=review.reasoning,
                    source=f"Ollama (local), routed by {primary_name}",
                    scores=[],
                )
                result.pop("confidence", None)
        except Exception as error:
            result["ollama_review"] = {"status": "invalid", "error": str(error)}

    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "sentence": sentence,
            "primary_backend": primary_name,
            "primary_intent": primary["intent"],
            "primary_confidence": primary["confidence"],
            "ollama_intent": ollama_intent,
            "chosen_intent": result["intent"],
            "chosen_backend": result["source"],
            "route_reason": route_reasons,
            "elapsed_seconds": time.perf_counter() - started,
        }
        with log_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    return result
