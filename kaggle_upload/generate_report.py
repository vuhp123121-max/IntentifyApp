#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate the Intentify project report (.docx).
Output: report_intify.docx
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

PROJECT_DIR = r"D:\Kỹ Thuật Học Sâu\My project\MyDeepLearningProject"
OUTPUT_PATH = os.path.join(PROJECT_DIR, "report_intify.docx")


def set_cell_background(cell, color_hex):
    """Set cell shading color."""
    shading = cell._element.get_or_add_tcPr()
    shading_elm = shading.makeelement(qn('w:shd'), {
        qn('w:fill'): color_hex,
        qn('w:val'): 'clear',
    })
    shading.append(shading_elm)


def add_para(doc, text, bold=False, size=11, align=None, space_after=6, color=None, level=None, font_name='Calibri'):
    """Add a paragraph with formatting."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = font_name
    if color:
        run.font.color.rgb = RGBColor(*color)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    return p


def add_heading_styled(doc, text, level=1):
    """Add a heading."""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = 'Calibri'
        if level == 1:
            run.font.size = Pt(16)
        elif level == 2:
            run.font.size = Pt(14)
        elif level == 3:
            run.font.size = Pt(12)
    return h


def style_table_header(table):
    """Style header row."""
    for cell in table.rows[0].cells:
        set_cell_background(cell, "2B63F6")
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.bold = True
                run.font.size = Pt(10)


def add_table(doc, headers, rows):
    """Create a formatted table."""
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.size = Pt(10)
    style_table_header(table)
    for row_data in rows:
        row = table.add_row()
        for i, val in enumerate(row_data):
            cell = row.cells[i]
            cell.text = str(val)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(10)
    doc.add_paragraph()  # spacer
    return table


# ════════════════════════════════════════════════════════════
# BUILD DOCUMENT
# ════════════════════════════════════════════════════════════
doc = Document()

# Set default font
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

# ---- TITLE PAGE ----
for _ in range(6):
    doc.add_paragraph()

add_para(doc, "BÁO CÁO KỸ THUẬT", bold=True, size=28,
         align=WD_ALIGN_PARAGRAPH.CENTER, color=(43, 99, 246), space_after=4)

add_para(doc, "Nhận diện ý định (Intent) du lịch bằng mô hình học sâu", bold=True,
         size=18, align=WD_ALIGN_PARAGRAPH.CENTER, color=(43, 99, 246), space_after=12)

add_para(doc, "Dự án Intentify — Python + PyTorch + Tkinter", size=13,
         align=WD_ALIGN_PARAGRAPH.CENTER, color=(100, 100, 100), space_after=24)

add_para(doc, "── Thông tin chung ──", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
info_table = doc.add_table(rows=0, cols=2)
info_table.style = 'Table Grid'
info_rows = [
    ("Dự án", "Intentify (Intent Identification)"),
    ("Môn học", "Học sâu (Deep Learning) - PyTorch"),
    ("Công nghệ", "Python 3.11, PyTorch, Tkinter, Ollama"),
    ("Tác giả", "Nhóm nghiên cứu"),
    ("Ngày", "Tháng 11, 2026"),
]
for label, value in info_rows:
    row = info_table.add_row()
    row.cells[0].text = label
    row.cells[1].text = value
    for cell in row.cells:
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.size = Pt(11)
    row.cells[0].paragraphs[0].runs[0].bold = True

doc.add_page_break()

# ---- CONTENTS (simple list) ----
add_heading_styled(doc, "NỘI DUNG", level=1)
toc = [
    "Chương 1: Giới thiệu đề tài",
    "  1.1  Lý do chọn đề tài",
    "  1.2  Mục tiêu nghiên cứu",
    "  1.3  Đối tượng và phạm vi nghiên cứu",
    "  1.4  Ý nghĩa khoa học và thực tiễn",
    "  1.5  Bố cục báo cáo",
    "Chương 2: Cơ sở lý thuyết",
    "  2.1  Tổng quan về xử lý ngôn ngữ tự nhiên",
    "  2.2  Biểu diễn văn bản cho mô hình học sâu",
    "  2.3  Mạng nơ-ron và PyTorch",
    "  2.4  Mô hình ngôn ngữ lớn và Ollama",
    "  2.5  Các công nghệ xây dựng ứng dụng",
    "Chương 3: Phân tích và thiết kế hệ thống",
    "  3.1  Khảo sát yêu cầu hệ thống",
    "  3.2  Dữ liệu và các nhãn ý định",
    "  3.3  Kiến trúc tổng thể hệ thống",
    "Chương 4: Thử nghiệm và đánh giá",
    "  4.1  Môi trường thử nghiệm",
    "  4.2  Thử nghiệm quy trình huấn luyện mô hình",
    "  4.3  Thử nghiệm đánh giá mô hình PyTorch",
    "  4.4  Thử nghiệm phân loại văn bản đơn bằng giao diện",
    "  4.5  Thử nghiệm phân loại văn bản hàng loạt",
    "  4.6  Thử nghiệm kết nối và phản hồi từ Ollama",
    "  4.7  Đánh giá kết quả",
]
for item in toc:
    is_chapter = item.startswith("Chương")
    add_para(doc, item, bold=is_chapter, size=11 if is_chapter else 10, space_after=3)

doc.add_page_break()

# ════════════════════════════════════════════════════════════
# CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI
# ════════════════════════════════════════════════════════════
add_heading_styled(doc, "CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI", level=1)

# 1.1
add_heading_styled(doc, "1.1. Lý do chọn đề tài", level=2)
add_para(doc, (
    "Đề tài \"Nhận diện ý định du lịch\" được lựa chọn với mục đích hoàn thiện một pipeline "
    "học sâu thực tế từ đầu đến cuối, bao gồm: thu thập dữ liệu, tiền xử lý, xây dựng từ điển, "
    "huấn luyện mô hình phân loại, đánh giá và phát triển giao diện người dùng. Việc gồm một "
    "giao diện Tkinter (Intentify) giúp người dùng thử nghiệm trực quan mô hình, đồng thời "
    "cung cấp một bài toán mẫu cho việc học cách triển khai hệ thống NLP trong môi trường thực tế."
))

# 1.2
add_heading_styled(doc, "1.2. Mục tiêu nghiên cứu", level=2)
add_para(doc, "Tiêu chí nghiên cứu được minh chỉ định ở những mục sau.")
add_para(doc, (
    "1.2.1. Xây dựng mô hình phân loại ý định du lịch: Tạo mô hình PyTorch (IntentClassifier) "
    "dựa trên lớp Embedding kết hợp gộp mean/max để nhận diện 7 loại ý định du lịch từ văn bản tiếng Anh, "
    "bao gồm book_flight, book_hotel, cancel_order, check_weather, get_directions, rent_car, travel_alert."
))
add_para(doc, (
    "1.2.2. Xây dựng quy trình chuẩn bị dữ liệu và huấn luyện mô hình: Tự động thực hiện đọc CSV, "
    "xây từ điển (vocab), chia tập train/val, huấn luyện với optimizer Adam, lưu checkpoint và vocab để "
    "sử dụng lại."
))
add_para(doc, (
    "1.2.3. Xây dựng giao diện hỗ trợ phân loại văn bản: Phát triển ứng dụng Tkinter với các tab "
    "Analyze (phân loại một câu), Batch (phân loại hàng loạt), History (lịch sử) và Help (hướng dẫn)."
))

# 1.3
add_heading_styled(doc, "1.3. Đối tượng và phạm vi nghiên cứu", level=2)
add_para(doc, (
    "Đối tượng nghiên cứu gồm: (1) Tập dữ liệu huấn luyện gồm 4.962 câu tiếng Anh thuộc 7 nhóm ý định "
    "được tích hợp từ dữ liệu gốc 39 câu (3 intent) và tăng cường (expansion + augmentation). "
    "(2) Mô hình IntentClassifier dùng PyTorch với cấu trúc Embedding + Mean/Max pooling + Linear. "
    "(3) Giao diện Tkinter để thử nghiệm. Phạm vi không bao gồm: xử lý ngôn ngữ tự nhiên đa ngôn ngữ, "
    "lưu trữ đám mây, tích hợp API bên thứ ba ngoài Ollama."
))

# 1.4
add_heading_styled(doc, "1.4. Ý nghĩa khoa học và thực tiễn", level=2)
add_para(doc, "Kết quả của đề tài có ý nghĩa như sau:")
add_para(doc, "• Khoa học: Minh họa quy trình hoàn chỉnh NLP từ dữ liệu -> model -> evaluation -> UI.")
add_para(doc, "• Thực tiễn: Cung cấp công cụ thử nghiệm nhận diện ý định du lịch giúp người dùng tiện lợi.")
add_para(doc, "• Phương pháp: Đóng góp cách xây dựng pipeline train/test với PyTorch, thực hành data augmentation.")
add_para(doc, "• Tích lũy: Khả năng mở rộng sang nhiều intent khác, tích hợp Ollama cho model lớn.")

# 1.5
add_heading_styled(doc, "1.5. Bố cục báo cáo", level=2)
add_para(doc, (
    "Báo cáo gồm 4 chương: Chương 1 giới thiệu đề tài; Chương 2 nêu cơ sở lý thuyết về NLP, "
    "biểu diễn văn bản, mạng nơ-ron PyTorch, và mô hình ngôn ngữ lớn Ollama; Chương 3 phân tích và thiết kế "
    "hệ thống; Chương 4 trình bày thử nghiệm và đánh giá kết quả."
))

doc.add_page_break()

# ════════════════════════════════════════════════════════════
# CHƯƠNG 2: CƠ SỞ LÝ THUYẾT
# ════════════════════════════════════════════════════════════
add_heading_styled(doc, "CHƯƠNG 2: CƠ SỞ LÝ THUYẾT", level=1)

# 2.1
add_heading_styled(doc, "2.1. Tổng quan về xử lý ngôn ngữ tự nhiên", level=2)
add_para(doc, "2.1.1. Bài toán phân loại văn bản", level=3)
add_para(doc, (
    "Phân loại văn bản (text classification) là bài toán gán một văn bản (câu, đoạn, bài viết) "
    "vào một trong các nhãn đã biết trước. Văn bản được biểu diễn dưới dạng vectơ số, sau đó "
    "được đưa vào mô hình học máy để học ánh xạ từ văn bản -> lớp nhãn. Ví dụ: nhận diện chủ đề tin tức."
))

add_para(doc, "2.1.2. Bài toán nhận diện ý định (intent recognition)", level=3)
add_para(doc, (
    "Nhận diện ý định là một hình thức đặc thù của phân loại văn bản, trong đó mục đích là phát hiện "
    "ý định của người dùng trong một cuộc trò chuyện (chatbot, trợ lý ảo). Ý định (intent) thường là "
    "một mục đích hành động cụ thể, ví dụ: \"book_flight\" (đặt vé máy bay), \"check_weather\" (hỏi thời tiết). "
    "Trong dự án Intentify, 7 intent du lịch được định nghĩa như bảng 2.1."
))

add_table(doc,
    ["Intent", "Ý nghĩa"],
    [
        ("book_flight", "Tìm, so sánh, đổi hoặc đặt vé máy bay"),
        ("book_hotel", "Tìm hoặc đặt phòng khách sạn"),
        ("cancel_order", "Hủy đơn hàng hoặc đặt đã xác nhận"),
        ("check_weather", "Hỏi về điều kiện thời tiết"),
        ("get_directions", "Hỏi hướng đi hoặc định vị"),
        ("rent_car", "Thuê xe hoặc phương tiện khác"),
        ("travel_alert", "Cảnh báo du lịch, nguy cơ, sự cố theo quy định"),
    ])

add_para(doc, "2.1.3. Các khó khăn khi phân loại câu và đoạn văn", level=3)
add_para(doc, (
    "• Vocab liệt kê: nhiều từ hiếm -> chỉ số cao." 
    "• Ngắn/độ dài: câu ngắn không đủ ngữ cảnh, đoạn dài nhiễu." 
    "• Wow of words: từ lóng, lỗi chính tả, tôn ngữ." 
    "• Phân lớp mất cân bằng: một intent có nhiều hơn các intent khác." 
    "• Đa nghĩa: từ có nhiều ý nghĩa, ngữ cảnh quyết định."
))

# 2.2
add_heading_styled(doc, "2.2. Biểu diễn văn bản cho mô hình học sâu", level=2)
add_para(doc, "2.2.1. Tách từ và chuẩn hóa văn bản", level=3)
add_para(doc, (
    "Mỗi câu được biến đổi thành danh sách từ: xuống cấp (lowercased), bỏ ký tự xuống dòng, tách "
    "theo khoảng trắng. Trong train.py, hàm sentence_features() thực hiện: sentence.lower().replace(\"\\n\", \"\").split(). "
    "Với mỗi từ liền kề tạo bigram dạng \"<BG>{left}|{right}\" để nắm giữ cấu trúc ngữ pháp gần."
))

add_para(doc, "2.2.2. Xây dựng từ điển từ vựng (vocab)", level=3)
add_para(doc, (
    "Từ điển vocab ánh xạ từ -> id. 0 là <PAD> (padding), 1 là <UNK> (unknown). "
    "Các từ còn lại được sắp xếp theo tần suất xuất hiện giảm dần (Counter.most_common()). "
    "Vocab được lưu dưới dạng JSON (model/vocab.json)."
))

add_para(doc, "2.2.3. Biểu diễn từ bằng vector nhúng (embedding)", level=3)
add_para(doc, (
    "Mỗi từ được chuyển thành vector cơ số n (embedding_dim). Mô hình dùng nn.Embedding(num_embeddings=vocab_size, "
    "embedding_dim=32, padding_idx=0). Kết quả: (batch, seq_len, embedding_dim)."
))

add_para(doc, "2.2.4. Biểu diễn cặp từ liền kề (bigrams)", level=3)
add_para(doc, (
    "Tạo bigram: f\"<BG>{left}|{right}\" cho mỗi cặp (word[i], word[i+1]). "
    "Điểm cộng trong từ điển, tăng kích thước feature length. Các bigram nắm giữ cấu trúc từ ghép."
))

# 2.3
add_heading_styled(doc, "2.3. Mạng nơ-ron và PyTorch", level=2)
add_para(doc, "2.3.1. Tổng quan về mạng nơ-ron", level=3)
add_para(doc, (
    "Mạng nơ-ron nhân tạo mô phỏng cấu trúc của hệ thần kinh thực sự với các nơ-ron kết nối; "
    "mỗi nơ-ron nhận nhiều đầu vào, nhân với trọng số, cộng bias, sau đó áp dụng hàm kích hoạt. "
    "Chạy ngược qua nhiều lớp để huấn luyện."
))

add_para(doc, "2.3.2. Lớp Embedding", level=3)
add_para(doc, (
    "nn.Embedding chuyển chỉ số từ 0..vocab_size thành vectordimension embedding_dim. "
    "padding_idx=0 khiến row embedding của <PAD> được giữ cố định = 0, tránh ảnh hưởng đến thống kê."
))

add_para(doc, "2.3.3. Gộp đặc trưng trung bình và cực đại", level=3)
add_para(doc, (
    "Sang từ tensor (batch, seq_len, embedding_dim) -> dự đoán (batch, embedding_dim*2):"
))
add_para(doc, (
    "• Mean pooling: tính trung bình các vector thực (bỏ padding 0)."
    "• Max pooling: lấy giá trị cực đại theo chiều seq_len cho mỗi chiều embedding, với việc che padding bằng giá trị rất nhỏ (torch.finfo(dtype).min)."
    "• Concat: vconcat mean và max -> 64 chiều (32*2)."
    "• Linear layer -> num_classes logits."
    "Logic này giúp giữ cả ý nghĩa tổng quát và các từ quan trọng, tránh sự sụt giảm trong đoạn dài."
))

add_para(doc, "2.3.4. Hàm mất mát và thuật toán tối ưu", level=3)
add_para(doc, (
    "Hàm mất mát: CrossEntropyLoss (multi-class classification)."
    "Tối ưu: Adam optimizer với learning rate (0.001 với train.py, 0.0005 với train_enhanced.py)."
    "Quy trình từng epoch: forward -> loss.backward() -> optimizer.step()."
))

# 2.4
add_heading_styled(doc, "2.4. Mô hình ngôn ngữ lớn và Ollama", level=2)
add_para(doc, "2.4.1. Khái niệm mô hình ngôn ngữ lớn", level=3)
add_para(doc, (
    "Mô hình ngôn ngữ lớn (LLM) dùng kiến trúc Transformer, sinh chuỗi từ các token trước đó. "
    "Ollama là công cụ chạy các LLM cục bộ: sau khi đã cài đặt ollama (OLLAMA_HOST=http://localhost:11434), "
    "có thể chạy: ollama pull qwen3:8b."
))

add_para(doc, "2.4.2. Gửi yêu cầu và nhận kết quả phân loại qua Ollama", level=3)
add_para(doc, (
    "llm_client.py gửi HTTP POST đến {host}/api/chat với JSON sau:"
    "\n"
    "{\n"
    "  \"model\": model_name,\n"
    "  \"messages\": [\n"
    "    { \"role\": \"system\", \"content\": system_prompt },\n"
    "    { \"role\": \"user\", \"content\": sentence.strip() }\n"
    "  ],\n"
    "  \"format\": {\n"
    "    \"type\": \"object\",\n"
    "    \"properties\": {\n"
    "      \"intent\": { \"type\": \"string\", \"enum\": [list of 8 intents] },\n"
    "      \"confidence\": { \"type\": \"number\", \"minimum\": 0, \"maximum\": 1 },\n"
    "      \"reasoning\": { \"type\": \"string\" }\n"
    "    },\n"
    "    \"required\": [\"intent\", \"confidence\", \"reasoning\"]\n"
    "  },\n"
    "  \"stream\": false,\n"
    "  \"options\": { \"temperature\": 0 }\n"
    "}\n"
    "Hệ thống prompt (system_prompt) định nghĩa rõ 8 intent, cách suy luận, ngôn ngữ đầu vào/cuối ra."
    "Mô hình trả về JSON chứa intent (enum), confidence (0..1), reasoning (giải thích ngắn)."
))

add_para(doc, "2.4.3. Định dạng kết quả gồm ý định, độ tin cậy và giải thích", level=3)
add_para(doc, (
    "Result dataclass IntentPrediction: intent (string), confidence (float 0..1), reasoning (string). "
    "Thông tin này được hiển thị trên giao diện UI trong các label: result_intent, result_confidence, result_reasoning."
))

# 2.5
add_heading_styled(doc, "2.5. Các công nghệ xây dựng ứng dụng", level=2)
add_para(doc, "2.5.1. Python và PyTorch", level=3)
add_para(doc, (
    "Python 3.11 (đã cài .venv311). PyTorch 2.14.1+cpu. Torch installed via .venv311. "
    "Model chạy trên CPU (không cần GPU)."
))

add_para(doc, "2.5.2. Tkinter", level=3)
add_para(doc, (
    "Tkinter là GUI chuẩn của Python. ui.py dùng lớp IntentifyApp(tk.Tk) với các tab: "
    "Analyze (một câu), Batch (nhiều câu), History (lịch sử), Help (trợ giúp). "
    "Giao diện hỗ trợ ngôn ngữ tiếng Anh/Tiếng Việt."
))

add_para(doc, "2.5.3. CSV, JSON và quản lý cấu hình", level=3)
add_para(doc, (
    "Dữ liệu được lưu trong CSV (intents_8intent.csv, intents.csv, intents_enhanced.csv, intents_addition.csv). "
    "Mô hình lưu trọng số .pth, vocab.json cho PyTorch. "
    "Cấu hình môi trường nằm trong file .env (OLLAMA_HOST, OLLAMA_MODEL)."
))

doc.add_page_break()

# ════════════════════════════════════════════════════════════
# CHƯƠNG 3: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG
# ════════════════════════════════════════════════════════════
add_heading_styled(doc, "CHƯƠNG 3: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG", level=1)

# 3.1
add_heading_styled(doc, "3.1. Khảo sát yêu cầu hệ thống", level=2)
add_para(doc, "3.1.1. Yêu cầu chức năng", level=3)
add_para(doc, (
    "• Nhập câu tiếng Anh/Việt trong Analyze, nhận 1 intent + độ tin cậy + giải thích (cục bộ) "
    "• Phân loại hàng loạt via Batch, tải kết quả CSV."
    "• Xem lịch sử phân loại trong History (được lưu local history.json)."
    "• Hỗ trợ thay đổi ngôn ngữ đầu vào và ngôn ngữ kết quả (English/Tiếng Việt)."
    "• Xuất kết quả dưới dạng CSV."
    "• Giao diện trực quan, responsive, chạy trên Windows."
))

add_para(doc, "3.1.2. Yêu cầu phi chức năng", level=3)
add_para(doc, (
    "• Hiệu năng: phân loại nhanh với Ollama cục bộ; model nặng trên CPU."
    "• Tính bảo mật: không lưu thông tin cá nhân, API key trong code (dùng .env)."
    "• Khả năng mở rộng: thêm intent, thay đổi dataset, nâng cấu hình mô hình."
    "• Khả năng tái lập: seed random (42) để kết quả huấn luyện nhất quán."
))

# 3.2
add_heading_styled(doc, "3.2. Dữ liệu và các nhãn ý định", level=2)
add_para(doc, "3.2.1. Cấu trúc tập dữ liệu", level=3)
add_para(doc, (
    "Dataset gốc: data/dataset/intents.csv (39 câu, 3 intent)."
    "Intents enhanced: 3.383 câu (book_flight 1184, cancel_order 1078, check_weather 1121)."
    "Addition dataset: 1867 câu (book_hotel 483, get_directions 434, rent_car 483, travel_alert 467)."
    "Merged: data/dataset/intents_8intent.csv (4962 câu, 7 intent)."
    "Ví dụ mẫu: sentence, intent"
    "\"Book me a flight to Tokyo,book_flight\""
    "\"What is the cost to purchase a ticket to Cairo this afternoon,book_flight\""
    "\"I need to book a hotel near Da Nang,book_hotel\""
))

add_para(doc, "3.2.2. Các nhóm ý định được hỗ trợ", level=3)
add_para(doc, (
    "7 intent chính: book_flight, book_hotel, cancel_order, check_weather, get_directions, rent_car, travel_alert. "
    "Cũng có out_of_scope (ngoài phạm vi). Danh sách 8 intent được định nghĩa trong llm_client.py (INTENTS tuple)."
))

add_para(doc, "3.2.3. Tiền xử lý và chuẩn bị dữ liệu", level=3)
add_para(doc, (
    "• Chuyển sang chữ thường, bỏ newline, tách từ."
    "• Xây vocab với min_freq (train.py=1, train_enhanced.py=2)."
    "• Phân chia train/val: seed 42, validation_split 0.2 (20%)."
    "• Encode sentence thành token ID: tokens -> ids, padded/ truncated đến MAX_LEN=256."
    "• Tạo DataLoader với batch_size, shuffle=True cho train."
))

# 3.3
add_heading_styled(doc, "3.3. Kiến trúc tổng thể hệ thống", level=2)
add_para(doc, "3.3.1. Quy trình huấn luyện và đánh giá mô hình PyTorch", level=3)
add_para(doc, (
    "Quy trình train.py/train_enhanced.py:"
    "1. Đọc intents_8intent.csv."
    "2. build_vocab() -> vocab."
    "3. build_intent_maps() -> intent2idx."
    "4. make_loaders() -> train_loader, val_loader (shuffle, batch)."
    "5. Khởi tạo IntentClassifier(vocab_size, num_classes, embedding_dim=32)."
    "6. optimizer Adam + CrossEntropyLoss."
    "7. Loop epochs: train_one_epoch() / evaluate() -> train_loss, val_loss, val_acc."
    "8. Lưu state_dict, vocab, intents, intent2idx vào model/intent_classifier.pth + vocab.json."
    "9. Kết quả val accuracy ~97.48% (train_enhanced.py, 20 epochs)."
))

add_para(doc, "3.3.2. Quy trình phân loại bằng Ollama", level=3)
add_para(doc, (
    "Quy trình classify_intent() trong llm_client.py:"
    "1. load_dotenv() để lấy OLLAMA_HOST (default localhost:11434) và OLLAMA_MODEL (default qwen3:8b)."
    "2. Xây hệ thống prompt định nghĩa các intent và các quy tắc suy luận."
    "3. POST /api/chat vớiessages (system, user), format JSON (intent, confidence, reasoning), temperature=0."
    "4. Parse response JSON -> IntentPrediction (intent, confidence, reasoning)."
    "5. Validate intent trong INTENTS, confidence 0..1."
))

add_para(doc, "3.3.3. Quy trình xử lý văn bản hàng loạt", level=3)
add_para(doc, (
    "Trong ui.py, show_batch() -> _on_find_batch() đọc file txt/csv hoặc paste lines. "
    "Mỗi câu/paragraph được gửi đến classify_for_ui() (Ollama) trong một thread riêng.",
    "Sau khi hoàn thành, hiển thị trong Treeview với tính năng tải xuống CSV."
))

add_para(doc, "3.3.4. Sơ đồ luồng dữ liệu giữa giao diện và bộ phân loại", level=3)
add_para(doc, (
    "UI (ui.py) <-> classify_intent() (llm_client.py) <-> Ollama API (qwen3:8b)"
    "Training (train.py) <-> model/intent_classifier.pth (PyTorch checkpoint)"
    "Training (train.py) <-> model/vocab.json (Từ điển)"
    "UI <-> history.json (lưu lịch sử)"
    "UI -> model/intent_classifier.pth không được dùng trực tiếp; UI dùng Ollama."
    "Mô hình PyTorch dùng riêng cho train/test,eval."
))

doc.add_page_break()

# ════════════════════════════════════════════════════════════
# CHƯƠNG 4: THỬ NGHIỆM VÀ ĐÁNH GIÁ
# ════════════════════════════════════════════════════════════
add_heading_styled(doc, "CHƯƠNG 4: THỬ NGHIỆM VÀ ĐÁNH GIÁ", level=1)

# 4.1
add_heading_styled(doc, "4.1. Môi trường thử nghiệm", level=2)
add_para(doc, "Môi trường: Windows 10, Python 3.11 (.venv311), PyTorch 2.14.1+cpu, Tkinter, Ollama (qwen3:8b).")
add_para(doc, "Các file clean: train_enhanced.py, test.py, ui.py, llm_client.py, model.py, data/dataset.")

# 4.2
add_heading_styled(doc, "4.2. Thử nghiệm quy trình huấn luyện mô hình", level=2)
add_para(doc, "Câu lệnh: .venv311/Scripts/python.exe -X utf8 train_enhanced.py")
add_para(doc, (
    "Kết quả (tóm tắt):"
    "• Train: 4.962 câu (90% = 3.969 câu), Val: 20% = 993 câu."
    "• EPOCHS=20, BATCH_SIZE=32, LR=0.0005, EMBEDDING_DIM=32, MIN_FREQ=2."
    "• Best val accuracy: 97.48%."
    "• Output: model/intent_classifier.pth (1.0 MB), vocab.json (184 KB)."
    "• Thời gian huấn luyện: ~3-5 phút trên CPU."
))

# 4.3
add_heading_styled(doc, "4.3. Thử nghiệm đánh giá mô hình PyTorch", level=2)
add_para(doc, "Câu lệnh: .venv311/Scripts/python.exe -X utf8 test.py --full")
add_para(doc, (
    "Kết quả trên full dataset (4.962 câu):"
    "• Correct: 4.907 / 4.962"
    "• Incorrect: 55 / 4.962"
    "• Accuracy: 98.89%"
    "• Average loss: 0.1320"
    "Nhận xét: Kết quả cao (>98%) do các câu trong test có thể trùng/giống với train; không đo được "
    "performance trên câu hoàn toàn mới (kể cả câu từ các ngôn ngữ khác)."
    "Khi chỉ evaluation validation (20%): ~97.48% (từ báo cáo README)."
))

# 4.4
add_heading_styled(doc, "4.4. Thử nghiệm phân loại văn bản đơn bằng giao diện", level=2)
add_para(doc, "Câu lệnh: .venv311/Scripts/python.exe -X utf8 ui.py")
add_para(doc, (
    "Khi đi vào Analyze:"
    "• Nhập câu như \"Book me a flight from Hanoi to Tokyo\"."
    "• Chọn ngôn ngữ đầu vào/đầu ra."
    "• Click \"Find the intent\" -> UI gọi classify_for_ui() -> classify_intent() -> Ollama."
    "• Hiển thị: result_intent (name tiếng Anh/Việt), result_confidence (%), result_reasoning, result_source."
    "• Lưu vào history.json."
    "Lưu ý: UI hiện đang dùng Ollama, không dùng trực tiếp model.pt."
))

# 4.5
add_heading_styled(doc, "4.5. Thử nghiệm phân loại văn bản hàng loạt", level=2)
add_para(doc, "Câu lệnh: .venv311/Scripts/python.exe -X utf8 ui.py -> tab Batch")
add_para(doc, (
    "• Tải file .txt/.csv chứa nhiều câu, hoặc dán danh sách."
    "• Nhấn \"Find the intents\"."
    "• UI gửi từng câu đến Ollama, hiển thị kết quả trong DataGridView Treeview."
    "• Tóm tắt: N checked • N confident • N need review (out_of_scope hoặc confidence < 60%)."
    "• Tải xuống CSV."
    "Khuyến nghị: chia nhỏ batch (<100 câu) tránh timeout."
))

# 4.6
add_heading_styled(doc, "4.6. Thử nghiệm kết nối và phản hồi từ Ollama", level=2)
add_para(doc, "Câu lệnh: .venv311/Scripts/python.exe -c \"import llm_client\" (hoặc chạy llm_client.py)")
add_para(doc, (
    "Kiểm tra kết nối: Cần Ollama đang chạy, model đã pull: ollama pull qwen3:8b."
    "Kiểm tra lại: curl http://localhost:11434/api/version"
    "Thời gian phản hồi: 1-3 giây (tùy cấu hình máy)."
    "Định dạng phản hồi: JSON {intent, confidence, reasoning}."
    "Xử lý lỗi: ConnectionError (Ollama không chạy), Timeout (chờ nhiều hơn), Model 404, invalid schema."
))

# 4.7
add_heading_styled(doc, "4.7. Đánh giá kết quả", level=2)
add_para(doc, "4.7.1. Ưu điểm", level=3)
add_para(doc, (
    "• Accuracy cao (98.89% full, 97.48% val) - mô hình PyTorch học tốt dữ liệu."
    "• Quy trình train/test rõ ràng, dễ tái lập với seed 42."
    "• UI đơn giản, dễ dùng, hỗ trợ ngôn ngữ đa ngôn ngữ và lưu lịch sử."
    "• Batch analysis + CSV export giúp xử lý nhiều câu."
    "• Ollama hỗ trợ cục bộ, không cần API key, an toàn."
    "• Mô hình có kiến trúc mean+max pooling, tốt cho văn bản dài."
))

add_para(doc, "4.7.2. Hạn chế", level=3)
add_para(doc, (
    "• UI hiện chỉ dùng Ollama, không dùng PyTorch (giá trị model.pt chỉ cho train/test)."
    "• Ollama đòi hỏi phần cứng mạnh, RAM nhiều (qwen3:8b ~ 4-8GB)."
    "• Khi kết nối mạng/loail: timeout nếu Ollama down."
    "• Không hỗ trợ đa ngôn ngữ tận gốc (English/Việt chỉ hiển thị presentation layer)."
    "• Model dùng CPU limit trường hợp không có GPU."
    "• Lưu ý: dữ liệu test gốc có thể nhiễu, gây overfit (accuracy cao hơn thực tế)."
))

add_para(doc, "4.7.3. Các yếu tố ảnh hưởng đến kết quả", level=3)
add_para(doc, (
    "1. Kích thước dữ liệu: hơn nhiều câu mỗi intent -> chính xác hơn."
    "2. Chiều embedding (embedding_dim): 32 hiện tại."
    "3. Số epoch: 5 (train.py), 20 (train_enhanced.py)."
    "4. Learning rate: 0.0005-0.001."
    "5. Data quality: lỗi chính tả, nhiễu, ngắn/độ dài."
    "6. Seed: 42 - đảm bảo giống nhau."
))

# ── CHAPTER 5: KẾT LUẬN ──
add_heading_styled(doc, "CHƯƠNG 5: KẾT LUẬN", level=1)

add_heading_styled(doc, "5.1. Tổng kết", level=2)
add_para(doc, (
    "Dự án Intentify đã triển khai thành công một pipeline nhận diện ý định du lịch từ đầu đến cuối, "
    "bao gồm: chuẩn bị dữ liệu, xây dựng từ điển, huấn luyện mô hình PyTorch, đánh giá hiệu năng và phát triển "
    "giao diện Tkinter. Kết quả thực nghiệm cho thấy mô hình có khả năng phân loại ý định với độ chính xác "
    "cao trên tập kiểm tra (97.48% trên validation, 98.89% trên full dataset)."
))

add_para(doc, (
    "Quy trình huấn luyện sử dụng mô hình IntentClassifier với cấu trúc Embedding (embedding_dim=32), "
    "gộp trung bình và cực đại, và lớp Linear phân loại 7 intent. Tập dữ liệu 4.962 câu tiếng Anh thuộc "
    "7 nhóm ý định (book_flight, book_hotel, cancel_order, check_weather, get_directions, rent_car, travel_alert) "
    "được xây dựng từ dữ liệu gốc 39 câu qua quá trình mở rộng và tăng cường. Giao diện Tkinter cung cấp "
    "các chức năng phân loại một câu, phân loại hàng loạt, lưu lịch sử và hỗ trợ ngôn ngữ tiếng Anh/Tiếng Việt."
))

add_heading_styled(doc, "5.2. Kết quả đạt được", level=2)
add_para(doc, "Dự án đã đạt được những kết quả quan trọng sau:")
add_para(doc, "• Mô hình phân loại: Accuracy 97.48% trên tập validation và 98.89% trên full dataset, "
         "đạt yêu cầu của bài toán nhận diện ý định du lịch.")
add_para(doc, "• Quy trình huấn luyện: Xây dựng được pipeline hoàn chỉnh từ dữ liệu CSV → vocab → model → checkpoint "
         "với seed 42 đảm bảo tính lặp lại.")
add_para(doc, "• Giao diện người dùng: Tkinter hỗ trợ phân loại một câu, hàng loạt, lưu lịch sử và xuất CSV.")
add_para(doc, "• Tích hợp Ollama: Cung cấp khả năng phân loại nhanh qua mô hình ngôn ngữ lớn cục bộ "
         "(qwen3:8b) trong UI.")
add_para(doc, "• Dữ liệu mở rộng: Kết hợp 3 nguồn dữ liệu (gốc 39cau, enhanced 3.383cau, addition 1.867cau) "
         "thành tập chuẩn 4.962cau, 7 intent.")

add_heading_styled(doc, "5.3. Hạn chế", level=2)
add_para(doc, "Tuy có những kết quả tích cực, dự án vẫn còn một số hạn chế:")
add_para(doc, "• Giao diện UI hiện sử dụng Ollama thay vì trực tiếp mô hình PyTorch; model.pt chỉ dùng cho "
         "train/test Evaluation.")
add_para(doc, "• Ollama đòi hỏi phần cứng mạnh, RAM nhiều (qwen3:8b ~ 4–8GB).")
add_para(doc, "• Chỉ hỗ trợ ngôn ngữ hiển thị tiếng Anh/Tiếng Việt, không chiến lược đa ngôn ngữ sâu.")
add_para(doc, "• Dữ liệu test chứa nhiều câu gần giống với train, dẫn đến accuracy cao hơn thực tế.")
add_para(doc, "• Không hỗ trợ mô hình học sâu đa ngôn ngữ hoặc tích hợp API ngoài Ollama.")
add_para(doc, "• Mô hình sử dụng CPU giới hạn khi không có GPU hỗ trợ.")

add_heading_styled(doc, "5.4. Hướng phát triển tương lai", level=2)
add_para(doc, "Để hoàn thiện hơn, dự án có thể phát triển theo các hướng sau:")
add_para(doc, "• Tăng cường dữ liệu: Thêm nhiều bài mẫu hơn cho mỗi intent và thu thập dữ liệu thực tế.")
add_para(doc, "• Nâng cấp mô hình: Tăng embedding_dim, thử nghiệm kiến trúc Transformer hoặc PhoBERT cho tiếng Việt.")
add_para(doc, "• Hỗ trợ đa ngôn ngữ: Xây dựng pipeline tiếng Việt với chuẩn hóa từ điển riêng.")
add_para(doc, "• Tự động hóa pipeline: Tạo docker-compose, CI/CD (GitHub Actions) cho deploy tự động.")
add_para(doc, "• Tăng cường bảo mật: Lưu trữ credentials an toàn hơn, mã hóasensitive data.")
add_para(doc, "• Kiểm thử tự động: Viết unit test và integration test cho pipeline và UI.")
add_para(doc, "• Tối ưu hiệu năng: Sử dụng GPU nhanh hơn, batch inference cho UI.")

# Save
doc.save(OUTPUT_PATH)
print(f"Saved: {OUTPUT_PATH}")
print(f"Size: {os.path.getsize(OUTPUT_PATH)} bytes")
        "Dự án Intentify đã triển khai thành công một pipeline nhận diện ý định du lịch từ đầu đến cuối, "
        "bao gồm: chuẩn bị dữ liệu, xây dựng từ điển, huấn luyện mô hình PyTorch, đánh giá hiệu năng và phát triển "
        "giao diện Tkinter. Kết quả thực nghiệm cho thấy mô hình có khả năng phân loại ý định với độ chính xác "
        "cao trên tập kiểm tra (97.48% trên validation, 98.89% trên full dataset)."
    ))

    add_para(doc, (
        "Quy trình huấn luyện sử dụng mô hình IntentClassifier với cấu trúc Embedding (embedding_dim=32), "
        "gộp trung bình và cực đại, và lớp Linear phân loại 7 intent. Tập dữ liệu 4.962 câu tiếng Anh thuộc "
        "7 nhóm ý định (book_flight, book_hotel, cancel_order, check_weather, get_directions, rent_car, travel_alert) "
        "được xây dựng từ dữ liệu gốc 39 câu qua quá trình mở rộng và tăng cường. Giao diện Tkinter cung cấp "
        "các chức năng phân loại một câu, phân loại hàng loạt, lưu lịch sử và hỗ trợ ngôn ngữ tiếng Anh/Tiếng Việt."
    ))

    add_heading_styled(doc, "5.2. Kết quả đạt được", level=2)
    add_para(doc, "Dự án đã đạt được những kết quả quan trọng sau:")
    add_para(doc, "• Mô hình phân loại: Accuracy 97.48% trên tập validation và 98.89% trên full dataset, "
             "đạt yêu cầu của bài toán nhận diện ý định du lịch.")
    add_para(doc, "• Quy trình huấn luyện: Xây dựng được pipeline hoàn chỉnh từ dữ liệu CSV → vocab → model → checkpoint "
             "với seed 42 đảm bảo tính lặp lại.")
    add_para(doc, "• Giao diện người dùng: Tkinter hỗ trợ phân loại một câu, hàng loạt, lưu lịch sử và xuất CSV.")
    add_para(doc, "• Tích hợp Ollama: Cung cấp khả năng phân loại nhanh qua mô hình ngôn ngữ lớn cục bộ "
             "(qwen3:8b) trong UI.")
    add_para(doc, "• Dữ liệu mở rộng: Kết hợp 3 nguồn dữ liệu (gốc 39cau, enhanced 3.383cau, addition 1.867cau) "
             "thành tập chuẩn 4.962cau, 7 intent.")

    add_heading_styled(doc, "5.3. Hạn chế", level=2)
    add_para(doc, "Tuy có những kết quả tích cực, dự án vẫn còn một số hạn chế:")
    add_para(doc, "• Giao diện UI hiện sử dụng Ollama thay vì trực tiếp mô hình PyTorch; model.pt chỉ dùng cho "
             "train/test Evaluation.")
    add_para(doc, "• Ollama đòi hỏi phần cứng mạnh, RAM nhiều (qwen3:8b ~ 4–8GB).")
    add_para(doc, "• Chỉ hỗ trợ ngôn ngữ hiển thị tiếng Anh/Tiếng Việt, không chiến lược đa ngôn ngữ sâu.")
    add_para(doc, "• Dữ liệu test chứa nhiều câu gần giống với train, dẫn đến accuracy cao hơn thực tế.")
    add_para(doc, "• Không hỗ trợ mô hình học sâu đa ngôn ngữ hoặc tích hợp API ngoài Ollama.")
    add_para(doc, "• Mô hình sử dụng CPU giới hạn khi không có GPU hỗ trợ.")

    add_heading_styled(doc, "5.4. Hướng phát triển tương lai", level=2)
    add_para(doc, "Để hoàn thiện hơn, dự án có thể phát triển theo các hướng sau:")
    add_para(doc, "• Tăng cường dữ liệu: Thêm nhiều bài mẫu hơn cho mỗi intent và thu thập dữ liệu thực tế.")
    add_para(doc, "• Nâng cấp mô hình: Tăng embedding_dim, thử nghiệm kiến trúc Transformer hoặc PhoBERT cho tiếng Việt.")
    add_para(doc, "• Hỗ trợ đa ngôn ngữ: Xây dựng pipeline tiếng Việt với chuẩn hóa từ điển riêng.")
    add_para(doc, "• Tự động hóa pipeline: Tạo docker-compose, CI/CD (GitHub Actions) cho deploy tự động.")
    add_para(doc, "• Tăng cường bảo mật: Lưu trữ credentials an toàn hơn, mã hóasensitive data.")
    add_para(doc, "• Kiểm thử tự động: Viết unit test và integration test cho pipeline và UI.")
    add_para(doc, "• Tối ưu hiệu năng: Sử dụng GPU nhanh hơn, batch inference cho UI.")

    # Save
    doc.save(OUTPUT_PATH)
    print(f"Saved: {OUTPUT_PATH}")
    print(f"Size: {os.path.getsize(OUTPUT_PATH)} bytes")
