"""
test.py - Đánh giá mô hình nhận diện intent.

Quy trình:
  1. Đọc mô hình đã huấn luyện từ model/intent_classifier.pth
  2. Đọc từ điển (vocab) từ model/vocab.json
  3. Đọc dữ liệu từ data/dataset/intents_8intent.csv
  4. Mã hóa các câu thành mã token
  5. Dự đoán intent của mỗi câu
  6. Tính độ chính xác và in ra những câu bị phân loại sai

Cách chạy:
  python test.py                 # Đánh giá tập kiểm thử (khoảng 1,050 câu)
  python test.py --full          # Đánh giá toàn bộ dữ liệu (5,250 câu)
"""

import argparse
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
MODEL_PATH = Path(__file__).parent / "model" / "intent_classifier.pth"
VOCAB_PATH = Path(__file__).parent / "model" / "vocab.json"

EMBEDDING_DIM = 32          # Cần khớp với cấu hình khi train
MAX_LEN = 20                # Cần khớp với cấu hình khi train
BATCH_SIZE = 8
VALIDATION_SPLIT = 0.2      # Phải khớp với khi train
SEED = 42                   # Phải khớp với khi train
# ---------------------------------------------


def set_seed(seed: int) -> None:
    """Đặt mã random để kết quả luôn lặp lại được."""
    random.seed(seed)
    torch.manual_seed(seed)


def load_data(path: Path):
    """Đọc file CSV và trả về danh sách dòng."""
    # utf-8-sig also handles CSV files saved with a UTF-8 byte-order mark.
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    if not rows or "sentence" not in rows[0] or "intent" not in rows[0]:
        raise ValueError("CSV cần phải có 2 cột: sentence, intent")
    return rows


def build_intent_maps(rows):
    """Lấy danh sách intent và ánh xạ sang số nguyên."""
    intents = sorted({row["intent"] for row in rows})
    intent2idx = {intent: i for i, intent in enumerate(intents)}
    return intent2idx, intents


def encode_sentence(sentence: str, vocab: dict, max_len: int):
    """Biến câu thành danh sách mã token."""
    tokens = sentence.lower().replace("\n", "").split()[:max_len]
    ids = []
    for token in tokens:
        ids.append(vocab.get(token, vocab["<UNK>"]))
    while len(ids) < max_len:
        ids.append(0)
    return ids


class IntentDataset(Dataset):
    """Dataset chứa câu đã mã hóa và nhãn."""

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
    """Trộn ngẫu nhiên và tách tập huấn luyện / kiểm thử."""
    indices = list(range(len(rows)))
    random.seed(seed)
    random.shuffle(indices)
    split = int(len(rows) * (1 - validation_split))
    train_indices = indices[:split]
    val_indices = indices[split:]
    return train_indices, val_indices


def evaluate(model, loader, device):
    """Đánh giá mô hình, trả về (avg_loss, accuracy)."""
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0
    criterion = torch.nn.CrossEntropyLoss()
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


def main():
    # 1. Thiết bị
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Sử dụng thiết bị: {device}")

    # 2. Lệnh dòng
    parser = argparse.ArgumentParser(description="Đánh giá mô hình nhận diện intent.")
    parser.add_argument(
        "--full",
        action="store_true",
        help="Đánh giá toàn bộ dữ liệu (5,250 câu) thay vì tập kiểm thử",
    )
    args = parser.parse_args()

    # 3. Tải mô hình
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy mô hình tại: {MODEL_PATH}")
    checkpoint = torch.load(MODEL_PATH, map_location=device, weights_only=True)
    vocab = checkpoint["vocab"]
    intents = checkpoint["intents"]
    intent2idx = checkpoint["intent2idx"]
    print(f"Đã tải mô hình (vocab_size={len(vocab)}, intents={intents})")

    # 4. Xây lại kiến trúc
    model = IntentClassifier(
        vocab_size=len(vocab),
        num_classes=len(intents),
        embedding_dim=EMBEDDING_DIM,
        padding_idx=0,
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device)
    model.eval()

    # 5. Đọc dữ liệu
    rows = load_data(DATA_PATH)
    print(f"Đã đọc {len(rows)} câu từ {DATA_PATH}")

    # 6. Tách tập kiểm thử
    if args.full:
        test_sentences = [row["sentence"] for row in rows]
        test_labels = [intent2idx[row["intent"]] for row in rows]
        test_type = "toàn bộ dữ liệu"
    else:
        _, val_idx = train_validation_split(rows, VALIDATION_SPLIT, SEED)
        test_sentences = [rows[i]["sentence"] for i in val_idx]
        test_labels = [intent2idx[rows[i]["intent"]] for i in val_idx]
        test_type = "tập validation (20%)"

    print(f"Đánh giá trên: {test_type} - {len(test_sentences)} câu")

    # 7. DataLoader
    test_dataset = IntentDataset(test_sentences, test_labels, vocab, MAX_LEN)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

    # 8. Đánh giá
    avg_loss, accuracy = evaluate(model, test_loader, device)
    print(f"\nKẾT QUẢ ĐÁNH GIÁ")
    print(f"  Accuracy: {accuracy * 100:.2f}%")
    print(f"  Loss trung bình: {avg_loss:.4f}")

    # 9. Kết quả chi tiết
    print("\nCHI TIẾT CÁC CÂU")
    correct_count = 0
    wrong_count = 0
    predictions = []
    with torch.no_grad():
        for inputs, labels in test_loader:
            inputs = inputs.to(device)
            labels = labels.to(device)
            outputs = model(inputs)
            preds = outputs.argmax(dim=1)
            for i in range(len(labels)):
                row_index = len(predictions)
                sent = test_sentences[row_index]
                true_label = intents[labels[i].item()]
                predicted_index = preds[i].item()
                pred_label = intents[predicted_index]
                predictions.append(predicted_index)
                if true_label == pred_label:
                    status = "✅"
                    correct_count += 1
                else:
                    status = "❌"
                    wrong_count += 1
                print(
                    f"  [{status}] \"{sent}\"  ->  {true_label} (thực) | {pred_label} (dự đoán)"
                )

    # 10. Tổng hợp
    print(f"\nTÓM TẮT")
    print(f"  ✅ Đúng: {correct_count}/{len(test_sentences)}")
    print(f"  ❌ Sai:  {wrong_count}/{len(test_sentences)}")
    print(f"  Accuracy: {accuracy * 100:.2f}%")

    # 11. Phân tích lỗi (nếu có)
    if wrong_count > 0:
        print("\nPHÂN TÍCH LỖI:")
        for idx in range(len(test_sentences)):
            true_label = intents[test_labels[idx]]
            pred_label = intents[predictions[idx]]
            if true_label != pred_label:
                print(f'  "{test_sentences[idx]}" -> thực: {true_label}, dự đoán: {pred_label}')

    print("\nHoàn thành!")

if __name__ == "__main__":
    main()
