"""
train.py - Huấn luyện mô hình nhận diện intent.

Quy trình:
  1. Đọc dữ liệu chuẩn từ data/dataset/intents_8intent.csv
  2. Xây từ điển (vocab) và ánh xạ mỗi intent -> số nguyên
  3. Chia dữ liệu thành tập huấn luyện và tập kiểm tra
  4. Tạo mô hình IntentClassifier, loss và optimizer
  5. Lặp lại: forward -> loss -> backward -> update trọng số
  6. Đánh giá trên tập kiểm tra sau mỗi epoch
  7. Lưu mô hình và từ điển để dùng cho test.py, ui.py

Cách chạy:  python train.py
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
MODEL_SAVE_PATH = Path(__file__).parent / "model" / "intent_classifier.pth"
VOCAB_SAVE_PATH = Path(__file__).parent / "model" / "vocab.json"

EMBEDDING_DIM = 32          # Chiều của vector biểu diễn mỗi từ
MAX_LEN = 20                # Độ dài tối đa của một câu (cắt/đệm đến 20 tokens)
BATCH_SIZE = 8              # Có bao nhiêu câu mỗi lần cập nhật
EPOCHS = 5                  # Số vòng lặp toàn bộ dữ liệu
LEARNING_RATE = 0.001       # Tốc độ học
VALIDATION_SPLIT = 0.2      # 20% dữ liệu dành cho kiểm thử
SEED = 42                   # Mã random để kết quả luôn giống nhau
# ---------------------------------------------


def set_seed(seed: int) -> None:
    """Đặt mã random để kết quả huấn luyện luôn lặp lại được."""
    random.seed(seed)
    torch.manual_seed(seed)


def load_data(path: Path):
    """
    Đọc file CSV và trả về danh sách dòng.
    Mỗi dòng là một dictionary với 2 cột: sentence, intent.
    Lỗi rõ ràng nếu định dạng không đúng.
    """
    with path.open("r", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    if not rows or "sentence" not in rows[0] or "intent" not in rows[0]:
        raise ValueError("CSV cần phải có 2 cột: sentence, intent")
    return rows


def build_vocab(rows, min_freq: int = 1):
    """
    Xây từ điển từ tất cả các câu.
    0 = <PAD> (đệm), 1 = <UNK> (từ không có trong từ điển)
    Các từ khác được đánh số theo tần suất giảm dần.
    Trả về: vocab (dict từ -> id)
    """
    words = Counter()
    for row in rows:
        # bỏ ký tự xuống dòng, chia thành từ, chuyển chữ thường
        words.update(row["sentence"].lower().replace("\n", "").split())

    vocab = {"<PAD>": 0, "<UNK>": 1}
    for word, _ in words.most_common():
        if words[word] >= min_freq:
            vocab[word] = len(vocab)
    return vocab


def build_intent_maps(rows):
    """
    Lấy danh sách các intent và ánh xạ nó sang số nguyên.
    Sắp xếp tên intent cho đồng bộ (reproducible).
    Trả về: intent2idx (dict), idx2intent (list)
    """
    intents = sorted({row["intent"] for row in rows})
    intent2idx = {intent: i for i, intent in enumerate(intents)}
    return intent2idx, intents


def encode_sentence(sentence: str, vocab: dict, max_len: int):
    """
    Biến một câu thành danh sách mã token:
      - chữ thường, tách từ
      - cắt bớt nếu dài hơn max_len
      - đệm số 0 (<PAD>) cho đủ max_len
      - từ không có trong vocab -> mã <UNK> (1)
    """
    tokens = sentence.lower().replace("\n", "").split()[:max_len]
    ids = []
    for token in tokens:
        ids.append(vocab.get(token, vocab["<UNK>"]))
    # đệm số 0 cho đủ độ dài
    while len(ids) < max_len:
        ids.append(0)
    return ids


class IntentDataset(Dataset):
    """Dataset chứa các câu đã mã hóa và nhãn của chúng."""

    def __init__(self, sentences, labels, vocab, max_len):
        self.sentences = sentences
        self.labels = labels
        self.vocab = vocab
        self.max_len = max_len

    def __len__(self):
        return len(self.sentences)

    def __getitem__(self, idx):
        token_ids = encode_sentence(self.sentences[idx], self.vocab, self.max_len)
        label = self.labels[idx]
        return torch.tensor(token_ids, dtype=torch.long), torch.tensor(label, dtype=torch.long)


def train_validation_split(rows, validation_split: float, seed: int):
    """Trộn ngẫu nhiên và tách ra tập huấn luyện / kiểm thử."""
    indices = list(range(len(rows)))
    random.seed(seed)
    random.shuffle(indices)
    split = int(len(rows) * (1 - validation_split))
    train_indices = indices[:split]
    val_indices = indices[split:]
    return train_indices, val_indices


def make_loaders(rows, vocab, intent2idx, max_len, batch_size, validation_split, seed):
    """Tạo DataLoader cho tập huấn luyện và tập kiểm thử."""
    train_idx, val_idx = train_validation_split(rows, validation_split, seed)

    train_sentences = [rows[i]["sentence"] for i in train_idx]
    train_labels = [intent2idx[rows[i]["intent"]] for i in train_idx]
    val_sentences = [rows[i]["sentence"] for i in val_idx]
    val_labels = [intent2idx[rows[i]["intent"]] for i in val_idx]

    train_dataset = IntentDataset(train_sentences, train_labels, vocab, max_len)
    val_dataset = IntentDataset(val_sentences, val_labels, vocab, max_len)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    return train_loader, val_loader


def train_one_epoch(model, loader, optimizer, criterion, device):
    """Huấn luyện 1 epoch: tính loss, backward, cập nhật trọng số."""
    model.train()
    total_loss = 0.0
    for inputs, labels in loader:
        inputs = inputs.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()          # xóa gradient cũ
        outputs = model(inputs)        # dự đoán
        loss = criterion(outputs, labels)  # tính loss
        loss.backward()                # lan truyền ngược
        optimizer.step()               # cập nhật trọng số
        total_loss += loss.item() * labels.size(0)
    return total_loss / len(loader.dataset)


def evaluate(model, loader, criterion, device):
    """Đánh giá: trung bình loss và độ chính xác trên tập kiểm thử."""
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0
    with torch.no_grad():
        for inputs, labels in loader:
            inputs = inputs.to(device)
            labels = labels.to(device)

            outputs = model(inputs)
            loss = criterion(outputs, labels)

            total_loss += loss.item() * labels.size(0)
            preds = outputs.argmax(dim=1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)
    return total_loss / total, correct / total


def save_model(model, vocab, intents, intent2idx, model_path, vocab_path):
    """Lưu trọng số mô hình, từ điển và ánh xạ intent."""
    model_path.parent.mkdir(parents=True, exist_ok=True)

    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "vocab": vocab,
            "intents": intents,
            "intent2idx": intent2idx,
        },
        model_path,
    )

    with vocab_path.open("w", encoding="utf-8") as f:
        json.dump(vocab, f, ensure_ascii=False, indent=2)


def load_model(model_path, device):
    """Tải trọng số mô hình vào một mô hình mới, sẵn sàng dự đoán."""
    checkpoint = torch.load(model_path, map_location=device, weights_only=True)
    return checkpoint


def main():
    set_seed(SEED)

    # 1. Thiết bị (nếu có GPU sẽ dùng, ngược lại dùng CPU)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Sử dụng thiết bị: {device}")

    # 2. Đọc dữ liệu
    rows = load_data(DATA_PATH)
    print(f"Đã đọc {len(rows)} câu từ {DATA_PATH}")

    # 3. Xây từ điển và ánh xạ intent
    vocab = build_vocab(rows)
    intent2idx, intents = build_intent_maps(rows)
    print(f"vocab_size = {len(vocab)} (bao gồm <PAD>, <UNK>)")
    print(f"Số intent = {len(intents)}: {intents}")

    # 4. Tạo tập huấn luyện / kiểm thử
    train_loader, val_loader = make_loaders(
        rows,
        vocab,
        intent2idx,
        MAX_LEN,
        BATCH_SIZE,
        VALIDATION_SPLIT,
        SEED,
    )

    # 5. Tạo mô hình
    model = IntentClassifier(
        vocab_size=len(vocab),
        num_classes=len(intents),
        embedding_dim=EMBEDDING_DIM,
        padding_idx=0,
    ).to(device)

    # 6. Loss và Optimizer
    criterion = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

    # 7. Vòng lặp huấn luyện
    print("\nBẮT ĐẦU HUẤN LUYỆN\n" + "=" * 40)
    for epoch in range(EPOCHS):
        train_loss = train_one_epoch(model, train_loader, optimizer, criterion, device)
        val_loss, val_acc = evaluate(model, val_loader, criterion, device)
        print(
            f"Epoch [{epoch + 1}/{EPOCHS}]  "
            f"Train loss: {train_loss:.4f}  |  "
            f"Val loss: {val_loss:.4f}  |  "
            f"Val accuracy: {val_acc * 100:.2f}%"
        )

    # 8. Lưu mô hình
    save_model(model, vocab, intents, intent2idx, MODEL_SAVE_PATH, VOCAB_SAVE_PATH)
    print(f"\nĐã lưu mô hình tại: {MODEL_SAVE_PATH}")
    print(f"Đã lưu từ điển tại: {VOCAB_SAVE_PATH}")

    # 9. Hiển thị tóm tắt
    print("\nTHỐNG KÊ CUỐI CÙNG")
    print(f"Tổng số câu: {len(rows)}")
    print(f"Tập huấn luyện: {len(train_loader.dataset)} câu")
    print(f"Tập kiểm thử: {len(val_loader.dataset)} câu")
    print(f"Độ chính xác trên tập kiểm thử: {val_acc * 100:.2f}%")


if __name__ == "__main__":
    main()
