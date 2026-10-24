"""Classify a sentence with the OpenAI API."""

import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field


# Load the project-level .env, even when the app is started from another folder.
load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

IntentName = Literal[
    "book_flight",
    "cancel_order",
    "check_weather",
    "out_of_scope",
]


class IntentPrediction(BaseModel):
    intent: IntentName
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str


def classify_intent(
    sentence: str,
    input_language: str = "English",
    output_language: str = "English",
) -> IntentPrediction:
    """Return an intent, a model-estimated confidence, and a short explanation."""
    if not sentence.strip():
        raise ValueError("The input sentence cannot be empty.")

    client = OpenAI()
    response = client.chat.completions.parse(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify the user's sentence into exactly one intent. "
                    "The input language is "
                    f"{input_language}. Supported intents: book_flight means booking a flight; "
                    "cancel_order means cancelling an order; check_weather means asking about "
                    "weather. Use out_of_scope when none clearly applies or the request is "
                    "ambiguous. Return a confidence estimate from 0 to 1 and a brief "
                    f"explanation written in {output_language}. Do not include private "
                    "chain-of-thought; give only a short reason based on the request."
                ),
            },
            {"role": "user", "content": sentence.strip()},
        ],
        response_format=IntentPrediction,
    )

    message = response.choices[0].message
    if message.refusal:
        raise RuntimeError("The model declined to classify this sentence.")
    if message.parsed is None:
        raise RuntimeError("The model did not return a valid intent result.")

    return message.parsed
