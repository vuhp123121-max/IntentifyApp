#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add Chapter 5 (Conclusion) to the existing report_intify.docx."""

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_DIR / "docs" / "reports" / "report_intify.docx"

doc = Document(OUTPUT_PATH)


def add_heading_styled(doc, text, level=1):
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


def add_para(doc, text, bold=False, size=11, space_after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = 'Calibri'
    p.paragraph_format.space_after = Pt(space_after)
    return p


# ── Add page break before Chapter 5 ──
doc.add_page_break()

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

# ── Save ──
doc.save(OUTPUT_PATH)
print(f"Updated: {OUTPUT_PATH}")
print(f"Size: {len(open(OUTPUT_PATH, 'rb').read())} bytes")
