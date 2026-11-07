"""
train_enhanced.py - Huấn luyện mô hình với dataset được mở rộng (1000+ câu mỗi intent)
Sử dụng file data/dataset/intents_enhanced.csv thay vì intents.csv
"""

import csv
import json
import random
from collections import Counter
from pathlib import Path

import torch
from torch.utils.data import DataLoader, Dataset

from model import IntentClassifier

# ----------------- CẤU HÌNH -----------------
DATA_PATH = Path(__file__).parent / "data" / "dataset" / "intents_8intent.csv"
MODEL_SAVE_PATH = Path(__file__).parent / "model" / "intent_classifier_travel_enhanced.pth"
VOCAB_SAVE_PATH = Path(__file__).parent / "model" / "vocab_travel_enhanced.json"
EPOCHS = 20                   # Tăng số epoch để học tốt hơn
BATCH_SIZE = 32               # Tăng batch size vì có nhiều dữ liệu hơn
LEARNING_RATE = 0.0005        # Giảm learning rate để huấn luyện ổn định
VALIDATION_SPLIT = 0.2        # 20% dữ liệu dành cho kiểm thử
SEED = 42                     # Mã random để kết quả luôn giống nhau
MIN_FREQ = 2                  # Chỉ giữ từ xuất hiện ít nhất 2 lần
MAX_LEN = 20                  # Độ dài tối đa của một câu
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
        words.update(row["sentence"].lower().replace("\n", "").split())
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
    tokens = sentence.lower().replace("\n", "").split()[:max_len]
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
    """Chia dữ liệu thành train/val."""
    random.seed(seed)
    random.shuffle(rows)
    split = int(len(rows) * (1 - val_split))
    return rows[:split], rows[split:]


def train():
    # Đặt random seed
    set_seed(SEED)

    print("Đang đọc dữ liệu...")
    rows = load_data(DATA_PATH)
    print(f"  Tìm thấy {len(rows)} câu")

    # Xây vocab và maps
    print("Đang xây dựng từ điển...")
    vocab = build_vocab(rows, min_freq=MIN_FREQ)
    print(f"  Vocabulary size: {len(vocab)}")
    intent2idx, intents = build_intent_maps(rows)
    print(f"  Intents: {intents}")

    # Chia train/val
    print("Chia train/val...")
    train_rows, val_rows = split_data(rows, VALIDATION_SPLIT, SEED)
    print(f"  Train: {len(train_rows)}, Validation: {len(val_rows)}")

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
    criterion = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

    # Training loop
    print(f"\nBắt đầu huấn luyện {EPOCHS} epochs...")
    print(f"{'Epoch':<8} {'Train Loss':<12} {'Val Loss':<12} {'Val Acc':<10} {'Status'}")
    print("-" * 55)

    best_val_acc = 0.0

    for epoch in range(EPOCHS):
        # Training
        model.train()
        total_train_loss = 0
        for batch_texts, batch_labels in train_loader:
            optimizer.zero_grad()
            outputs = model(batch_texts)
            loss = criterion(outputs, batch_labels)
            loss.backward()
            optimizer.step()
            total_train_loss += loss.item()

        avg_train_loss = total_train_loss / len(train_loader)

        # Validation
        model.eval()
        total_val_loss = 0
        correct = 0
        total = 0
        with torch.no_grad():
            for batch_texts, batch_labels in val_loader:
                outputs = model(batch_texts)
                loss = criterion(outputs, batch_labels)
                total_val_loss += loss.item()
                preds = outputs.argmax(dim=1)
                correct += (preds == batch_labels).sum().item()
                total += len(batch_labels)

        avg_val_loss = total_val_loss / len(val_loader)
        val_acc = correct / total if total > 0 else 0

        # Print progress
        status = ""
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            status = "✓"
        else:
            status = ""

        print(f"{epoch+1:<8} {avg_train_loss:<12.4f} {avg_val_loss:<12.4f} {val_acc:<10.2%} {status}")

    print(f"\nBest validation accuracy: {best_val_acc:.2%}")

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
