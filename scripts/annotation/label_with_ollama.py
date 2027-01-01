"""Label an unlabeled sentence CSV with local Ollama for human review."""

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from llm_client import classify_intent


DEFAULT_DATA = ROOT / "unlabeled_sentences.csv"
DEFAULT_LABELS = ROOT / "data" / "annotations" / "intents_ollama_labeled.csv"
CANONICAL_DATA = ROOT / "data" / "dataset" / "intents_8intent.csv"


def read_rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or "sentence" not in rows[0]:
        raise ValueError("Input CSV must contain a 'sentence' column.")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output", type=Path, default=DEFAULT_LABELS)
    args = parser.parse_args()

    canonical_rows = read_rows(CANONICAL_DATA)
    allowed_intents = sorted({row["intent"].strip() for row in canonical_rows if row.get("intent", "").strip()})
    source_rows = read_rows(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with args.output.open("w", encoding="utf-8-sig", newline="") as stream:
        fields = ["sentence", "intent", "self_reported_confidence", "reasoning", "status", "error", "reviewed"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for index, row in enumerate(source_rows, start=1):
            sentence = row.get("sentence", "").strip()
            if not sentence:
                continue
            prediction = classify_intent(sentence, allowed_intents=allowed_intents)
            writer.writerow({
                "sentence": sentence,
                "intent": prediction.intent,
                "self_reported_confidence": (
                    f"{prediction.self_reported_confidence:.4f}"
                    if prediction.self_reported_confidence is not None else ""
                ),
                "reasoning": prediction.reasoning,
                "status": prediction.status,
                "error": prediction.error or "",
                "reviewed": "false",
            })
            print(f"[{index}/{len(source_rows)}] {prediction.intent or prediction.status}")

    print(f"Saved labels for review: {args.output}")
    print("Review each intent in the CSV and set reviewed=true only for labels you accept.")


if __name__ == "__main__":
    main()
