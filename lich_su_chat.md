# Lịch sử làm việc với dự án Intentify

Cập nhật gần nhất: 17/11/2026

## Mục tiêu dự án

- Xây dựng ứng dụng Python/PyTorch phân loại intent du lịch, có giao diện Tkinter.
- Hoàn thiện mô hình, huấn luyện và kiểm tra trước khi nối thêm OpenAI API.
- Dùng một CSV hợp nhất làm dữ liệu chuẩn cho pipeline hiện tại.

## Các quyết định đã thống nhất

- CSV chuẩn: `data/dataset/intents_8intent.csv`.
- CSV này có 5.250 câu thuộc 7 intent: `book_flight`, `book_hotel`, `cancel_order`, `check_weather`, `get_directions`, `rent_car`, `travel_alert`. Tên file ghi “8intent” nhưng dữ liệu thực tế có 7 intent.
- `train.py`, `train_enhanced.py` và `test.py` đọc CSV chuẩn. Huấn luyện, đánh giá và giao diện dùng checkpoint `model/intent_classifier.pth`.
- `ui.py` hiện dự đoán bằng mô hình PyTorch cục bộ. `llm_client.py` là mô-đun OpenAI riêng, chưa được gọi từ giao diện. Không lưu API key trong lịch sử này.

## Kiểm tra và sửa lỗi đã thực hiện

- Sửa `test.py` để đọc CSV có UTF-8 BOM; nếu không, header `sentence` bị đọc sai.
- Sửa lỗi đánh chỉ số kết quả giữa các batch trong phần đánh giá và đặt model lên đúng thiết bị.
- Sửa `train_all.py` để các tiến trình Python con chạy UTF-8 trên Windows, dừng nếu test lỗi và báo lỗi nếu UI không khởi động.
- Sửa `ui.py`: giữ nút phân tích một câu ở trạng thái bận đến khi nhận kết quả; sửa tên cột khi xuất CSV batch; bỏ hàm `_show_single_result` bị định nghĩa trùng.
- Đánh giá mô hình: 1.042/1.050 câu validation đúng (99,24%), 8 câu sai, loss trung bình 0,0806.
- Kiểm tra cú pháp các file Python thành công. Kiểm tra nạp checkpoint, dự đoán mẫu và xuất CSV batch thành công khi bỏ qua việc tạo cửa sổ Tk.
- Chạy pipeline `train_all.py`: huấn luyện và đánh giá thành công; bước giao diện thất bại trong môi trường kiểm tra vì Python không tìm thấy Tcl/Tk `init.tcl`. Cần cài/sửa Python 3.11 có thành phần Tcl/Tk để mở cửa sổ thật.

## Dọn dữ liệu

- Đã xóa `data/dataset/example.csv` vì chỉ còn được nhắc trong hướng dẫn cũ.
- Đã xóa `data/dataset/intents_augmented.csv` vì pipeline train/test không sử dụng; `generate_augmented_data.py` có thể tạo lại nếu cần.
- Giữ `intents.csv`, `intents_enhanced.csv` và `intents_addition.csv` làm dữ liệu nguồn/tra cứu. Pipeline hiện tại chỉ dùng `intents_8intent.csv`.
- Không sửa nội dung CSV chuẩn.

## Lệnh chạy pipeline

Từ thư mục gốc dự án trong PowerShell:

```powershell
.\.venv311\Scripts\python.exe -X utf8 train_all.py
```

Lệnh sẽ huấn luyện lại mô hình, đánh giá validation, sau đó mở UI. Hiện bước UI cần môi trường Tcl/Tk hoạt động.
