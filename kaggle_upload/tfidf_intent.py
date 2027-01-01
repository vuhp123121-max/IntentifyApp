"""TF-IDF + Logistic Regression intent model used by the local UI."""

from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


class TfidfIntentClassifier:
    def __init__(self, vectorizer, classifier, intents):
        self.vectorizer = vectorizer
        self.classifier = classifier
        self.intents = list(intents)

    @classmethod
    def train(cls, sentences, labels):
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=50000)
        features = vectorizer.fit_transform(sentences)
        classifier = LogisticRegression(max_iter=1000, class_weight="balanced")
        classifier.fit(features, labels)
        return cls(vectorizer, classifier, classifier.classes_)

    def predict(self, sentence):
        features = self.vectorizer.transform([sentence])
        probabilities = self.classifier.predict_proba(features)[0]
        best_index = probabilities.argmax()
        scores = sorted(
            zip(self.classifier.classes_, probabilities), key=lambda item: item[1], reverse=True
        )
        return {
            "intent": str(self.classifier.classes_[best_index]),
            "confidence": float(probabilities[best_index]),
            "scores": [{"intent": str(label), "score": float(score)} for label, score in scores],
        }

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, path)

    @classmethod
    def load(cls, path):
        return joblib.load(path)
