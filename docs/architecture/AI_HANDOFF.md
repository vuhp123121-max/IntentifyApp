# Intentify — Project Handoff for AI Assistants

Use this file as a compact map of the project before making changes. Treat source code and current files as authoritative; README and this handoff can become stale.

## Project purpose

Local Flask app that classifies travel-related text into 12 intents. The current UI backend is **TF-IDF + Logistic Regression**, with local Ollama (`qwen3:8b`) assisting selected requests. PyTorch remains an alternate backend and has its own training/evaluation pipeline. The app also supports OCR, batch classification, and saved history.

## Non-negotiable project rules

- Python 3.11; use `.venv311\Scripts\python.exe` on Windows.
- Keep changes simple and beginner-friendly.
- Do not modify dataset rows unless the user explicitly asks.
- Do not put validation/test examples into training. Preserve saved split boundaries where the training script supports them.
- Do not expose `.env` contents or secrets in summaries.
- Ollama confidence is named `self_reported_confidence`; it is an uncalibrated model estimate and must not be used as the primary routing signal.
- Before codebase exploration, if `graphify-out/graph.json` exists, run `graphify query` first. After source-code changes, run `graphify update .`.
- Do not assume results in old logs or README are current; inspect the present checkpoint, metrics, and data.

## Current runtime flow

```mermaid
flowchart TD
    A[User text / OCR text / batch item] --> B[Flask route in ui.py]
    B --> C{INTENT_BACKEND}
    C -->|tfidf default| D[TF-IDF + Logistic Regression]
    C -->|pytorch| E[PyTorch IntentClassifier]
    C -->|ollama| G[Ollama directly]
    D --> F{Low confidence, Vietnamese, or possible multi-intent?}
    E --> F
    F -->|No| H[Return primary model prediction]
    F -->|Yes| G
    G --> I[Validate structured JSON and allowed intent]
    I -->|Valid| J[Return Ollama intent]
    I -->|Invalid / request failure| H
    H --> K[history.json + logs/arbiter.jsonl]
    J --> K
```

- Current `.env` selects `INTENT_BACKEND=tfidf`.
- TF-IDF routing threshold: `OLLAMA_REVIEW_THRESHOLD`, default `0.70`.
- PyTorch routing threshold: `PYTORCH_OLLAMA_THRESHOLD`, default `0.70`.
- Router also sends text to Ollama when Vietnamese is selected/detected or simple text cues suggest multiple intents.
- On Ollama failure/invalid response, use the primary model prediction. Ollama retries invalid structured responses twice after the initial request.
- `history.json` stores UI results. `logs/arbiter.jsonl` stores route choices and timing.
- Main Flask endpoints: `GET /`; `POST /api/classify`; `POST /api/batch`; `POST /api/ocr`; `GET /api/history`; `DELETE /api/history`.

## The 12 supported labels

Single source in `ollama_client.py` (`INTENTS`):

`book_flight`, `book_hotel`, `cancel_order`, `check_weather`, `get_directions`, `rent_car`, `travel_alert`, `check_visa`, `plan_trip`, `check_baggage`, `modify_booking`, `out_of_scope`.

## Important files

| File | Role |
|---|---|
| `ui.py` | Flask routes, backend selection, OCR, history, and calls the router |
| `templates/index.html` | Web UI markup, CSS, and browser-side requests |
| `arbiter.py` | Routes primary model predictions to Ollama and writes route logs |
| `ollama_client.py` | Shared local Ollama `/api/chat` request, schema handling, retry, and label source |
| `llm_client.py` | Intent prompt and validation adapter over the shared Ollama client |
| `tfidf_intent.py` | TF-IDF unigram/bigram + Logistic Regression model |
| `train_tfidf.py` | Trains UI-default model; saves `model/intent_tfidf.joblib` and metrics |
| `test_tfidf.py` | Evaluates saved TF-IDF model |
| `model.py` | PyTorch `IntentClassifier` and sentence feature extraction |
| `pytorch_intent.py` | Loads PyTorch checkpoint and provides UI inference adapter |
| `train_enhanced.py` | Trains PyTorch from canonical rows and saved expansion splits |
| `test.py` | Evaluates PyTorch checkpoint; has expanded split options |
| `scripts/annotation/label_with_ollama.py` | Labels supplied sentences into an annotation CSV for human review |
| `train_all.py` | Runs TF-IDF training, TF-IDF evaluation, then the Flask UI |
| `tests/` | Offline tests with a mocked Ollama client |

## Data and training

- Main dataset: `data/dataset/intents_8intent.csv`, schema `sentence,intent`. A recent train run read 29,962 rows; re-count before relying on that number.
- Expansion split metadata: `data/dataset/intent_expansion_splits.csv`, schema includes `sentence,intent,difficulty,split`.
- Annotation path: `data/annotations/intents_ollama_labeled.csv` (may not exist until labeling is run). Only human-reviewed rows should be used for training. The dataset itself is not edited by these workflows.
- TF-IDF model output: `model/intent_tfidf.joblib`; metrics: `model/intent_tfidf_metrics.json`.
- PyTorch model output: `model/intent_classifier.pth`; vocabulary: `model/vocab.json`.
- `train_enhanced.py` uses saved train/val/test split assignments for expansion rows and leaves expansion `test` rows out of train/validation. It can append approved annotations to training after filtering against canonical sentences.
- `train_tfidf.py` creates a stratified 80/20 random split from the canonical CSV and appends approved, non-duplicate annotations only to train. Its random validation is not identical to the fixed expansion test split.
- Avoid describing validation scores as independent test performance unless the evaluated rows were held out from training.

## Run commands (PowerShell)

Start the UI using existing checkpoints:

```powershell
.\.venv311\Scripts\python.exe -X utf8 ui.py
```

Open `http://127.0.0.1:5000`. Ollama must be running locally for routed/direct LLM calls; defaults are host `http://localhost:11434` and model `qwen3:8b`.

Train and evaluate the UI-default TF-IDF backend, then start UI:

```powershell
.\.venv311\Scripts\python.exe -X utf8 train_all.py
```

Individual commands:

```powershell
.\.venv311\Scripts\python.exe -X utf8 train_tfidf.py
.\.venv311\Scripts\python.exe -X utf8 test_tfidf.py
.\.venv311\Scripts\python.exe -X utf8 train_enhanced.py
.\.venv311\Scripts\python.exe -X utf8 test.py --validation
.\.venv311\Scripts\python.exe -m unittest tests.test_ollama_client tests.test_arbiter tests.test_ui_backend
```

## UI capabilities

- Analyze a sentence/paragraph; the full text is one classification request.
- Image OCR via local RapidOCR, then allow the recognized text to be edited/classified.
- Batch mode accepts multiple lines or TXT/CSV; each item is classified separately.
- History displays saved predictions and can be cleared through the UI.
- Current visual direction: warm paper background, Newsreader headings, Courier Prime body, ink-blue text/rules, square controls. Some aspirational prompt components (travelling product illustration, six-section landing-page composition, self-drawing variant demo) may not be implemented; verify the template before claiming they are.

## Known documentation/implementation caveats

- The repository contains older scripts and notes for earlier 3-, 7-, or 8-intent iterations. Follow current code and checkpoint labels, not stale prose or sample counts.
- `test.py` and `test_tfidf.py` evaluate different model families and split strategies; do not conflate their metrics.
- `train_all.py` runs TF-IDF training/evaluation and then starts the UI; it does not train the PyTorch model.
- For a UI change, preserve existing HTML element IDs and endpoint contracts unless updating the corresponding JavaScript and Flask route together.
- For generated/annotated examples, keep raw proposals separate from canonical dataset rows; only explicitly approved rows should enter training.
