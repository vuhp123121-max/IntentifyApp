import torch
import torch.nn as nn


def sentence_features(sentence):
    """Return word features plus adjacent word pairs for the classifier."""
    words = sentence.lower().replace("\n", "").split()
    bigrams = [f"<BG>{left}|{right}" for left, right in zip(words, words[1:])]
    return words + bigrams


class IntentClassifier(nn.Module):
    def __init__(self, vocab_size, num_classes, embedding_dim=32, padding_idx=0):
        super().__init__()

        self.embedding = nn.Embedding(
            num_embeddings=vocab_size,
            embedding_dim=embedding_dim,
            padding_idx=padding_idx,
        )
        # Keep both the overall meaning and strong token-level signals. The
        # max-pooled vector helps prevent useful words from being diluted in
        # long paragraphs by mean pooling alone.
        self.classifier = nn.Linear(embedding_dim * 2, num_classes)

    def forward(self, token_ids):
        embeddings = self.embedding(token_ids)

        mask = (token_ids != 0).unsqueeze(-1)
        masked_embeddings = embeddings * mask

        summed_embeddings = masked_embeddings.sum(dim=1)
        token_counts = mask.sum(dim=1).clamp(min=1)
        mean_embeddings = summed_embeddings / token_counts

        lowest_value = torch.finfo(embeddings.dtype).min
        max_candidates = embeddings.masked_fill(~mask, lowest_value)
        max_embeddings = max_candidates.max(dim=1).values
        has_tokens = mask.any(dim=1)
        max_embeddings = torch.where(has_tokens, max_embeddings, torch.zeros_like(max_embeddings))

        sentence_features = torch.cat((mean_embeddings, max_embeddings), dim=1)
        return self.classifier(sentence_features)
