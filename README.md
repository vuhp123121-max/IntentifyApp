# Intentify — Nhận diện intent du lịch bằng PyTorch

**Intentify** là ứng dụng web chạy trên máy cục bộ, phân loại yêu cầu du lịch thành 12 intent:

- `book_flight`, `book_hotel`, `cancel_order`, `check_weather`
- `get_directions`, `rent_car`, `travel_alert`
- `check_visa`, `plan_trip`, `check_baggage`, `modify_booking`, `out_of_scope`

Dự án dùng **Python, Flask, Ollama, PyTorch và RapidOCR**. UI chạy tại `http://127.0.0.1:5000`; pipeline PyTorch được dùng riêng để huấn luyện và đánh giá.

---

## 1. Cấu trúc dự án

```
Intentify/
├── model.py              # Mô hình IntentClassifier (PyTorch)
├── train.py              # Huấn luyện, đánh giá, lưu mô hình
├── test.py               # Đánh giá mô hình đã lưu
├── ui.py                 # Web server Flask chạy trên localhost
├── templates/index.html  # Giao diện web
├── llm_client.py         # Ollama client dùng bởi UI
├── data/
│   └── dataset/
|   |-- intents_8intent.csv # Dataset chuẩn: 29.962 câu, 12 intent
│       ├── intents.csv         # Dataset gốc nhỏ: 39 câu, 3 intent
│       ├── intents_enhanced.csv # Nguồn dữ liệu trung gian
│       └── intents_addition.csv # Nguồn bổ sung 4 intent du lịch
├── model/
│   ├── intent_classifier.pth  # Trọng số mô hình đã huấn luyện
│   └── vocab.json         # Từ điển: từ → id (đã được huấn luyện)
├── .venv311/             # Môi trường ảo Python 3.11 (có PyTorch)
└── requirements.txt      # Danh sách thư viện
```

---

## 2. Tính năng

- **Intent classification**: Analyze and Batch use a local Ollama model for every input, including long passages.
- **Giao diện web localhost**: Analyze, Image OCR, Batch, History và Help.
- **OCR ảnh**: Chọn ảnh, trích xuất chữ cục bộ bằng RapidOCR, sửa lại văn bản rồi phân loại.
- **Text encoding**: The UI sends the complete text to the API; local PyTorch scripts remain available for training and evaluation.
- **Evaluation**: `test.py --expanded --expanded-split test` evaluates the 2,500 held-out examples for the five new intents.
- **Ollama**: UI classification uses a downloaded local model; no API key is required.
- **Batch check**: Xử lý nhiều câu cùng lúc, xuất kết quả dưới dạng bảng.

---

## 3. Yêu cầu phần cứng & phần mềm

- **Python**: 3.11 (khuyên dùng môi trường ảo `.venv311`)
- **PyTorch**: 2.14.1+cpu (hoặc bản mới hơn)
- **Thư viện phụ**: `Flask`, `torch`, `torchvision`, `Pillow`, `rapidocr`, `onnxruntime`
- **Ollama**: Cần chạy Ollama cục bộ và tải model cấu hình trong `.env` (mặc định `qwen3:8b`).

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

### 4.3 Chạy lại toàn bộ hệ thống

Mở PowerShell tại thư mục gốc dự án. Lệnh này huấn luyện mô hình, đánh giá test split rồi khởi động web server:

```powershell
.\.venv311\Scripts\python.exe -X utf8 train_all.py
```

Sau khi server khởi động, mở `http://127.0.0.1:5000` trong trình duyệt. Nhấn `Ctrl+C` trong PowerShell để dừng server.

Để chỉ khởi động giao diện web bằng checkpoint đã có, không huấn luyện lại:

```powershell
.\.venv311\Scripts\python.exe -X utf8 ui.py
```

Để chỉ đánh giá checkpoint hiện tại:

```powershell
.\.venv311\Scripts\python.exe -X utf8 test.py
```

Tệp tải lên giới hạn 10 MB. Ở lần OCR đầu tiên, RapidOCR có thể cần tải các model nhận dạng chữ.

## 5. Cấu trúc dữ liệu

Các file nguồn bên dưới được giữ để tra cứu và tái tạo dữ liệu; pipeline hiện tại chỉ đọc `intents_8intent.csv`.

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
The consolidated dataset currently contains 4,962 sentences across the 7 supported intents after cleanup and expansion.

### 5.5 Dataset augmentation (tùy chọn)

`generate_augmented_data.py` có thể tạo `data/dataset/intents_augmented.csv` khi cần thử nghiệm augmentation. File kết quả không được lưu trong dataset hiện tại và không được dùng bởi pipeline train/test đang hoạt động.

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

The PyTorch training scripts remain available. To train the UI's TF-IDF + Logistic Regression classifier, run `python train_tfidf.py`; the checkpoint is saved to `model/intent_tfidf.joblib`.

For Ollama-assisted labeling, provide `unlabeled_sentences.csv` with a `sentence` column and run `python label_with_ollama.py`. Review `data/annotations/intents_ollama_labeled.csv` and mark accepted rows `reviewed=true`. `train_tfidf.py` adds only reviewed labels to the training split and leaves the canonical validation rows out of training.

```bash
.venv311\Scripts\python.exe -X utf8 train_enhanced.py
```

### Tham số (có thể chỉnh trong file)

| Thuật toán         | Giá trị mặc định | Ghi chú                            |
| ------------------ | ---------------- | ---------------------------------- |
| `EMBEDDING_DIM`    | 32               | Chiều vector biểu diễn từ          |
| `MAX_LEN`          | 256              | Feature length; supports up to 128 input words |
| `BATCH_SIZE`       | 32               | Số câu mỗi batch                   |
| `EPOCHS`           | 20               | Số vòng huấn luyện                 |
| `LEARNING_RATE`    | 0.0005           | Tốc độ học                         |
| `VALIDATION_SPLIT` | 0.2              | Tỷ lệ tập kiểm thử (20%)           |
| `SEED`             | 42               | Mã random, để kết quả lặp lại được |

### Output sau khi chạy

- `model/intent_classifier.pth` — trọng số mô hình
- `model/vocab.json` — từ điển (vocab) được lưu dưới dạng JSON
- Kết quả console: độ lỗi (loss) và độ chính xác (accuracy) sau mỗi epoch.

---

## 7. Đánh giá mô hình (test.py)

```bash
# Evaluate all 4,962 rows (default)
.venv311/Scripts/python.exe -X utf8 test.py

# Evaluate only the validation split (20%, 993 rows)
.venv311/Scripts/python.exe -X utf8 test.py --validation
```

### Kết quả mẫu (model 7 intents)

```text
Epoch 20/20 - Train Loss: 0.1830 - Val Loss: 0.1943 - Val Accuracy: 97.48%
Validation: 97.48% (968/993)
```

### Full dataset evaluation (`test.py --full`)

Run on the current checkpoint and all 4,962 rows in `intents_8intent.csv`:

```text
Device: CPU
Correct: 4,907 / 4,962
Incorrect: 55 / 4,962
Accuracy: 98.89%
Average loss: 0.1320
Exit code: 0
```

This is a full-dataset evaluation of the local PyTorch checkpoint. Since the evaluated rows may also have been used for training, this score does not measure performance on unseen data. The UI uses Ollama, so this result does not evaluate the UI's Ollama predictions.

> **Lưu ý**: Đây là kết quả trên validation được tách ngẫu nhiên từ dữ liệu tổng hợp; các câu mẫu gần nhau có thể khiến kết quả cao hơn khả năng tổng quát hóa trên câu mới.

---

## 8. Giao diện web (ui.py)

```bash
.venv311\Scripts\python.exe -X utf8 ui.py
```

Giao diện chạy tại `http://127.0.0.1:5000`, gồm Analyze, Image OCR, Batch, History và Help. Kết quả được lưu trong `history.json`; phân loại trong UI đi qua Ollama cục bộ. Checkpoint PyTorch không được UI gọi trực tiếp.

---

### Persistent history

Analyze and Batch results are automatically saved to `history.json` in the project folder and loaded when the app starts. The file is excluded from Git because it contains input text and predictions.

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
        self.classifier = nn.Linear(embedding_dim, num_classes)  # 7 lớp output tương ứng 7 intent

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

        # Trả về logits ra các lớp intent
        return self.classifier(sentence_embeddings)
```

### Quy trình forward (dự đoán)

```
Câu: "Book me a flight..."
  ↓
Mã hóa → list ids (ví dụ: [3, 5, 7, 2, ...])
  ↓
Embedding layer -> (batch, 256, 32)
  ↓
Mask → sóng từ khác <PAD> (0)
  ↓
Mean pooling → (batch, 32)
  ↓
Linear layer → (batch, 7) → logits
  ↓
Softmax → confidence
  ↓
argmax → vị trí intent trong danh sách nhãn đã lưu cùng checkpoint
```

---

## Install Ollama

1. Install Ollama for Windows from https://ollama.com/download.
2. Open PowerShell and download the default model:

```powershell
ollama pull qwen3:8b
```

3. Keep Ollama running and start the app as usual. If the computer has limited memory, download a smaller model and set its name in `.env`, for example `OLLAMA_MODEL=qwen3:4b`. The optional host setting is `OLLAMA_HOST=http://localhost:11434`.

## 10. Ollama local model (`llm_client.py`)

Analyze and Batch use the trained local TF-IDF + Logistic Regression checkpoint when `model/intent_tfidf.joblib` exists. Set `INTENT_BACKEND=ollama` in `.env` to use the configured Ollama model instead. If the TF-IDF checkpoint is missing, the UI falls back to Ollama. No API key is needed for Ollama.

In Analyze, the full `.txt` content is sent as one Ollama request. In Batch, each sentence or paragraph is sent as a separate request to the local Ollama service. The training CSV remains for the PyTorch training and evaluation scripts.

---

## 11. Cách mở & chạy file `.txt` / `.csv`

Analyze sends the full `.txt` content as one request. Batch sends each sentence or paragraph as a separate request to the local Ollama service. The training CSV is used only by the local PyTorch training and evaluation scripts.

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
MAX_LEN = 256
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

- **Ollama settings**: Optional `OLLAMA_HOST` and `OLLAMA_MODEL` values can be set in `.env`; the defaults are `http://localhost:11434` and `qwen3:8b`. No API key is needed.
- **Giữ nguyên cấu trúc `model/`**: Không chỉnh sửa trước khi kiểm tra (có thể gây mất tương thích).
- **Có thể đọc cliff nhật ký**: Không vượt quá phạm vi được cho phép.

---

## 14. Hỗ trợ & Liên hệ

- Yêu cầu: **Python 3.11**
- Pytorch CPU, torchvision, numpy, pandas.
- Mô hình `intent_classifier.pth` + `vocab.json` được huấn luyện đã sẵn sàng để thử.

---

> **Project**: Intentify — English travel-intent recognition using a local web UI, Ollama and PyTorch.
> **Maintained**: 2026-10-24
