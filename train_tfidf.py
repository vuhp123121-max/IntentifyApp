"""Train and evaluate TF-IDF + Logistic Regression intent classification."""

import csv
import json
import time
from pathlib import Path

from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split

from tfidf_intent import TfidfIntentClassifier


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "dataset" / "intents_8intent.csv"
MODEL_PATH = ROOT / "model" / "intent_tfidf.joblib"
METRICS_PATH = ROOT / "model" / "intent_tfidf_metrics.json"
OLLAMA_LABELS_PATH = ROOT / "data" / "annotations" / "intents_ollama_labeled.csv"
SEED = 42


def main():
    with DATA_PATH.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    rows = [row for row in rows if row.get("sentence", "").strip() and row.get("intent", "").strip()]
    if not rows:
        raise ValueError(f"No usable sentence/intent rows found in {DATA_PATH}")

    sentences = [row["sentence"].strip() for row in rows]
    labels = [row["intent"].strip() for row in rows]
    train_x, val_x, train_y, val_y = train_test_split(
        sentences, labels, test_size=0.2, random_state=SEED, stratify=labels
    )

    # Only manually reviewed Ollama labels are appended to training data.
    # Keep validation examples out of this pool to preserve an untouched score.
    if OLLAMA_LABELS_PATH.exists():
        known_sentences = set(sentences)
        allowed_intents = set(labels)
        with OLLAMA_LABELS_PATH.open("r", encoding="utf-8-sig", newline="") as stream:
            labeled_rows = list(csv.DictReader(stream))
        added = 0
        for row in labeled_rows:
            sentence = row.get("sentence", "").strip()
            intent = row.get("intent", "").strip()
            reviewed = row.get("reviewed", "").strip().lower() in {"true", "1", "yes"}
            if not reviewed or not sentence or intent not in allowed_intents or sentence in known_sentences:
                continue
            train_x.append(sentence)
            train_y.append(intent)
            known_sentences.add(sentence)
            added += 1
        print(f"Added {added} reviewed Ollama-labeled examples to training data.")

    started = time.perf_counter()
    model = TfidfIntentClassifier.train(train_x, train_y)
    elapsed = time.perf_counter() - started
    predictions = model.classifier.predict(model.vectorizer.transform(val_x))

    metrics = {
        "accuracy": accuracy_score(val_y, predictions),
        "macro_f1": f1_score(val_y, predictions, average="macro"),
        "train_seconds": elapsed,
        "train_count": len(train_x),
        "validation_count": len(val_x),
        "intents": list(model.intents),
        "classification_report": classification_report(val_y, predictions, output_dict=True),
    }
    model.save(MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Validation accuracy: {metrics['accuracy']:.2%}")
    print(f"Macro F1: {metrics['macro_f1']:.4f}")
    print(f"Training time: {elapsed:.2f}s")
    print(f"Model saved: {MODEL_PATH}")
    print(f"Metrics saved: {METRICS_PATH}")


if __name__ == "__main__":
    main()
