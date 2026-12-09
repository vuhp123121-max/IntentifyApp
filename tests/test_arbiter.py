import unittest
from unittest.mock import Mock

from arbiter import classify_with_arbiter


class ArbiterTests(unittest.TestCase):
    def setUp(self):
        self.model = Mock()
        self.model.intents = ["book_flight", "plan_trip"]
        self.model.predict.return_value = {
            "intent": "book_flight",
            "confidence": 0.95,
            "scores": [],
        }
        self.ollama = Mock()

    def test_confident_english_uses_pytorch_only(self):
        result = classify_with_arbiter("Book a flight to Rome", "English", "English", self.model, self.ollama)
        self.ollama.assert_not_called()
        self.assertEqual(result["source"], "PyTorch (local)")

    def test_low_confidence_routes_to_ollama(self):
        self.model.predict.return_value["confidence"] = 0.4
        self.ollama.return_value = Mock(
            intent="plan_trip", self_reported_confidence=0.8, reasoning="Plan request.", status="ok", error=None
        )
        result = classify_with_arbiter("Help with my travel", "English", "English", self.model, self.ollama)
        self.ollama.assert_called_once()
        self.assertEqual(result["intent"], "plan_trip")
        self.assertNotIn("confidence", result)
        self.assertEqual(result["self_reported_confidence"], 0.8)

    def test_vietnamese_routes_to_ollama(self):
        classify_with_arbiter("Tôi muốn đặt vé", "Tiếng Việt", "Tiếng Việt", self.model, self.ollama)
        self.ollama.assert_called_once()


if __name__ == "__main__":
    unittest.main()
