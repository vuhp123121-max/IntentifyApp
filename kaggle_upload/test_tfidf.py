"""Evaluate the saved TF-IDF + Logistic Regression intent model."""

import csv
from pathlib import Path

from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split

from tfidf_intent import TfidfIntentClassifier


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "dataset" / "intents_8intent.csv"
MODEL_PATH = ROOT / "model" / "intent_tfidf.joblib"


def main():
    with DATA_PATH.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    sentences = [row["sentence"].strip() for row in rows]
    labels = [row["intent"].strip() for row in rows]
    _, val_x, _, val_y = train_test_split(
        sentences, labels, test_size=0.2, random_state=42, stratify=labels
    )

    model = TfidfIntentClassifier.load(MODEL_PATH)
    predictions = model.classifier.predict(model.vectorizer.transform(val_x))
    print(f"Validation accuracy: {accuracy_score(val_y, predictions):.2%}")
    print(f"Macro F1: {f1_score(val_y, predictions, average='macro'):.4f}")
    print(classification_report(val_y, predictions, zero_division=0))


if __name__ == "__main__":
    main()
