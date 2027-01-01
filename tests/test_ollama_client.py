"""Offline tests for the shared Ollama response validator and retry behavior."""

import json
import unittest
from unittest.mock import Mock, patch

from ollama_client import INTENTS, request_json


class OllamaClientTests(unittest.TestCase):
    def response(self, data):
        result = Mock()
        result.raise_for_status.return_value = None
        result.json.return_value = {"message": {"content": json.dumps(data)}}
        return result

    def validator(self, data):
        if data.get("intent") not in INTENTS:
            raise ValueError("unsupported label")

    @patch("ollama_client.requests.post")
    def test_returns_valid_structured_response(self, post):
        post.return_value = self.response({"intent": INTENTS[0]})
        result = request_json([], {"type": "object"}, self.validator)
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.data["intent"], INTENTS[0])
        self.assertEqual(post.call_args.kwargs["json"]["think"], False)
        self.assertFalse(post.call_args.kwargs["json"]["stream"])

    @patch("ollama_client.requests.post")
    def test_retries_invalid_response_then_succeeds(self, post):
        post.side_effect = [
            self.response({"intent": "made_up_label"}),
            self.response({"intent": INTENTS[1]}),
        ]
        result = request_json([], {"type": "object"}, self.validator)
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.attempts, 2)
        self.assertEqual(post.call_count, 2)

    @patch("ollama_client.requests.post")
    def test_returns_invalid_after_two_retries(self, post):
        post.return_value = self.response({"intent": "made_up_label"})
        result = request_json([], {"type": "object"}, self.validator)
        self.assertEqual(result.status, "invalid")
        self.assertEqual(result.attempts, 3)
        self.assertEqual(post.call_count, 3)


if __name__ == "__main__":
    unittest.main()
