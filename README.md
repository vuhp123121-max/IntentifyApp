# Intentify — Nhận diện intent du lịch bằng PyTorch

**Intentify** là ứng dụng Tkinter phân loại câu tiếng Anh vào 7 intent:

- `book_flight`, `book_hotel`, `cancel_order`, `check_weather`
- `get_directions`, `rent_car`, `travel_alert`

Dự án được xây dựng bằng **Python + PyTorch + Tkinter**, với mục đích học sâu hiểu cách xây dựng pipeline hoàn chỉnh: từ dữ liệu gốc → tiền xử lý → xây vocab → huấn luyện mô hình → đánh giá → giao diện người dùng → dự đoán thực thời gian.

---

## 1. Cấu trúc dự án

```
Intentify/
├── model.py              # Mô hình IntentClassifier (PyTorch)
├── train.py              # Huấn luyện, đánh giá, lưu mô hình
├── test.py               # Đánh giá mô hình đã lưu
├── ui.py                 # Giao diện Tkinter (giao diện người dùng)
├── llm_client.py         # Client OpenAI độc lập (chưa nối vào giao diện)
├── data/
│   └── dataset/
│       ├── intents_8intent.csv # Dataset huấn luyện chuẩn: 5.250 câu, 7 intent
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

- **Phân loại intent**: Nhận câu tiếng Anh, trả về một trong 7 intent kèm confidence từ softmax.
- **Giao diện Tkinter**: Giao diện đồ họa thân thiện, có 4 tab (Analyze, Batch, History, Help).
- **Mã hóa câu**: Chuyển câu → list ids bằng từ điển đã lưu, cắt/đệm đến `MAX_LEN = 20`.
- **Evaluation**: Tập validation chiếm 20% (1.050 câu); có thể đánh giá cả 5.250 câu bằng `--full`.
- **OpenAI API**: `llm_client.py` hiện là mô-đun riêng; giao diện chưa gọi mô-đun này.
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
Gộp `intents_enhanced.csv` + `intents_addition.csv` = **5,250 câu**, 7 intents được dùng để train model enhanced.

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

Dataset chuẩn dùng chung là `data/dataset/intents_8intent.csv` (5.250 câu, 7 intent). Cả `train.py` và `train_enhanced.py` đọc file này và ghi chung checkpoint `model/intent_classifier.pth`. Dùng `train_enhanced.py` cho cấu hình 20 epoch; `train.py` là cấu hình cơ bản 5 epoch.

```bash
.venv311\Scripts\python.exe train_enhanced.py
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

- `model/intent_classifier.pth` — trọng số mô hình
- `model/vocab.json` — từ điển (vocab) được lưu dưới dạng JSON
- Kết quả console: độ lỗi (loss) và độ chính xác (accuracy) sau mỗi epoch.

---

## 7. Đánh giá mô hình (test.py)

```bash
# Kiểm tra trên tập validation (20%, khoảng 1.050 câu)
.venv311/Scripts/python.exe test.py

# Hoặc kiểm tra trên toàn bộ 5.250 câu
.venv311/Scripts/python.exe test.py --full
```

### Kết quả mẫu (model 7 intents)

```text
Epoch 20/20 — Train Loss: 0.0738 — Val Loss: 0.0805 — Val Accuracy: 99.24%
Validation: 99.24% (1,042/1,050)
```

> **Lưu ý**: Đây là kết quả trên validation được tách ngẫu nhiên từ dữ liệu tổng hợp; các câu mẫu gần nhau có thể khiến kết quả cao hơn khả năng tổng quát hóa trên câu mới.

---

## 8. Giao diện người dùng (ui.py)

```bash
.venv311\Scripts\python.exe ui.py
```

### Cách sử dụng

1. **Analyze** (Thao tác 1 lớp)
   - Nhập câu tiếng Anh vào ô văn bản hoặc tải một file `.txt` / `.csv`.
   - Nhấn `Find the intent` để nhận nhãn intent và confidence từ model cục bộ.

2. **Batch** (Xử lý nhiều câu)
   - Tải file `.txt` / `.csv`, hoặc dán danh sách câu một lần.
   - Nhấn `Find the intents` để nhận kết quả nhiều dòng dưới dạng bảng.

3. **History** / **Help** — Lịch sử chỉ được giữ trong phiên hiện tại; Help mô tả các intent và cách dùng.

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
Embedding layer → (batch, 20, 32)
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

## 10. OpenAI API (`llm_client.py`)

`llm_client.py` là client riêng, dùng OpenAI SDK và phản hồi theo schema `intent`, `confidence`, `reasoning`. Hiện `ui.py` chưa gọi client này; giao diện đang dùng model PyTorch cục bộ. Vì vậy, OpenAI API không nằm trong luồng chạy mặc định.

API key được đọc từ `.env` qua `python-dotenv`. Không ghi key vào mã nguồn hoặc chia sẻ key trong ảnh chụp màn hình.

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
