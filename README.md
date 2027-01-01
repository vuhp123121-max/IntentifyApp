# Intentify — Nhận diện intent du lịch với TF-IDF, Ollama và PyTorch

**Intentify** là ứng dụng web chạy trên máy cục bộ, phân loại yêu cầu du lịch thành 12 intent:

- `book_flight`, `book_hotel`, `cancel_order`, `check_weather`
- `get_directions`, `rent_car`, `travel_alert`
- `check_visa`, `plan_trip`, `check_baggage`, `modify_booking`, `out_of_scope`

Dự án dùng **Python, Flask, scikit-learn, Ollama, PyTorch và RapidOCR**. Mặc định UI dùng TF-IDF + Logistic Regression; Ollama hỗ trợ các đầu vào cần xem lại. PyTorch được giữ làm lựa chọn mô hình và pipeline huấn luyện riêng.

---

## 1. Cấu trúc dự án

Thư mục gốc giữ các lệnh chạy chính (`ui.py`, `train.py`, `test.py`) và module runtime, nên các lệnh hiện tại vẫn dùng được.

```text
Intentify/
|-- ui.py, train.py, test.py          # Flask UI and PyTorch entry points
|-- train_all.py                      # TF-IDF training, evaluation, and UI pipeline
|-- train_tfidf.py, train_enhanced.py # Model training pipelines
|-- model.py                          # PyTorch architecture
|-- arbiter.py, *_intent.py           # Classifiers and routing
|-- llm_client.py, ollama_client.py   # Ollama prompt and client
|-- data/dataset/                     # Source datasets (unchanged)
|-- model/                            # Trained checkpoints and vectorizer
|-- templates/                        # Flask UI templates
|-- tests/                            # Automated tests
|-- scripts/
|   |-- annotation/                   # Ollama labeling tools
|   |-- data_generation/              # Dataset generation utilities
|   |-- maintenance/                  # Maintenance utilities
|   `-- reports/                      # DOCX report utilities
|-- docs/
|   |-- architecture/                 # Pipeline and technical documentation
|   |-- history/                      # Project history
|   |-- reports/                      # DOCX reports
|   `-- testing/                      # Testing notes
|-- logs/                             # Runtime and routing logs
|-- kaggle_upload/                    # Kaggle release bundle
|-- tools/                            # Other development tools
|-- archive/legacy/                   # Preserved old backup and obsolete helper
|-- AGENTS.md, README.md              # Project instructions and main guide
`-- requirements.txt                  # Python dependencies
```

---

## 2. Tính năng

- **Phân loại có định tuyến**: TF-IDF xử lý trước; Ollama nhận các câu confidence thấp, tiếng Việt hoặc có dấu hiệu nhiều intent.
- **Giao diện web localhost**: Analyze, Image OCR, Batch, History và Help.
- **OCR ảnh**: Chọn ảnh, trích xuất chữ cục bộ bằng RapidOCR, sửa lại văn bản rồi phân loại.
- **Text encoding**: Analyze gửi cả đoạn văn như một yêu cầu; Batch phân loại từng dòng hoặc đoạn riêng.
- **Evaluation**: `test_tfidf.py` evaluates the UI's TF-IDF checkpoint; `test.py` evaluates the PyTorch checkpoint.
- **Ollama**: chạy model tải về trên máy, không cần API key; câu không cần xem lại được phân loại cục bộ bằng TF-IDF.
- **Batch check**: Xử lý nhiều câu cùng lúc, xuất kết quả dưới dạng bảng.

## Pipeline và sơ đồ hệ thống

### Sơ đồ suy luận trong UI

```mermaid
flowchart TD
    U[Người dùng] --> UI[Flask UI: Analyze / OCR / Batch]
    OCR[Ảnh] -->|RapidOCR trích xuất chữ| UI
    UI --> N[Chuẩn hóa câu và ngôn ngữ]
    N --> M{INTENT_BACKEND}
    M -->|tfidf mặc định| TF[TF-IDF + Logistic Regression]
    M -->|pytorch| PT[PyTorch IntentClassifier]
    M -->|ollama| LLM[Ollama trực tiếp]
    TF --> R{Confidence thấp, tiếng Việt\nhoặc dấu hiệu nhiều ý?}
    PT --> R
    R -->|Không| OUT[Trả intent từ model chính]
    R -->|Có| LLM
    LLM --> V[Kiểm tra schema và 12 nhãn\nretry tối đa 2 lần]
    V -->|Hợp lệ| OUT2[Trả intent Ollama]
    V -->|Không hợp lệ / lỗi| FB[Giữ kết quả model chính]
    OUT --> H[Lưu history.json và route log]
    OUT2 --> H
    FB --> H
```

### Luồng huấn luyện

```mermaid
flowchart LR
    CSV[data/dataset/intents_8intent.csv] --> SPLIT[Chia train / validation]
    ANN[Ollama gán nhãn ứng viên] --> REVIEW[Con người duyệt, đánh dấu reviewed=true]
    REVIEW --> FILTER[Bỏ nhãn sai, dòng lỗi và câu trùng]
    FILTER --> TRAIN[train_tfidf.py hoặc train_enhanced.py]
    SPLIT --> TRAIN
    TRAIN --> CKPT[TF-IDF joblib hoặc PyTorch checkpoint]
    CKPT --> UI[UI nạp model khi khởi động]
```

Dataset gốc không bị cập nhật bởi luồng này. Dòng do Ollama tạo chỉ được đưa vào train khi có `reviewed=true`, nhãn thuộc 12 intent và câu chưa xuất hiện trong dataset. `self_reported_confidence` của Ollama chỉ để tham khảo, không dùng làm ngưỡng định tuyến; ngưỡng dùng confidence của model chính.

### Cách hệ thống vận hành

1. Khởi động Ollama cục bộ và bảo đảm model trong `.env` đã được tải (mặc định `qwen3:1.7b`).
2. Flask nạp model chính một lần: TF-IDF theo cấu hình hiện tại `INTENT_BACKEND=tfidf`.
3. Với mỗi câu, UI lấy intent và confidence từ model chính. Mặc định Ollama được gọi khi confidence dưới `OLLAMA_REVIEW_THRESHOLD=0.70`, khi người dùng chọn tiếng Việt, hoặc câu có dấu hiệu nối nhiều ý.
4. Ollama trả JSON theo schema. Client kiểm tra intent, confidence và giải thích; đầu ra lỗi được thử lại tối đa hai lần. Nếu vẫn lỗi, UI dùng kết quả model chính.
5. Kết quả hiển thị trên UI và được lưu trong `history.json`; các lần định tuyến được ghi nối tiếp vào `logs/arbiter.jsonl`.
6. Có thể đổi backend bằng `INTENT_BACKEND=tfidf`, `INTENT_BACKEND=pytorch` hoặc `INTENT_BACKEND=ollama`; cần khởi động lại UI sau khi đổi.

Chạy giao diện trong PowerShell:

```powershell
.\.venv311\Scripts\python.exe -X utf8 ui.py
```

Mở `http://127.0.0.1:5000`. Để huấn luyện lại model mặc định và đánh giá, chạy `train_all.py`; để chỉ train TF-IDF, chạy `train_tfidf.py`.

---

## 3. Yêu cầu phần cứng & phần mềm

- **Python**: 3.11 (khuyên dùng môi trường ảo `.venv311`)
- **PyTorch**: 2.14.1+cpu (hoặc bản mới hơn)
- **Thư viện phụ**: `Flask`, `torch`, `torchvision`, `Pillow`, `rapidocr`, `onnxruntime`
- **Ollama**: Cần chạy Ollama cục bộ và tải model cấu hình trong `.env` (mặc định `qwen3:1.7b`).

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

Các file CSV nguồn được giữ để tra cứu. Hai pipeline train dùng `intents_8intent.csv`; `train_enhanced.py` còn dùng split metadata trong `intent_expansion_splits.csv`, còn cả hai có thể đọc các annotation Ollama đã được duyệt.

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
Dataset chuẩn hiện có khoảng 29.962 câu thuộc 12 intent. Đây là nguồn train/validation cho các script huấn luyện; không chỉnh sửa file này khi duyệt nhãn Ollama.

### 5.5 Dataset augmentation (tùy chọn)

`scripts/data_generation/generate_augmented_data.py` có thể tạo `data/dataset/intents_augmented.csv` khi cần thử nghiệm augmentation. File kết quả không được lưu trong dataset hiện tại và không được dùng bởi pipeline train/test đang hoạt động.

---

```bash
# Cài thư viện
pip install nlpaug nltk

# Chạy script
.venv311/Scripts/python.exe scripts/data_generation/generate_augmented_data.py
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

## 6. Huấn luyện mô hình

Model mặc định của UI là TF-IDF + Logistic Regression. Lệnh dưới đây train từ dataset, đánh giá trên validation và lưu checkpoint cùng metrics:

```powershell
.\.venv311\Scripts\python.exe -X utf8 train_tfidf.py
```

PyTorch là backend tùy chọn, được huấn luyện độc lập:

```powershell
.\.venv311\Scripts\python.exe -X utf8 train_enhanced.py
```

Để xin nhãn Ollama cho câu mới, tạo `unlabeled_sentences.csv` có cột `sentence`, rồi chạy:

```powershell
.\.venv311\Scripts\python.exe -X utf8 scripts\annotation\label_with_ollama.py
```

Kiểm tra và chấp nhận thủ công từng nhãn trong `data/annotations/intents_ollama_labeled.csv` bằng cách đặt `reviewed=true`. Cả hai script train chỉ nhận dòng đã duyệt, nhãn hợp lệ và câu không trùng dữ liệu nguồn; file dataset gốc được giữ nguyên.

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

## 7. Đánh giá mô hình

Đánh giá model TF-IDF của UI trên validation:

```powershell
.\.venv311\Scripts\python.exe -X utf8 test_tfidf.py
```

Đánh giá checkpoint PyTorch:

```powershell
.\.venv311\Scripts\python.exe -X utf8 test.py --validation
```

`test.py --expanded --expanded-split test` chấm split test đã lưu của phần dữ liệu mở rộng. Kết quả đánh giá một split dùng trong train hoặc validation không thể thay thế đánh giá trên câu độc lập; cần giữ split test khỏi dữ liệu train.

---

## 8. Giao diện web (ui.py)

```bash
.venv311\Scripts\python.exe -X utf8 ui.py
```

Giao diện chạy tại `http://127.0.0.1:5000`, gồm Analyze, Image OCR, Batch, History và Help. Mặc định UI tải `model/intent_tfidf.joblib`, dùng TF-IDF phân loại trước và chỉ gọi Ollama khi arbiter định tuyến. `INTENT_BACKEND=pytorch` chọn checkpoint PyTorch; `INTENT_BACKEND=ollama` gọi Ollama cho mọi yêu cầu. Kết quả lưu trong `history.json`, quyết định định tuyến lưu trong `logs/arbiter.jsonl`.

---

### Persistent history

Analyze and Batch results are automatically saved to `history.json` in the project folder and loaded when the app starts. The file is excluded from Git because it contains input text and predictions.

## 9. Các backend phân loại

**TF-IDF + Logistic Regression** là backend mặc định trong UI. `TfidfVectorizer` chuyển văn bản thành đặc trưng unigram và bigram; Logistic Regression trả xác suất trên 12 intent. Checkpoint được lưu ở `model/intent_tfidf.joblib`.

**PyTorch** là backend thay thế. `IntentClassifier` ánh xạ token và bigram sang embedding, kết hợp pooling trung bình và cực đại, rồi trả logits cho 12 intent. Vocab và trọng số nằm trong `model/vocab.json` và `model/intent_classifier.pth`.

Confidence của model chính chỉ dùng làm một tín hiệu định tuyến. Ollama trả nhãn, giải thích ngắn và `self_reported_confidence`; confidence do Ollama tự báo không được xem là xác suất đã hiệu chỉnh. Khi Ollama lỗi hoặc trả JSON/nhãn không hợp lệ sau retry, hệ thống giữ dự đoán của backend chính.

---

## Install Ollama

1. Install Ollama for Windows from https://ollama.com/download.
2. Open PowerShell and download the default model:

```powershell
ollama pull qwen3:1.7b
```

3. Keep Ollama running and start the app as usual. The app defaults to `qwen3:1.7b`; set `OLLAMA_MODEL` in `.env` only if you want another model. The optional host setting is `OLLAMA_HOST=http://localhost:11434`.

## 10. Ollama local model (`ollama_client.py`, `llm_client.py`)

Analyze and Batch use the trained TF-IDF + Logistic Regression checkpoint by default. TF-IDF runs first; the UI routes low-confidence predictions, Vietnamese input, and possible multi-intent requests to Ollama. Set `OLLAMA_REVIEW_THRESHOLD` in `.env` to change the default routing threshold of `0.70`. Set `INTENT_BACKEND=ollama` to use Ollama directly, or `INTENT_BACKEND=pytorch` to select PyTorch with the same Ollama assistance. The current local `.env` selects `INTENT_BACKEND=tfidf`. No API key is needed.

In Analyze, the full `.txt` content is classified as one request; in Batch, each sentence or paragraph is classified separately. Ollama receives only requests selected by the router unless direct mode is enabled. Training CSV files remain unchanged.

Structured Ollama responses are centralized in `ollama_client.py`. Intent labels are validated against the repository's 12 supported labels; invalid JSON or labels are retried up to two times and then returned with `status="invalid"`. Qwen thinking is disabled for these structured requests. The UI defaults to Vietnamese explanations; users can select English in the output-language dropdown. `self_reported_confidence` is the model's own uncalibrated estimate; it is shown for information only and is not used as the primary decision signal. Offline client tests can be run with `python -m unittest tests.test_ollama_client`.

Train the UI's TF-IDF model with `.venv311\Scripts\python.exe -X utf8 train_tfidf.py`. Only rows marked `reviewed=true` in `data/annotations/intents_ollama_labeled.csv` are added to its training split; existing dataset rows are not changed, and duplicate or invalid Ollama results are skipped. The PyTorch model can be trained separately with `train_enhanced.py`. UI routing decisions are appended to `logs/arbiter.jsonl`.

---

## 11. Cách mở & chạy file `.txt` / `.csv`

Analyze sends the full `.txt` content through the selected classifier as one request. Batch sends each sentence or paragraph through the selected classifier separately. Ollama is called only when selected directly or when the router requests help. The training CSV is used by local model training and evaluation scripts.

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

- **Ollama settings**: Optional `OLLAMA_HOST` and `OLLAMA_MODEL` values can be set in `.env`; the defaults are `http://localhost:11434` and `qwen3:1.7b`. No API key is needed.
- **Giữ nguyên cấu trúc `model/`**: Không chỉnh sửa trước khi kiểm tra (có thể gây mất tương thích).
- **Có thể đọc cliff nhật ký**: Không vượt quá phạm vi được cho phép.

---

## 14. Hỗ trợ & Liên hệ

- Yêu cầu: **Python 3.11**
- Pytorch CPU, torchvision, numpy, pandas.
- Mô hình `intent_classifier.pth` + `vocab.json` được huấn luyện đã sẵn sàng để thử.

---

> **Project**: Intentify — travel-intent recognition using a local web UI, TF-IDF, Ollama and PyTorch.
> **Maintained**: 2026-10-24





## Evaluation on the UI's main dataset

When the selected output language is Vietnamese, Qwen's explanation is translated with a second Ollama request. If translation fails, the app uses a short Vietnamese intent explanation. The latency figures below were measured before this translation step and exclude the extra request.

The UI's main training file is `data/dataset/intents_8intent.csv`: 29,962 rows across 12 intents. It has no stored split column. The project's TF-IDF training and evaluation scripts create a stratified 80/20 split with `random_state=42`; the validation partition has 5,993 rows.

| Evaluation | Rows | Accuracy | Macro-F1 | Mean time/request |
| --- | ---: | ---: | ---: | ---: |
| Saved TF-IDF model, full validation partition | 5,993 | 99.87% | 0.9954 | ? |
| TF-IDF only, balanced sample 2 | 240 | 100.00% | 1.0000 | ? |
| Qwen3 1.7B direct, previous prompt, sample 2 | 240 | 82.92% | 0.8159 | 1.41 s |
| Qwen3 1.7B direct, expanded prompt, sample 2 | 240 | 87.50% | 0.8706 | 2.40 s |
| UI pipeline with confidence guard, sample 2 | 240 | 99.58% | 0.9958 | 0.78 s |
| TF-IDF only, fresh balanced sample 3 | 240 | 99.17% | 0.9917 | ? |
| UI pipeline with confidence guard, fresh sample 3 | 240 | 97.50% | 0.9749 | 0.85 s |

Each balanced sample contains 20 rows per intent from the validation partition. Sample 2 was used to inspect errors and tune the prompt and arbiter. Sample 3 is non-overlapping and was evaluated after those changes. On sample 3, the UI routed 118 of 240 requests to Ollama; the confidence guard kept high-confidence TF-IDF predictions when Ollama disagreed. The guard raised the UI pipeline from 92.50% to 99.58% on sample 2, while the fresh sample 3 result was 97.50%.

These are local random-split results, not a separate natural-language gold benchmark. The near-perfect TF-IDF score may partly reflect related generated templates across the random split, even though there are no exact normalized sentence duplicates between train and validation. The expanded prompt improves direct Qwen results on the development sample but increases Qwen latency; the UI continues to use TF-IDF as its primary backend and calls Ollama for routed reviews.
