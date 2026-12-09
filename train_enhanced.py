"""Train the travel intent model from the consolidated intent dataset."""

import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import torch
from torch.utils.data import DataLoader, Dataset

from model import IntentClassifier, sentence_features

# ----------------- CẤU HÌNH -----------------
DATA_PATH = Path(__file__).parent / "data" / "dataset" / "intents_8intent.csv"
EXPANSION_SPLITS_PATH = Path(__file__).parent / "data" / "dataset" / "intent_expansion_splits.csv"
MODEL_SAVE_PATH = Path(__file__).parent / "model" / "intent_classifier.pth"
VOCAB_SAVE_PATH = Path(__file__).parent / "model" / "vocab.json"
OLLAMA_LABELS_PATH = Path(__file__).parent / "data" / "annotations" / "intents_ollama_labeled.csv"
EPOCHS = 20                   # Tăng số epoch để học tốt hơn
BATCH_SIZE = 32               # Tăng batch size vì có nhiều dữ liệu hơn
LEARNING_RATE = 0.0005        # Giảm learning rate để huấn luyện ổn định
VALIDATION_SPLIT = 0.2        # 20% dữ liệu dành cho kiểm thử
SEED = 42                     # Mã random để kết quả luôn giống nhau
MIN_FREQ = 2                  # Chỉ giữ từ xuất hiện ít nhất 2 lần
MAX_LEN = 256  # Up to 128 words plus adjacent word-pair features
EMBEDDING_DIM = 32            # Chiều của vector biểu diễn mỗi từ
# ---------------------------------------------


def set_seed(seed: int) -> None:
    """Đặt mã random để kết quả huấn luyện luôn lặp lại được."""
    random.seed(seed)
    torch.manual_seed(seed)


def load_data(path: Path):
    """Đọc file CSV và trả về danh sách dòng."""
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows or "sentence" not in rows[0] or "intent" not in rows[0]:
        raise ValueError("CSV cần phải có 2 cột: sentence, intent")
    return rows


def build_vocab(rows, min_freq: int = 1):
    """Xây từ điển từ tất cả các câu."""
    words = Counter()
    for row in rows:
        words.update(sentence_features(row["sentence"]))
    vocab = {"<PAD>": 0, "<UNK>": 1}
    for word, count in words.most_common():
        if count >= min_freq:
            vocab[word] = len(vocab)
    return vocab


def build_intent_maps(rows):
    """Lấy danh sách các intent và ánh xạ sang số nguyên."""
    intents = sorted({row["intent"] for row in rows})
    intent2idx = {intent: i for i, intent in enumerate(intents)}
    return intent2idx, intents


def encode_sentence(sentence: str, vocab: dict, max_len: int):
    """Biến một câu thành danh sách mã token."""
    tokens = sentence_features(sentence)[:max_len]
    ids = [vocab.get(token, vocab.get("<UNK>", 1)) for token in tokens]
    ids += [0] * (max_len - len(ids))
    return ids


class IntentDataset(Dataset):
    """Dataset cho IntentClassification."""

    def __init__(self, rows, vocab, intent2idx, max_len):
        self.texts = []
        self.labels = []
        for row in rows:
            encoded = encode_sentence(row["sentence"], vocab, max_len)
            self.texts.append(torch.tensor(encoded, dtype=torch.long))
            self.labels.append(intent2idx[row["intent"]])

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        return self.texts[idx], torch.tensor(self.labels[idx], dtype=torch.long)


def split_data(rows, val_split=0.2, seed=42):
    """Stratify the original rows so every old intent appears in train and val."""
    rng = random.Random(seed)
    groups = defaultdict(list)
    for row in rows:
        groups[row["intent"]].append(row)
    train_rows, val_rows = [], []
    for group in groups.values():
        rng.shuffle(group)
        split = max(1, int(len(group) * (1 - val_split)))
        train_rows.extend(group[:split])
        val_rows.extend(group[split:])
    rng.shuffle(train_rows)
    rng.shuffle(val_rows)
    return train_rows, val_rows


def prepare_splits(rows):
    """Use the saved 80/10/10 split for new intents; stratify the original rows."""
    with EXPANSION_SPLITS_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        split_rows = list(csv.DictReader(file))
    split_by_sentence = {row["sentence"]: row["split"] for row in split_rows}
    canonical_sentences = {row["sentence"] for row in rows}
    if not split_by_sentence or not set(split_by_sentence).issubset(canonical_sentences):
        raise ValueError("The saved intent expansion split does not match the canonical dataset.")

    added_train, added_val = [], []
    original_rows = []
    for row in rows:
        split = split_by_sentence.get(row["sentence"])
        if split == "train":
            added_train.append(row)
        elif split == "val":
            added_val.append(row)
        elif split == "test":
            continue  # Keep the generated test rows untouched for final evaluation.
        else:
            original_rows.append(row)

    original_train, original_val = split_data(original_rows, VALIDATION_SPLIT, SEED)
    train_rows = original_train + added_train
    val_rows = original_val + added_val
    random.Random(SEED).shuffle(train_rows)
    random.Random(SEED + 1).shuffle(val_rows)
    return train_rows, val_rows


def load_reviewed_ollama_rows(path, allowed_intents, existing_sentences):
    """Load only human-approved Ollama labels, excluding duplicates and invalid results."""
    path = Path(path)
    if not path.exists():
        return []
    seen = {" ".join(text.casefold().split()) for text in existing_sentences}
    accepted = []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            sentence = row.get("sentence", "").strip()
            intent = row.get("intent", "").strip()
            reviewed = row.get("reviewed", "").strip().lower() in {"true", "1", "yes"}
            status = row.get("status", "ok").strip().lower()
            key = " ".join(sentence.casefold().split())
            if not reviewed or status not in {"", "ok"} or not sentence or intent not in allowed_intents:
                continue
            if key in seen:
                continue
            accepted.append({"sentence": sentence, "intent": intent, "source": "ollama_reviewed"})
            seen.add(key)
    return accepted


def train():
    # Đặt random seed
    set_seed(SEED)

    print("Đang đọc dữ liệu...")
    rows = load_data(DATA_PATH)
    print(f"  Tìm thấy {len(rows)} câu")

    # Split before building the vocabulary to avoid seeing held-out text.
    print("Chia train/validation theo intent...")
    train_rows, val_rows = prepare_splits(rows)
    reviewed_rows = load_reviewed_ollama_rows(
        OLLAMA_LABELS_PATH,
        {row["intent"] for row in rows},
        [row["sentence"] for row in rows],
    )
    train_rows.extend(reviewed_rows)
    print(f"  Train: {len(train_rows)}, Validation: {len(val_rows)}")
    print(f"  Added reviewed Ollama rows to train: {len(reviewed_rows)}")

    print("Đang xây dựng từ điển từ phần train...")
    vocab = build_vocab(train_rows, min_freq=MIN_FREQ)
    print(f"  Vocabulary size: {len(vocab)}")
    intent2idx, intents = build_intent_maps(rows)
    print(f"  Intents: {intents}")
    print(f"  Train counts: {dict(Counter(row['intent'] for row in train_rows))}")
    print(f"  Validation counts: {dict(Counter(row['intent'] for row in val_rows))}")

    # Tạo datasets
    train_dataset = IntentDataset(train_rows, vocab, intent2idx, MAX_LEN)
    val_dataset = IntentDataset(val_rows, vocab, intent2idx, MAX_LEN)

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE)

    # Tạo mô hình
    print("Khởi tạo mô hình...")
    model = IntentClassifier(
        vocab_size=len(vocab),
        num_classes=len(intents),
        embedding_dim=EMBEDDING_DIM,
        padding_idx=0,
    )
    model.train()

    # Loss và optimizer
    train_counts = Counter(intent2idx[row["intent"]] for row in train_rows)
    class_weights = torch.tensor(
        [len(train_rows) / (len(intents) * train_counts[index]) for index in range(len(intents))],
        dtype=torch.float32,
    )
    train_criterion = torch.nn.CrossEntropyLoss(weight=class_weights)
    val_criterion = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

    # Training loop
    print(f"\nBắt đầu huấn luyện {EPOCHS} epochs...")
    print(f"{'Epoch':<8} {'Train Loss':<12} {'Val Loss':<12} {'Val Acc':<10} {'Macro Acc':<10} {'Status'}")
    print("-" * 68)

    best_val_acc = 0.0
    best_state = None

    for epoch in range(EPOCHS):
        # Training
        model.train()
        total_train_loss = 0
        for batch_texts, batch_labels in train_loader:
            optimizer.zero_grad()
            outputs = model(batch_texts)
            loss = train_criterion(outputs, batch_labels)
            loss.backward()
            optimizer.step()
            total_train_loss += loss.item()

        avg_train_loss = total_train_loss / len(train_loader)

        # Validation
        model.eval()
        total_val_loss = 0
        correct = 0
        total = 0
        class_correct = Counter()
        class_total = Counter()
        with torch.no_grad():
            for batch_texts, batch_labels in val_loader:
                outputs = model(batch_texts)
                loss = val_criterion(outputs, batch_labels)
                total_val_loss += loss.item()
                preds = outputs.argmax(dim=1)
                correct += (preds == batch_labels).sum().item()
                total += len(batch_labels)
                for target, prediction in zip(batch_labels.tolist(), preds.tolist()):
                    class_total[target] += 1
                    class_correct[target] += int(target == prediction)

        avg_val_loss = total_val_loss / len(val_loader)
        val_acc = correct / total if total > 0 else 0
        macro_val_acc = sum(
            class_correct[index] / class_total[index]
            for index in range(len(intents)) if class_total[index]
        ) / len(class_total)

        # Print progress
        status = ""
        if macro_val_acc > best_val_acc:
            best_val_acc = macro_val_acc
            best_state = {key: value.detach().clone() for key, value in model.state_dict().items()}
            status = "✓"
        else:
            status = ""

        print(f"{epoch+1:<8} {avg_train_loss:<12.4f} {avg_val_loss:<12.4f} {val_acc:<10.2%} {macro_val_acc:<10.2%} {status}")

    if best_state is not None:
        model.load_state_dict(best_state)
    print(f"\nBest macro validation accuracy: {best_val_acc:.2%}")

    # Save model
    model.eval()
    checkpoint = {
        "model_state_dict": model.state_dict(),
        "vocab": vocab,
        "intents": intents,
        "intent2idx": intent2idx,
    }
    torch.save(checkpoint, MODEL_SAVE_PATH)
    with open(VOCAB_SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(vocab, f, ensure_ascii=False, indent=2)
    print(f"Đã lưu mô hình: {MODEL_SAVE_PATH}")
    print(f"Đã lưu vocab: {VOCAB_SAVE_PATH}")

    # Final test on validation set
    model.eval()
    correct = 0
    total = 0
    with torch.no_grad():
        for batch_texts, batch_labels in val_loader:
            outputs = model(batch_texts)
            preds = outputs.argmax(dim=1)
            correct += (preds == batch_labels).sum().item()
            total += len(batch_labels)

    print(f"\n{'='*50}")
    print(f"ĐÁNH GIÁ CUỐI CÙNG:")
    print(f"  Accuracy: {correct}/{total} = {correct/total:.2%}")
    print(f"{'='*50}")


if __name__ == "__main__":
    train()
