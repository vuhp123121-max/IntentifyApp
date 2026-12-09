"""Local Flask web interface for Intentify."""

from __future__ import annotations

import csv
import io
import json
import os
import re
import tempfile
import threading
import logging
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge
from dotenv import load_dotenv

from arbiter import classify_with_arbiter
from llm_client import INTENTS, classify_intent
from pytorch_intent import PyTorchIntentPredictor
from tfidf_intent import TfidfIntentClassifier

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", override=False)
HISTORY_PATH = ROOT / "history.json"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_HISTORY_ITEMS = 500
ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}
LANGUAGES = {"English", "Tiếng Việt"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES + 1024 * 1024
_history_lock = threading.Lock()
_ocr_lock = threading.Lock()
_ocr_engine = None
_intent_model = None
_pytorch_intent_model = None
LOGGER = logging.getLogger(__name__)


def _load_intent_model():
    """Load the trained local TF-IDF model once per UI process."""
    global _intent_model
    if _intent_model is None:
        model_path = ROOT / "model" / "intent_tfidf.joblib"
        if model_path.exists():
            _intent_model = TfidfIntentClassifier.load(model_path)
    return _intent_model


def _load_pytorch_intent_model():
    """Load the trained PyTorch checkpoint once for the web process."""
    global _pytorch_intent_model
    if _pytorch_intent_model is None:
        checkpoint = ROOT / "model" / "intent_classifier.pth"
        if checkpoint.exists():
            _pytorch_intent_model = PyTorchIntentPredictor(checkpoint)
    return _pytorch_intent_model


def _load_history() -> list[dict]:
    try:
        with HISTORY_PATH.open("r", encoding="utf-8") as stream:
            data = json.load(stream)
    except (OSError, json.JSONDecodeError):
        return []
    return data[:MAX_HISTORY_ITEMS] if isinstance(data, list) else []


def _save_history(items: list[dict]) -> None:
    temporary = HISTORY_PATH.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(items[:MAX_HISTORY_ITEMS], stream, ensure_ascii=False, indent=2)
    temporary.replace(HISTORY_PATH)


def _record_history(results: list[dict]) -> None:
    with _history_lock:
        history = _load_history()
        _save_history(results + history)


def _language(value: str | None, default: str) -> str:
    return value if value in LANGUAGES else default


def _classify(sentence: str, input_language: str, output_language: str) -> dict:
    backend = os.getenv("INTENT_BACKEND", "tfidf").strip().lower()
    if backend == "pytorch":
        model = _load_pytorch_intent_model()
        if model is not None:
            threshold = float(os.getenv("PYTORCH_OLLAMA_THRESHOLD", "0.70"))
            return classify_with_arbiter(
                sentence,
                input_language,
                output_language,
                model,
                classify_intent,
                threshold=threshold,
                log_path=ROOT / "logs" / "arbiter.jsonl",
            )
        LOGGER.warning("PyTorch checkpoint missing; falling back to configured TF-IDF/Ollama backend.")

    if backend == "tfidf":
        model = _load_intent_model()
    else:
        model = None
    if model is not None and backend == "tfidf":
        threshold = float(os.getenv("OLLAMA_REVIEW_THRESHOLD", "0.70"))
        return classify_with_arbiter(
            sentence,
            input_language,
            output_language,
            model,
            classify_intent,
            threshold=threshold,
            log_path=ROOT / "logs" / "arbiter.jsonl",
            primary_name="TF-IDF + Logistic Regression",
            primary_key="tfidf",
        )

    # Ollama can also be selected directly in .env with INTENT_BACKEND=ollama.
    prediction = classify_intent(
        sentence,
        input_language=input_language,
        output_language=output_language,
    )
    return {
        "sentence": sentence,
        "intent": prediction.intent,
        "self_reported_confidence": prediction.self_reported_confidence,
        "reasoning": prediction.reasoning,
        "source": "Ollama (local)",
        "scores": [],
        "status": prediction.status,
        "error": prediction.error,
    }


def _split_text_file(content: str) -> list[str]:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n+", content) if part.strip()]
    if len(paragraphs) > 1:
        return [" ".join(line.strip() for line in part.splitlines() if line.strip()) for part in paragraphs]
    return [line.strip() for line in content.splitlines() if line.strip()]


def _parse_csv_sentences(content: str) -> list[str]:
    rows = list(csv.reader(io.StringIO(content)))
    if not rows:
        return []
    header = [cell.strip().lower() for cell in rows[0]]
    if "sentence" in header:
        column = header.index("sentence")
        rows = rows[1:]
    else:
        column = 0
    return [row[column].strip() for row in rows if len(row) > column and row[column].strip()]


@app.get("/")
def home():
    model = _load_intent_model()
    intents = model.intents if model is not None else INTENTS
    return render_template("index.html", intents=intents)


@app.post("/api/classify")
def classify_route():
    payload = request.get_json(silent=True) or {}
    sentence = str(payload.get("sentence", "")).strip()
    if not sentence:
        return jsonify(error="Nhập câu hoặc đoạn văn trước khi phân loại."), 400
    try:
        result = _classify(
            sentence,
            _language(payload.get("input_language"), "English"),
            _language(payload.get("output_language"), "English"),
        )
    except Exception as error:
        return jsonify(error=str(error)), 502
    _record_history([result])
    return jsonify(result)


@app.post("/api/batch")
def batch_route():
    input_language = _language(request.form.get("input_language"), "English")
    output_language = _language(request.form.get("output_language"), "English")
    uploaded = request.files.get("file")
    if uploaded and uploaded.filename:
        suffix = Path(uploaded.filename).suffix.lower()
        raw = uploaded.read(MAX_UPLOAD_BYTES + 1)
        if len(raw) > MAX_UPLOAD_BYTES:
            return jsonify(error="Tệp vượt quá giới hạn 10 MB."), 413
        try:
            content = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            return jsonify(error="Tệp cần được lưu ở dạng UTF-8."), 400
        sentences = _parse_csv_sentences(content) if suffix == ".csv" else _split_text_file(content)
    else:
        payload = request.get_json(silent=True) or {}
        sentences = [line.strip() for line in str(payload.get("text", "")).splitlines() if line.strip()]
        input_language = _language(payload.get("input_language"), input_language)
        output_language = _language(payload.get("output_language"), output_language)

    if not sentences:
        return jsonify(error="Không tìm thấy câu nào để phân loại."), 400
    try:
        results = [_classify(sentence, input_language, output_language) for sentence in sentences]
    except Exception as error:
        return jsonify(error=str(error)), 502
    _record_history(results)
    return jsonify(results=results)


@app.post("/api/ocr")
def ocr_route():
    global _ocr_engine
    uploaded = request.files.get("image")
    if not uploaded or not uploaded.filename:
        return jsonify(error="Chọn một ảnh trước khi chạy OCR."), 400
    suffix = Path(uploaded.filename).suffix.lower()
    if suffix not in ALLOWED_IMAGE_EXTENSIONS:
        return jsonify(error="Định dạng ảnh cần là PNG, JPG, BMP hoặc TIFF."), 400
    raw = uploaded.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        return jsonify(error="Ảnh vượt quá giới hạn 10 MB."), 413

    try:
        from PIL import Image, ImageOps

        with Image.open(io.BytesIO(raw)) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
            if image.width * image.height > 40_000_000:
                return jsonify(error="Ảnh có độ phân giải quá lớn (tối đa 40 megapixel)."), 413
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temporary:
                temp_path = Path(temporary.name)

        try:
            image.save(temp_path, format="PNG")
            from rapidocr import RapidOCR

            with _ocr_lock:
                if _ocr_engine is None:
                    _ocr_engine = RapidOCR()
                recognized = _ocr_engine(str(temp_path))
            text = "\n".join(item.strip() for item in (recognized.txts if recognized else ()) if item.strip())
        finally:
            temp_path.unlink(missing_ok=True)
    except Exception as error:
        return jsonify(error=f"Không đọc được chữ trong ảnh: {error}"), 500
    if not text:
        return jsonify(error="Không tìm thấy chữ rõ ràng trong ảnh."), 422
    return jsonify(text=text, filename=Path(uploaded.filename).name)


@app.get("/api/history")
def history_route():
    with _history_lock:
        return jsonify(items=_load_history())


@app.delete("/api/history")
def clear_history_route():
    with _history_lock:
        _save_history([])
    return jsonify(ok=True)


@app.errorhandler(RequestEntityTooLarge)
def too_large(_error):
    return jsonify(error="Yêu cầu quá lớn. Giới hạn tải lên là 10 MB."), 413


if __name__ == "__main__":
    host = "127.0.0.1"
    port = int(os.getenv("INTENTIFY_PORT", "5000"))
    print(f"Intentify web đang chạy tại http://{host}:{port}")
    print("Nhấn Ctrl+C để dừng server.")
    app.run(host=host, port=port, debug=False, threaded=True, use_reloader=False)
