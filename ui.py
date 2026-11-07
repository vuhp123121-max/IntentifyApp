"""Tkinter interface for the Intentify intent-recognition app."""

import csv
import json
import threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import torch
from torch import nn

from model import IntentClassifier

BG = "#eef3fa"
NAV = "#0d1422"
TEXT = "#111827"
MUTED = "#65728a"
BLUE = "#2b63f6"
CYAN = "#28c9e8"
BORDER = "#cfd9e8"
SOFT_BLUE = "#eaf1ff"
GREEN = "#1f8f45"
RED = "#e1313d"

MAX_LEN = 20
EMBEDDING_DIM = 32
VOCAB_SIZE = 112
NUM_CLASSES = 3

MODEL_PATH = Path(__file__).parent / "model" / "intent_classifier.pth"
VOCAB_PATH = Path(__file__).parent / "model" / "vocab.json"

INTENT_LABELS = {
    "English": {
        "book_flight": "Book a flight",
        "book_hotel": "Book a hotel",
        "cancel_order": "Cancel an order",
        "check_weather": "Check the weather",
        "get_directions": "Get directions",
        "rent_car": "Rent a car",
        "travel_alert": "Travel alert",
        "out_of_scope": "Outside supported intents",
    },
    "Tiếng Việt": {
        "book_flight": "Đặt chuyến bay",
        "book_hotel": "Đặt phòng khách sạn",
        "cancel_order": "Hủy đơn hàng",
        "check_weather": "Hỏi thời tiết",
        "get_directions": "Hướng đường",
        "rent_car": "Thuê xe",
        "travel_alert": "Cảnh báo du lịch",
        "out_of_scope": "Ngoài phạm vi hỗ trợ",
    },
}

# Vietnamese names for display
INTENT_VIETNAMESE = {
    "book_flight": "Đặt chuyến bay",
    "book_hotel": "Đặt phòng khách sạn",
    "cancel_order": "Hủy đơn hàng",
    "check_weather": "Hỏi thời tiết",
    "get_directions": "Hướng đường",
    "rent_car": "Thuê xe",
    "travel_alert": "Cảnh báo du lịch",
}


class IntentifyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Intentify")
        self.geometry("1180x780")
        self.minsize(980, 680)
        self.configure(bg=BG)

        self.active_tab = tk.StringVar(value="Analyze")
        self.input_language = tk.StringVar(value="English")
        self.output_language = tk.StringVar(value="English")
        self.file_label = tk.StringVar(value="No file selected")
        self.single_status = tk.StringVar(value="Ready")
        self.batch_status = tk.StringVar(value="Ready")
        self._batch_file_sentences = []
        self._batch_results = []
        self._history = []
        self._busy = False

        self._build_nav()
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(fill="both", expand=True)
        self.show_analyze()

        # Tải mô hình và từ điển
        self._load_model()

    def _load_model(self):
        """Tải mô hình và từ điển từ file đã lưu."""
        try:
            checkpoint = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
            self.vocab = checkpoint["vocab"]
            self.intents = checkpoint["intents"]
            self.intent2idx = checkpoint["intent2idx"]

            self.model = IntentClassifier(
                vocab_size=len(self.vocab),
                num_classes=len(self.intents),
                embedding_dim=EMBEDDING_DIM,
                padding_idx=0,
            )
            self.model.load_state_dict(checkpoint["model_state_dict"])
            self.model.eval()
            print("✅ Đã tải mô hình PyTorch thành công.")
        except Exception as e:
            print(f"❌ Không thể tải mô hình: {e}")
            self.model = None
            self.vocab = None
            self.intents = None
            self.intent2idx = None

    def _build_nav(self):
        if hasattr(self, "nav"):
            self._clear(self.nav)
            nav = self.nav
        else:
            nav = tk.Frame(self, bg=NAV, height=58)
            self.nav = nav
            nav.pack(fill="x")
            nav.pack_propagate(False)

        brand = tk.Label(
            nav, text="■  Intentify", fg="white", bg=NAV,
            font=("Segoe UI", 17, "bold"),
        )
        brand.pack(side="left", padx=36)

        tabs = tk.Frame(nav, bg=NAV)
        tabs.pack(side="right", padx=36, fill="y")
        for name in ("Analyze", "Batch", "History", "Help"):
            label = tk.Label(
                tabs,
                text=name,
                fg="white" if name == self.active_tab.get() else "#aeb4c0",
                bg=NAV,
                font=("Segoe UI", 12, "bold" if name == self.active_tab.get() else "normal"),
                cursor="hand2",
                padx=14,
            )
            label.pack(side="left", fill="y")
            label.bind("<Button-1>", lambda _event, tab=name: self.switch_tab(tab))

    def switch_tab(self, tab):
        if self._busy:
            return
        self.active_tab.set(tab)
        self._clear(self.content)
        self._build_nav()
        if tab == "Analyze":
            self.show_analyze()
        elif tab == "Batch":
            self.show_batch()
        elif tab == "History":
            self.show_history()
        else:
            self.show_help()

    @staticmethod
    def _clear(widget):
        for child in widget.winfo_children():
            child.destroy()

    @staticmethod
    def _card(parent):
        return tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground=BORDER)

    @staticmethod
    def _button(parent, text, command, primary=False, width=16):
        return tk.Button(
            parent,
            text=text,
            command=command,
            width=width,
            height=2,
            bg=BLUE if primary else "white",
            fg="white" if primary else "#1f56d8",
            activebackground="#1f56d8" if primary else "#eef4ff",
            activeforeground="white" if primary else "#1f56d8",
            relief="solid",
            bd=0 if primary else 1,
            highlightthickness=1,
            highlightbackground=BLUE,
            font=("Segoe UI", 11, "bold" if primary else "normal"),
            cursor="hand2",
        )

    def _language_options(self, parent):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", pady=(14, 18))
        tk.Label(row, text="Input language", bg=BG, fg=TEXT).pack(side="left")
        ttk.Combobox(
            row, textvariable=self.input_language, values=("English", "Tiếng Việt"),
            state="readonly", width=14,
        ).pack(side="left", padx=(8, 28))
        tk.Label(row, text="Result language", bg=BG, fg=TEXT).pack(side="left")
        ttk.Combobox(
            row, textvariable=self.output_language, values=("English", "Tiếng Việt"),
            state="readonly", width=14,
        ).pack(side="left", padx=8)

    def show_analyze(self):
        page = tk.Frame(self.content, bg=BG)
        page.pack(fill="both", expand=True, padx=54, pady=30)

        tk.Label(
            page, text="Find the intent of a sentence", bg=BG, fg=TEXT,
            font=("Segoe UI", 24, "bold"),
        ).pack(anchor="w")
        tk.Label(
            page,
            text="Enter a sentence and let the AI model identify what the person wants.",
            bg=BG, fg=MUTED, font=("Segoe UI", 12),
        ).pack(anchor="w", pady=(6, 0))
        self._language_options(page)

        columns = tk.Frame(page, bg=BG)
        columns.pack(fill="both", expand=True)
        left = self._card(columns)
        left.pack(side="left", fill="both", expand=True, padx=(0, 18))
        right = self._card(columns)
        right.pack(side="left", fill="both", expand=True)

        input_body = tk.Frame(left, bg="white")
        input_body.pack(fill="both", expand=True, padx=22, pady=22)
        tk.Label(input_body, text="Add a sentence", bg="white", fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 14))
        self.single_text = tk.Text(input_body, height=7, wrap="word", font=("Segoe UI", 12),
                                   relief="solid", bd=1)
        self.single_text.pack(fill="x")
        self.single_text.insert("1.0", "Book me a flight from Hanoi to Tokyo next Friday morning")

        file_row = tk.Frame(input_body, bg="white")
        file_row.pack(anchor="w", pady=14)
        self._button(file_row, "Load .txt/.csv", self.choose_single_file, width=14).pack(side="left")
        tk.Label(file_row, textvariable=self.single_status, bg="white", fg=MUTED).pack(
            side="left", padx=10
        )

        buttons = tk.Frame(input_body, bg="white")
        buttons.pack(anchor="w", pady=(8, 0))
        self.single_button = self._button(
            buttons, "Find the intent", self._on_find_intent, primary=True, width=17
        )
        self.single_button.pack(side="left")
        self._button(buttons, "Clear", self._clear_single, width=10).pack(side="left", padx=10)

        result_body = tk.Frame(right, bg="white")
        result_body.pack(fill="both", expand=True, padx=22, pady=22)
        tk.Label(result_body, text="Result", bg="white", fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 14))
        self.result_sentence = tk.Label(result_body, text="Your sentence will appear here.",
                                        bg="white", fg=MUTED, wraplength=440, justify="left")
        self.result_sentence.pack(anchor="w", pady=(0, 16))
        self.result_intent = tk.Label(result_body, text="—", bg=SOFT_BLUE, fg=TEXT,
                                      font=("Segoe UI", 21, "bold"), anchor="w", padx=14, pady=12)
        self.result_intent.pack(fill="x")
        self.result_label = tk.Label(result_body, text="", bg="white", fg=MUTED,
                                     font=("Consolas", 11))
        self.result_label.pack(anchor="w", pady=(8, 14))
        self.result_confidence = tk.Label(result_body, text="Estimated confidence: —",
                                          bg="white", fg=TEXT, font=("Segoe UI", 11, "bold"))
        self.result_confidence.pack(anchor="w", pady=(0, 12))
        tk.Label(result_body, text="Explanation", bg="white", fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.result_reasoning = tk.Label(result_body, text="", bg="white", fg=MUTED,
                                         wraplength=440, justify="left")
        self.result_reasoning.pack(anchor="w", pady=(6, 12))
        self.result_source = tk.Label(result_body, text="", bg="white", fg=MUTED)
        self.result_source.pack(anchor="w")

    def _clear_single(self):
        self.single_text.delete("1.0", "end")
        self.single_status.set("Ready")

    def choose_single_file(self):
        path = filedialog.askopenfilename(
            title="Choose a sentence file",
            filetypes=(("Text or CSV", "*.txt *.csv"), ("All files", "*.*")),
        )
        if not path:
            return
        try:
            sentences = self._read_sentences(path)
        except (OSError, UnicodeError, csv.Error, ValueError) as exc:
            messagebox.showerror("Could not read file", str(exc))
            return
        if not sentences:
            messagebox.showwarning("Empty file", "No non-empty sentences were found.")
            return
        self.single_text.delete("1.0", "end")
        self.single_text.insert("1.0", sentences[0])
        extra = f" (first of {len(sentences)}; use Batch for multiple sentences)" if len(sentences) > 1 else ""
        self.single_status.set(Path(path).name + extra)

    def _on_find_intent(self):
        sentence = self.single_text.get("1.0", "end").strip()
        if not sentence:
            messagebox.showwarning("Missing sentence", "Enter a sentence first.")
            return

        if self.model is None or self.vocab is None:
            messagebox.showerror("Model not loaded", "Cannot load the model. Please check model files.")
            return
        self._busy = True
        self.single_button.config(state="disabled")
        self.single_status.set("Analyzing with model…")

        def work():
            try:
                token_ids = self.encode_sentence(sentence, self.vocab, MAX_LEN)
                input_tensor = torch.tensor([token_ids], dtype=torch.long)
                with torch.no_grad():
                    scores = self.model(input_tensor)
                pred = scores.argmax(dim=1).item()
                intent_name = self.intents[pred]
                confidence = torch.softmax(scores, dim=1)[0, pred].item()
                scores_list = scores[0].tolist()
                result = {"intent": intent_name, "confidence": confidence, "scores": scores_list}
                self.after(0, lambda r=result: self._show_single_result(sentence, r))
            except Exception as exc:
                self.after(0, lambda error=exc: self._show_single_error(error))

        threading.Thread(target=work, daemon=True).start()

        self.single_button.config(state="normal")

    def encode_sentence(self, sentence: str, vocab: dict, max_len: int) -> list:
        """
        Mã hóa câu thành danh sách mã token (id).
        Tương tự encode_sentence() trong train.py.
        """
        tokens = sentence.lower().replace("\n", "").split()[:max_len]
        ids = []
        for token in tokens:
            ids.append(vocab.get(token, vocab.get("<UNK>", 1)))
        while len(ids) < max_len:
            ids.append(0)
        return ids

    def predict_intent(self, sentence: str) -> dict:
        """
        Dự đoán intent của một câu bằng mô hình PyTorch.
        Trả về: {"intent": str, "confidence": float, "scores": list}
        """
        if self.model is None or self.vocab is None:
            return {"intent": "error", "confidence": 0.0, "scores": [],
                    "error": "Model not loaded"}

        try:
            token_ids = self.encode_sentence(sentence, self.vocab, MAX_LEN)
            input_tensor = torch.tensor([token_ids], dtype=torch.long)
            with torch.no_grad():
                scores = self.model(input_tensor)
            pred = scores.argmax(dim=1).item()
            intent_name = self.intents[pred]
            confidence = torch.softmax(scores, dim=1)[0, pred].item()
            scores_list = scores[0].tolist()
            return {"intent": intent_name, "confidence": confidence, "scores": scores_list}
        except Exception as e:
            return {"intent": "error", "confidence": 0.0, "scores": [],
                    "error": str(e)}

    def _show_single_result(self, sentence, result):
        tokens = sentence.lower().replace("\n", "").split()[:max_len]
        ids = []
        for token in tokens:
            ids.append(vocab.get(token, vocab.get("<UNK>", 1)))
        while len(ids) < max_len:
            ids.append(0)
        return ids

    def _show_single_result(self, sentence, result):
        """
        Hiển thị kết quả dự đoán lên giao diện.
        """
        self._busy = False
        self._history.insert(0, {
            "sentence": sentence,
            "intent": result["intent"],
            "confidence": result["confidence"],
            "scores": result["scores"],
        })

        if self.active_tab.get() != "Analyze":
            return

        language = self.output_language.get()
        if language == "Tiếng Việt":
            display = INTENT_VIETNAMESE.get(result["intent"], result["intent"])
        else:
            display = INTENT_LABELS[language].get(result["intent"], result["intent"])

        self.result_sentence.config(text=sentence)
        self.result_intent.config(text=display)
        self.result_label.config(text=result["intent"])
        self.result_confidence.config(text=f"Estimated confidence: {result['confidence']:.0%}")
        self.result_reasoning.config(text="Prediction from PyTorch model (local, fast)")
        self.result_source.config(text="Source: Local model (IntentClassifier)")
        self.single_status.set("Done")
        self.single_button.config(state="normal")

    def _show_single_error(self, error):
        self._busy = False
        if self.active_tab.get() != "Analyze":
            return
        self.single_button.config(state="normal")
        self.single_status.set("Could not analyze")
        messagebox.showerror("Intent analysis failed", self._friendly_error(error))

    @staticmethod
    def _friendly_error(error):
        return str(error)

    @staticmethod
    def _read_sentences(path):
        file_path = Path(path)
        if file_path.suffix.lower() == ".txt":
            with file_path.open("r", encoding="utf-8-sig") as file:
                return [line.strip() for line in file if line.strip()]

        with file_path.open("r", encoding="utf-8-sig", newline="") as file:
            rows = list(csv.reader(file))
        if not rows:
            return []

        header = [cell.strip().lower() for cell in rows[0]]
        if "sentence" in header:
            sentence_index = header.index("sentence")
            rows = rows[1:]
        else:
            sentence_index = 0

        sentences = []
        for row in rows:
            if len(row) > sentence_index and row[sentence_index].strip():
                sentences.append(row[sentence_index].strip())
        return sentences

    def show_batch(self):
        page = tk.Frame(self.content, bg=BG)
        page.pack(fill="both", expand=True, padx=44, pady=24)
        tk.Label(page, text="Analyze multiple sentences", bg=BG, fg=TEXT,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        self._language_options(page)

        inputs = self._card(page)
        inputs.pack(fill="x", pady=(0, 14))
        body = tk.Frame(inputs, bg="white")
        body.pack(fill="x", padx=18, pady=16)
        tk.Label(body, text="Upload a .txt/.csv file or paste one sentence per line.",
                 bg="white", fg=MUTED).pack(anchor="w")
        actions = tk.Frame(body, bg="white")
        actions.pack(fill="x", pady=10)
        self._button(actions, "Choose file", self.choose_batch_file, width=13).pack(side="left")
        tk.Label(actions, textvariable=self.file_label, bg="white", fg=MUTED).pack(
            side="left", padx=10
        )
        self.batch_text = tk.Text(body, height=4, wrap="word", font=("Segoe UI", 11), relief="solid", bd=1)
        self.batch_text.pack(fill="x", pady=(2, 10))
        self.batch_button = self._button(body, "Find the intents", self._on_find_batch,
                                         primary=True, width=17)
        self.batch_button.pack(side="left")
        self._button(body, "Clear", self._clear_batch, width=10).pack(side="left", padx=10)
        tk.Label(body, textvariable=self.batch_status, bg="white", fg=MUTED).pack(side="left")

        results = self._card(page)
        results.pack(fill="both", expand=True)
        result_body = tk.Frame(results, bg="white")
        result_body.pack(fill="both", expand=True, padx=18, pady=14)
        heading = tk.Frame(result_body, bg="white")
        heading.pack(fill="x")
        tk.Label(heading, text="Results", bg="white", fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(side="left")
        self._button(heading, "Download CSV", self._download_results, width=14).pack(side="right")
        self.batch_summary = tk.Label(result_body, text="No sentences analyzed yet.",
                                      bg="white", fg=MUTED)
        self.batch_summary.pack(anchor="w", pady=(10, 8))

        table_frame = tk.Frame(result_body, bg="white")
        table_frame.pack(fill="both", expand=True)
        columns = ("sentence", "intent", "confidence")
        self.batch_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        self.batch_tree.heading("sentence", text="Sentence")
        self.batch_tree.heading("intent", text="Intent")
        self.batch_tree.heading("confidence", text="Confidence")
        self.batch_tree.column("sentence", width=540, anchor="w")
        self.batch_tree.column("intent", width=210, anchor="w")
        self.batch_tree.column("confidence", width=110, anchor="center")
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.batch_tree.yview)
        self.batch_tree.configure(yscrollcommand=scroll.set)
        self.batch_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def choose_batch_file(self):
        path = filedialog.askopenfilename(
            title="Choose sentence file",
            filetypes=(("Text or CSV", "*.txt *.csv"), ("All files", "*.*")),
        )
        if not path:
            return
        try:
            sentences = self._read_sentences(path)
        except (OSError, UnicodeError, csv.Error, ValueError) as exc:
            messagebox.showerror("Could not read file", str(exc))
            return
        self._batch_file_sentences = sentences
        self.file_label.set(f"{Path(path).name} ({len(sentences)} sentences)")

    def _clear_batch(self):
        self.batch_text.delete("1.0", "end")
        self._batch_file_sentences = []
        self.file_label.set("No file selected")
        self.batch_status.set("Ready")

    def _on_find_batch(self):
        pasted = [line.strip() for line in self.batch_text.get("1.0", "end").splitlines() if line.strip()]
        sentences = pasted or list(self._batch_file_sentences)
        if not sentences:
            messagebox.showwarning("No sentences", "Paste sentences or choose a file first.")
            return

        if self.model is None or self.vocab is None:
            messagebox.showerror("Model not loaded", "Cannot load the model. Please check model files.")
            return

        self._busy = True
        self.batch_button.config(state="disabled")
        self.batch_status.set(f"Analyzing {len(sentences)} sentence(s)…")
        self._batch_results = []
        for item in self.batch_tree.get_children():
            self.batch_tree.delete(item)

        def work():
            try:
                results = []
                for index, sentence in enumerate(sentences, start=1):
                    token_ids = self.encode_sentence(sentence, self.vocab, MAX_LEN)
                    input_tensor = torch.tensor([token_ids], dtype=torch.long)
                    with torch.no_grad():
                        scores = self.model(input_tensor)
                    pred = scores.argmax(dim=1).item()
                    intent_name = self.intents[pred]
                    confidence = torch.softmax(scores, dim=1)[0, pred].item()
                    scores_list = scores[0].tolist()
                    results.append({
                        "sentence": sentence,
                        "intent": intent_name,
                        "confidence": confidence,
                        "scores": scores_list,
                    })
                    self.after(0, lambda i=index, n=len(sentences): self.batch_status.set(
                        f"Analyzed {i} of {n} sentence(s)…"
                    ))
                self.after(0, lambda data=results: self._show_batch_results(data))
            except Exception as exc:
                self.after(0, lambda error=exc: self._show_batch_error(error))

        threading.Thread(target=work, daemon=True).start()

    def _show_batch_results(self, results):
        self._busy = False
        self._batch_results = results
        self._history[0:0] = results
        if self.active_tab.get() != "Batch":
            return
        labels = INTENT_LABELS[self.output_language.get()]
        needs_review = sum(
            row["intent"] == "out_of_scope" or row["confidence"] < 0.6 for row in results
        )
        self.batch_summary.config(
            text=f"{len(results)} checked  •  {len(results) - needs_review} confident  •  {needs_review} need review"
        )
        for row in results:
            self.batch_tree.insert(
                "", "end",
                values=(row["sentence"], labels[row["intent"]], f"{row['confidence']:.0%}"),
            )
        self.batch_status.set("Done")
        self.batch_button.config(state="normal")

    def _show_batch_error(self, error):
        self._busy = False
        if self.active_tab.get() != "Batch":
            return
        self.batch_button.config(state="normal")
        self.batch_status.set("Could not finish batch")
        messagebox.showerror("Batch analysis failed", self._friendly_error(error))

    def _download_results(self):
        if not self._batch_results:
            messagebox.showinfo("No results", "Analyze a batch before downloading results.")
            return
        path = filedialog.asksaveasfilename(
            title="Save results",
            defaultextension=".csv",
            filetypes=(("CSV file", "*.csv"),),
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as file:
                writer = csv.DictWriter(
                    file, fieldnames=("sentence", "intent", "confidence", "reasoning")
                )
                writer.writeheader()
                writer.writerows(self._batch_results)
        except OSError as exc:
            messagebox.showerror("Could not save results", str(exc))
            return
        messagebox.showinfo("Saved", f"Results saved to:\n{path}")

    def show_history(self):
        page = tk.Frame(self.content, bg=BG)
        page.pack(fill="both", expand=True, padx=54, pady=36)
        tk.Label(page, text="History", bg=BG, fg=TEXT,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w", pady=(0, 18))
        if not self._history:
            tk.Label(page, text="Results from this session will appear here.",
                     bg=BG, fg=MUTED).pack(anchor="w")
            return
        for row in self._history:
            card = self._card(page)
            card.pack(fill="x", pady=(0, 10))
            language = self.output_language.get()
            if language == "Tiếng Việt":
                display = INTENT_VIETNAMESE.get(row["intent"], row["intent"])
            else:
                display = row["intent"]
            tk.Label(card, text=row["sentence"], bg="white", fg=TEXT,
                     wraplength=950, justify="left").pack(anchor="w", padx=18, pady=(12, 4))
            tk.Label(card, text=f"{display} ({row['confidence']:.0%})",
                     bg="white", fg=MUTED, wraplength=950, justify="left").pack(
                         anchor="w", padx=18, pady=(0, 12)
                     )

    def show_help(self):
        page = tk.Frame(self.content, bg=BG)
        page.pack(fill="both", expand=True, padx=54, pady=36)
        card = self._card(page)
        card.pack(fill="x")
        tk.Label(card, text="Help", bg="white", fg=TEXT,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w", padx=24, pady=(22, 12))
        help_text = (
            "This app uses a local PyTorch AI model to identify the intent "
            "of a sentence you type.\n\n"
            "Supported intents:\n"
            "• book_flight — booking a flight\n"
            "• book_hotel — booking a hotel\n"
            "• cancel_order — cancelling an order\n"
            "• check_weather — asking about weather\n"
            "• get_directions — asking for directions\n"
            "• rent_car — renting a car\n"
            "• travel_alert — reporting a travel issue\n\n"
            "How it works:\n"
            "• Type a sentence in the Analyze tab\n"
            "• Choose English or Tiếng Việt for the result language\n"
            "• The AI predicts the intent and gives a confidence score (0-100%)\n"
            "• Use Batch to analyze multiple sentences at once\n"
            "• View results in History\n"
            "• Download batch results as a CSV file\n\n"
            "Note: No internet required. All processing is done locally on your computer."
        )
        tk.Label(card, text=help_text, bg="white", fg=MUTED,
                 font=("Segoe UI", 12), justify="left", wraplength=940).pack(
                     anchor="w", padx=24, pady=(0, 24)
                 )


if __name__ == "__main__":
    app = IntentifyApp()
    app.mainloop()
