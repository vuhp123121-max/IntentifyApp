"""Load and run the existing PyTorch intent checkpoint for one sentence."""

from pathlib import Path

import torch

from model import IntentClassifier, sentence_features


class PyTorchIntentPredictor:
    def __init__(self, checkpoint_path: Path, max_len: int = 256):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        checkpoint = torch.load(checkpoint_path, map_location=self.device, weights_only=True)
        self.vocab = checkpoint["vocab"]
        self.intents = list(checkpoint["intents"])
        self.max_len = max_len
        self.model = IntentClassifier(
            vocab_size=len(self.vocab),
            num_classes=len(self.intents),
            embedding_dim=32,
            padding_idx=0,
        ).to(self.device)
        self.model.load_state_dict(checkpoint["model_state_dict"])
        self.model.eval()

    def predict(self, sentence: str) -> dict:
        tokens = sentence_features(sentence)[: self.max_len]
        token_ids = [self.vocab.get(token, self.vocab["<UNK>"]) for token in tokens]
        token_ids += [0] * (self.max_len - len(token_ids))
        inputs = torch.tensor([token_ids], dtype=torch.long, device=self.device)
        with torch.no_grad():
            probabilities = torch.softmax(self.model(inputs), dim=1)[0]
        index = int(probabilities.argmax().item())
        scores = [
            {"intent": self.intents[i], "score": float(probabilities[i].item())}
            for i in range(len(self.intents))
        ]
        scores.sort(key=lambda row: row["score"], reverse=True)
        return {
            "intent": self.intents[index],
            "confidence": float(probabilities[index].item()),
            "scores": scores,
        }
