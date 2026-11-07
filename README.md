# Intentify — Mô hình nhận diện ý định (Intent) bằng tiếng Anh

**Intentify** là ứng dụng GUI (Tkinter) giúp phân loại câu tiếng Anh vào 3 nhóm intent điểnRepresentative:

- `book_flight` (đặt phòng bay)
- `cancel_order` (hủy đơn hàng)
- `check_weather` (xem thời tiết)

Dự án được xây dựng bằng **Python + PyTorch + Tkinter**, với mục đích học sâu hiểu cách xây dựng pipeline hoàn chỉnh: từ dữ liệu gốc → tiền xử lý → xây vocab → huấn luyện mô hình → đánh giá → giao diện người dùng → dự đoán thực thời gian.

---

## 1. Cấu trúc dự án

```
Intentify/
├── model.py              # Mô hình IntentClassifier (PyTorch)
├── train.py              # Huấn luyện, đánh giá, lưu mô hình
├── test.py               # Đánh giá mô hình đã lưu
├── ui.py                 # Giao diện Tkinter (giao diện người dùng)
├── llm_client.py         # Gọi API OpenAI (fallback cho dự đoán không chắc chắn)
├── data/
│   └── dataset/
│       ├── intents.csv     # Dữ liệu huấn luyện / test (cột: sentence, intent)
│       └── example.csv     # Ví dụ định dạng CSV
├── model/
│   ├── intent_classifier.pth  # Trọng số mô hình đã huấn luyện
│   └── vocab.json         # Từ điển: từ → id (đã được huấn luyện)
├── .venv311/             # Môi trường ảo Python 3.11 (có PyTorch)
└── requirements.txt      # Danh sách thư viện
```

---

## 2. Tính năng

- **Phân loại intent**: Nhận câu tiếng Anh, trả về intent (book_flight / cancel_order / check_weather) kèm độ tin cậy (confidence).
- **Giao diện Tkinter**: Giao diện đồ họa thân thiện, có 4 tab (Analyze, Batch, History, Help).
- **Mã hóa câu**: Chuyển câu → list ids bằng từ điển đã lưu, cắt/đệm đến `MAX_LEN = 20`.
- **Evaluation**: Có thể test trên tập test (8 câu) hoặc toàn bộ dataset (39 câu).
- **Fallback LLM**: Khi độ tin cậy thấp (< 70%) có thể gợi ý dùng `llm_client.py` (OpenAI) để làm rõ.
- **Batch check**: Xử lý nhiều câu cùng lúc, xuất kết quả dưới dạng bảng.

---

## 3. Yêu cầu phần cứng & phần mềm

- **Python**: 3.11 (khuyên dùng môi trường ảo `.venv311`)
- **PyTorch**: 2.14.1+cpu (hoặc bản mới hơn)
- **Thư viện phụ**: `torch`, `torchvision`, `numpy`, `pandas`, `tkinter`
- **Hệ điều hành**: Windows (do dùng `tkinter` GUI)
- **Thư viện `tkinter`**: Cần cài `python3-tk` trên Linux, trên Windows đã có sẵn.

> Lưu ý: Thư viện `torch` chỉ cần bản CPU (không cần GPU) vì mô hình đã được huấn luyện và dự đoán trên CPU.

---

## 4. Cài đặt

### 4.1 Tạo môi trường ảo Python 3.11

```bash
# Sử dụng .venv311 (đã có sẵn) hoặc tạo mới:
python -m venv .venv311
.venv311\Scripts\activate
```

### 4.2 Cài các thư viện cần thiết

```bash
pip install -r requirements.txt
```

Kiểm tra các gói chính:

```bash
python -c "import torch; print(torch.__version__)  # 2.14.1+cpu
python -c "import pandas; print(pandas.__version__  # 2.x
```

> Nếu `torch` chưa cài, chạy:
>
> ```bash
> pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
> ```

---

## 5. Cấu trúc dữ liệu

### 5.1 `data/dataset/intents.csv` (gốc)
File CSV gốc (39 câu, 3 intents ban đầu):
| Intent | Mô tả |
|--------|--------|
| book_flight | Đặt vé máy bay |
| cancel_order | Hủy đơn hàng |
| check_weather | Xem thời tiết |

**Định dạng yêu cầu:**
- File phải có 2 cột chính: `sentence`, `intent`
- Không có dòng header trống (header là cái đầu tiên)
- Dùng `utf-8` encode

### 5.2 `data/dataset/intents_enhanced.csv` (cộng dồn)
Dữ liệu tăng cường hơn bằng template (câu mẫu + biến thể), tổng **3,383 câu** (3 intents: book_flight 1,184, cancel_order 1,078, check_weather 1,121).

### 5.3 `data/dataset/intents_addition.csv` (cộng thêm)
Dữ liệu bổ sung cho 4 intents du lịch, tổng **1,867 câu**:
- book_hotel: 483 câu
- get_directions: 434 câu
- rent_car: 483 câu
- travel_alert: 467 câu

### 5.4 `data/dataset/intents_8intent.csv` (gộp)
Gộp `intents_enhanced.csv` + `intents_addition.csv` = **5,250 câu**, 7 intents được dùng để train model enhanced.

### 5.5 `data/dataset/intents_augmented.csv`

**Dataset sau data augmentation (nlpaug)** - tạo từ `intents_enhanced.csv` bằng thư viện `nlpaug`:
- Số câu: **10,149** (tăng 3x so với gốc 3,383)
- Cách làm: dùng `RandomWordAug` (xóa/hoán vị từ) + `SynonymAug` (WordNet)
- Mỗi câu gốc tạo thêm 2 biến thể (xóa, hoán vị)
- File: `data/dataset/intents_augmented.csv`

**Thống kê intent sau augmentation:**
| Intent | Số câu | % |
|--------|--------|---|
| book_flight | 4,736 | 46.7% |
| cancel_order | 4,306 | 42.4% |
| check_weather | 1,107 | 10.9% |
| **Tổng** | **10,149** | 100% |

📖 **Cách làm** (Xem chi tiết trong `generate_augmented_data.py`):
```python
# Cài thư viện
pip install nlpaug nltk

# Chạy script
.venv311/Scripts/python.exe generate_augmented_data.py
```

> **Lưu ý**: Kết quả augmentation đôi khi không chính xác (vì WordNet không hiểu ngữ cảnh). Đọc text sau augmentation để kiểm tra chất lượng và chỉ giữ những câu hợp lý.

---

```bash
# Cài thư viện
pip install nlpaug nltk

# Chạy script
.venv311/Scripts/python.exe generate_augmented_data.py
```

### Tham số chạy script

```python
INPUT_FILE = "data/dataset/intents_enhanced.csv"  # Dataset gốc 3,383 câu
OUTPUT_FILE = "data/dataset/intents_augmented.csv" # Dataset sau augment 10,149 câu
AUG_RATIO = 2.0  # Tăng 2 lần (1 gốc + 2 augmented = 3 lần)
```

### Công nghệ dùng

| Thư viện | Công dụng |
|-----------|-----------|
| `nlpaug.augmenter.word.RandomWordAug` | Xóa/hoán vị từ ngẫu nhiên (action='delete', 'swap') |
| `nlpaug.augmenter.word.SynonymAug` | Thay từ đồng nghĩa (WordNet) |
| `nltk` | Cần cho WordNet (wordnet corpus) |

### Hiệu suất augmentation

**Trước augmentation (intents_enhanced.csv):**
- 3,383 câu | 3 intents | 12:3:4 phân phối

**Sau augmentation (intents_augmented.csv):**
- 10,149 câu | 3 intents | 46.7% : 42.4% : 10.9%

**Cách tăng:**
- Mỗi câu gốc → giữ nguyên + 2 biến thể (xóa 1-2 từ, hoán vị 1-2 từ, thay từ đồng nghĩa)
- Tổng cộng: 3,383 × (1 + 2) = 10,149 câu

> **Lưu ý chất lượng**: Kết quả SynonymAug đôi khi không đúng ngữ cảnh (vì WordNet không hiểu ngữ nghĩa câu). Đọc text sau augmentation để kiểm tra và chỉ giữ những câu hợp lý. Trong ví dụ thực tế:
> - "Book me a flight to Tokyo" → "Book a flight to Tokyo" (tốt)
> - "Book me a flight to Tokyo" → "Word of god maine a flight to Tokyo" (xấu, loại bỏ)

---

---

**Ví dụ:**

```csv
sentence,intent
Book me a flight from Hanoi to Tokyo,book_flight
Cancel my order, cancel_order
What is weather in Da Nang,check_weather
```

---

## 6. Huấn luyện mô hình (train.py)

```bash
.venv311\Scripts\python.exe train.py
```

### Tham số (có thể chỉnh trong file)

| Thuật toán         | Giá trị mặc định | Ghi chú                            |
| ------------------ | ---------------- | ---------------------------------- |
| `EMBEDDING_DIM`    | 32               | Chiều vector biểu diễn từ          |
| `MAX_LEN`          | 20               | Độ dài tối đa câu (cắt/đệm)        |
| `BATCH_SIZE`       | 8                | Số câu mỗi lần update              |
| `EPOCHS`           | 5                | Số vòng round                      |
| `LEARNING_RATE`    | 0.001            | Tốc độ học                         |
| `VALIDATION_SPLIT` | 0.2              | Tỷ lệ tập kiểm thử (20%)           |
| `SEED`             | 42               | Mã random, để kết quả lặp lại được |

### Output sau khi chạy

- `model/intent_classifier.pth` — trọng số mô hình (kích thước ~18KB)
- `model/vocab.json` — từ điển (vocab) được lưu dưới dạng JSON
- Kết quả console: độ lỗi (loss) và độ chính xác (accuracy) sau mỗi epoch.

```text
Epoch 1/5 — train_loss: 1.1779 — val_accuracy: 37.5%
Epoch 2/5 — train_loss: 1.1476 — val_accuracy: 45.5%
Epoch 3/5 — train_loss: 1.1297 — val_accuracy: 48.5%
Epoch 4/5 — train_loss: 1.1217 — val_accuracy: 50.0%
Epoch 5/5 — train_loss: 1.1180 — val_accuracy: 50.0%
✅ Mô hình đã được lưu tại: model/intent_classifier.pth
```

---

## 7. Đánh giá mô hình (test.py)

```bash
# Kiểm tra trên tập test (mặc định 8 câu)
.venv311/Scripts/python.exe test.py

# Hoặc kiểm tra trên toàn bộ 5,250 câu
.venv311/Scripts/python.exe test.py --full
```

### Kết quả mẫu (model 7 intents)

```text
Accuracy: 100.00% (8/8)  (Upper: 8 câu test)
Validation: 99.24% (1,042/1,050) trên tập trung 8 intents
```

> **Lưu ý**: Accuracy cao vì model được train trên 5,250 câu đa dạng (7 intents thay vì 39 cũ). Cần test kỹ hơn để đánh giá thực tế trên dữ liệu mới được đưa vào.

---

## 8. Giao diện người dùng (ui.py)

```bash
.venv311\Scripts\python.exe ui.py
```

### Cách sử dụng

1. **Analyze** (Thao tác 1 lớp)
   - Nhập câu tiếng Anh vào ô văn bản, hoặc nhấp chọn ví dụ định sẵn.
   - Nhấn `Find the intent` → Mô hình sẽ trả về: tên intent, độ tin cậy (%, thanh tiến độ), và thông tin chi tiết (từ → To → Date / Time) dựa trên từ khóa.

2. **Batch** (Xử lý nhiều câu)
   - Tải file `.txt` / `.csv`, hoặc dán danh sách câu một lần.
   - Nhấn `Find the intents` để nhận kết quả nhiều dòng dưới dạng bảng.

3. **History** / **Help** — Hiển thị lịch sử / hỗ trợ.

### Cách lưu lại và tải lại mô hình

Trong `ui.py`:

- Model đã được lưu sẵn ở `model/intent_classifier.pth`
- Từ điển (vocab) đã lưu ở `model/vocab.json`
- Khi khởi động app, `IntentifyApp.__init__` tự động gọi `self._load_model()` để load.

---

## 9. Kiến trúc mô hình (model.py)

```python
import torch
import torch.nn as nn

class IntentClassifier(nn.Module):
    def __init__(self, vocab_size, num_classes, embedding_dim=32, padding_idx=0):
        super().__init__()
        self.embedding = nn.Embedding(
            num_embeddings=vocab_size,
            embedding_dim=embedding_dim,
            padding_idx=padding_idx,
        )
        self.classifier = nn.Linear(embedding_dim, num_classes)  # 3 lớp output (book_flight, cancel_order, check_weather)

    def forward(self, token_ids):
        # Lấy vector embedding per token
        embeddings = self.embedding(token_ids)

        # Mask: đi qua các hàng 0 (<PAD>) không tính
        mask = (token_ids != 0).unsqueeze(-1)
        embeddings = embeddings * mask

        # Mean pooling over the actual tokens
        summed_embeddings = embeddings.sum(dim=1)
        token_counts = mask.sum(dim=1).clamp(min=1)
        sentence_embeddings = summed_embeddings / token_counts

        # Trả về logits ra 3 lớp
        return self.classifier(sentence_embeddings)
```

### Quy trình forward (dự đoán)

```
Câu: "Book me a flight..."
  ↓
Mã hóa → list ids (ví dụ: [3, 5, 7, 2, ...])
  ↓
Embedding layer → (batch, 20, 32)
  ↓
Mask → sóng từ khác <PAD> (0)
  ↓
Mean pooling → (batch, 32)
  ↓
Linear layer → (batch, 3) → logits
  ↓
Softmax → confidence
  ↓
argmax → intent (0→book_flight, 1→cancel_order, 2→check_weather)
```

---

## 10. Fallback LLM (llm_client.py)

Khi mô hình không chắc chắn (`confidence < 0.7`), ứng dụng có thể gợi ý gọi `llm_client.py` bằng `OPENAI_API_KEY` trong file `.env`.

```python
# llm_client.py — Ví dụ gọi API OpenAI JSON mode
import os
import json
import requests

API_KEY = os.getenv("OPENAI_API_KEY")  # Đọc từ file .env
API_URL = "https://api.openai.com/v1/chat/completions"

def query_intent_from_llm(sentence: str) -> dict:
    headers = {"Authorization": f"Bearer {API_KEY}"}
    payload = {
        "model": "gpt-4o-mini",
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": "Return JSON: {\"intent\": \"\", \"confidence\": 0.0}"},
            {"role": "user", "content": f"Classify intent: {sentence}"},
        ],
    }
    response = requests.post(API_URL, headers=headers, json=payload)
    data = response.json()
    return json.loads(data["choices"][0]["message"]["content"])
```

> **Lưu ý**: Giữ an toàn, không để lộ `OPENAI_API_KEY` (đã nằm trong `.gitignore`).

---

## 11. Cách mở & chạy file `.txt` / `.csv`

File `.txt` chỉ lưu ý: file CSV (dữ liệu huấn luyện) nên có header, file `.txt` chỉ chứa câu text (mỗi dòng một câu).

```python
# Ví dụ đọc dữ liệu từ file CSV trong train.py
with Path(path).open("r", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
```

---

## 12. Kiểm soát & cấu hình (contribute)

### Tham số kỹ thuật (train.py)

Cập nhật trực tiếp các biến trong `train.py`:

```python
EMBEDDING_DIM = 32
MAX_LEN = 20
BATCH_SIZE = 8
EPOCHS = 5
LEARNING_RATE = 0.001
VALIDATION_SPLIT = 0.2
SEED = 42
```

### Cải thiện mô hình

- **Tăng dữ liệu**: Nhiều hơn 100–500 câu/gm intend.
- **Tăng số class (nếu cần)**.
- **Nâng dimension**: `EMBEDDING_DIM = 64` hoặc `128`.
- **Thử nghiệm tối ưu hóa**: `AdamW`, `ReduceLROnPlateau`, ...
- **Re-splitting**: `VALIDATION_SPLIT = 0.2` (80/20).

---

## 13. Lưu ý bảo mật

- **Không lưu JSON trên môi trường production**: Nếu dùng `llm_client.py` với `OPENAI_API_KEY` thì luôn đặt trong `.env` (đã được `.gitignore` và không được commit).
- **Giữ nguyên cấu trúc `model/`**: Không chỉnh sửa trước khi kiểm tra (có thể gây mất tương thích).
- **Có thể đọc cliff nhật ký**: Không vượt quá phạm vi được cho phép.

---

## 14. Hỗ trợ & Liên hệ

- Yêu cầu: **Python 3.11**
- Pytorch CPU, torchvision, numpy, pandas.
- Mô hình `intent_classifier.pth` + `vocab.json` được huấn luyện đã sẵn sàng để thử.

---

> **Project**: Intentify — English intent recognition using PyTorch + Tkinter UI.
> **Maintained**: 2026-10-24
