import unittest
from unittest.mock import Mock, patch

import ui


class UiBackendTests(unittest.TestCase):
    @patch.dict("os.environ", {"INTENT_BACKEND": "tfidf"})
    @patch("ui.classify_with_arbiter")
    @patch("ui._load_intent_model")
    def test_tfidf_is_primary_and_routes_through_ollama_arbiter(self, load_model, arbiter):
        model = Mock()
        model.intents = ["book_flight", "out_of_scope"]
        load_model.return_value = model
        arbiter.return_value = {"intent": "book_flight", "source": "TF-IDF (local)"}

        result = ui._classify("Book me a flight", "English", "English")

        self.assertEqual(result["intent"], "book_flight")
        self.assertIs(arbiter.call_args.args[3], model)
        self.assertEqual(arbiter.call_args.kwargs["primary_name"], "TF-IDF + Logistic Regression")


if __name__ == "__main__":
    unittest.main()
