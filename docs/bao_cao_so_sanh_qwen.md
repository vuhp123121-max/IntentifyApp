# Báo cáo mô hình Qwen và kết quả đánh giá Intentify

**Ngày đánh giá:** 30/12/2026  
**Model hiện tại:** qwen3:1.7b qua Ollama  
**Dataset chính của UI:** data/dataset/intents_8intent.csv

## 1. Cấu hình hiện tại

Ứng dụng đang đặt INTENT_BACKEND=tfidf. TF-IDF + Logistic Regression là bộ phân loại chính; Ollama/Qwen được gọi để rà soát các câu được arbiter chọn. Arbiter giữ dự đoán TF-IDF khi model này có confidence từ 0,70 trở lên và Qwen bất đồng. Khi TF-IDF dưới ngưỡng, kết quả Qwen hợp lệ có thể được dùng làm kết quả cuối.

Cấu hình model mặc định là qwen3:1.7b trong .env và ollama_client.py. Trọng số Ollama trên máy có kích thước khoảng 1,4 GB. Các model cũ được cài trên máy gồm qwen3:4b (khoảng 2,5 GB) và qwen3:8b (khoảng 5,2 GB).

Khi ngôn ngữ đầu ra là tiếng Việt, phần giải thích do Qwen tạo được gửi qua một yêu cầu Ollama thứ hai để dịch sát nghĩa. Nếu bước dịch thất bại, ứng dụng dùng lời giải thích tiếng Việt ngắn theo intent. Các thời gian benchmark dưới đây được đo trước khi thêm bước dịch nên chưa bao gồm độ trễ của yêu cầu thứ hai.

## 2. So sánh kích thước Qwen trên cùng tập test

Benchmark này chạy cùng prompt cũ, cùng 100 câu cân bằng lấy từ intent_expansion_splits.csv, split=test: 20 câu cho mỗi trong 5 intent có trong split đó. Thời gian là trung bình một lần gọi model tuần tự trên máy local.

| Model | Accuracy | Macro-F1 | Thời gian trung bình/câu | Kích thước tải local |
| --- | ---: | ---: | ---: | ---: |
| qwen3:4b | 95,00% | 95,75% | 2,63 giây | 2,5 GB |
| qwen3:1.7b | 87,00% | 87,98% | 1,62 giây | 1,4 GB |

Trên phép so sánh này, 1.7B nhanh hơn khoảng 38%, nhưng accuracy giảm 8 điểm phần trăm và Macro-F1 giảm 7,77 điểm phần trăm so với 4B. Đây là benchmark của prompt cũ trên 5 intent; không phải kết quả trên dataset chính 12 intent của UI.

qwen3:8b đã có trong Ollama nhưng chưa được chạy trên cùng tập test, nên báo cáo không gán accuracy hoặc Macro-F1 cho model này.

## 3. Đánh giá trên dataset chính của UI

File chính có **29.962 câu và 12 intent**. File không chứa cột split. Các script TF-IDF của dự án tạo split phân tầng 80/20 với random_state=42, tương ứng **23.969 câu train** và **5.993 câu validation**.

### 3.1 TF-IDF + Logistic Regression

Model lưu tại model/intent_tfidf.joblib được đánh giá theo validation split trên:

| Tập đánh giá | Số câu | Accuracy | Macro-F1 |
| --- | ---: | ---: | ---: |
| Toàn bộ validation split | 5.993 | 99,87% | 0,9954 |
| Mẫu cân bằng số 2, 20 câu mỗi intent | 240 | 100,00% | 1,0000 |
| Mẫu cân bằng mới số 3, 20 câu mỗi intent | 240 | 99,17% | 0,9917 |

### 3.2 Qwen3 1.7B gọi trực tiếp

Hai phiên bản prompt được so trên cùng mẫu cân bằng số 2 gồm 240 câu từ validation split, đủ 12 intent:

| Prompt | Accuracy | Macro-F1 | Thời gian trung bình/câu |
| --- | ---: | ---: | ---: |
| Prompt trước khi mở rộng theo các lỗi 12 intent | 82,92% | 0,8159 | 1,41 giây |
| Prompt mở rộng phân biệt 12 intent | 87,50% | 0,8706 | 2,40 giây |

Prompt mới tăng accuracy 4,58 điểm phần trăm và Macro-F1 5,47 điểm phần trăm trên mẫu này; thời gian trung bình tăng khoảng 70%. Do prompt được chỉnh sau khi xem lỗi trên chính mẫu số 2, đây là kết quả phát triển, không phải phép đo mù độc lập.

### 3.3 Pipeline UI sau khi chỉnh arbiter

Trước khi chỉnh arbiter, kết quả Qwen được phép ghi đè mọi dự đoán TF-IDF được route, kể cả khi TF-IDF có confidence cao. Arbiter mới vẫn gọi Qwen cho các câu được route, nhưng giữ nhãn TF-IDF nếu confidence từ 0,70 trở lên và hai model bất đồng.

| Luồng UI | Tập | Accuracy | Macro-F1 | Thời gian trung bình/câu | Lượt Qwen được dùng |
| --- | --- | ---: | ---: | ---: | ---: |
| Arbiter trước chỉnh | Mẫu số 2, 240 câu | 92,50% | 0,9243 | 0,77 giây | Có route |
| Arbiter có confidence guard | Mẫu số 2, 240 câu | 99,58% | 0,9958 | 0,78 giây | 105/240 |
| Arbiter có confidence guard | Mẫu mới số 3, 240 câu | 97,50% | 0,9749 | 0,85 giây | 118/240 |

Mẫu số 3 không trùng hai mẫu trước và được dùng để kiểm tra pipeline sau khi cập nhật. Trên mẫu này, TF-IDF riêng đạt 99,17%; pipeline UI đạt 97,50% vì một số dự đoán confidence thấp được thay bằng kết quả Qwen không chính xác.

## 4. Cách đọc kết quả và giới hạn

- Accuracy và Macro-F1 được tính từ nhãn intent thực tế, không phải confidence do Qwen tự báo.
- Điểm TF-IDF rất cao đến từ split ngẫu nhiên của dataset dự án. Không phát hiện câu trùng chính xác sau chuẩn hóa giữa phần train và validation, nhưng các câu được tạo theo template vẫn có thể gần nhau.
- Benchmark Qwen đủ 12 intent dùng mẫu cân bằng 240 câu, không phải toàn bộ 5.993 câu validation. Việc chấm trực tiếp Qwen trên toàn bộ validation sẽ mất nhiều thời gian hơn đáng kể.
- Bộ gold 480 câu tự nhiên từng dùng trên Kaggle chưa có trong thư mục local hiện tại. Muốn xác nhận chất lượng ngoài các câu trong dataset chính, cần chạy lại gói Kaggle với bộ gold đó.
- Các số liệu qwen3:4b và qwen3:1.7b chỉ đối chiếu cùng nhau trên benchmark 100 câu/5 intent ở mục 2. Không dùng số liệu này để kết luận model nào tốt hơn trên đủ 12 intent.
- Các thời gian trong báo cáo chưa bao gồm lượt Ollama thứ hai dùng để dịch reasoning sang tiếng Việt. Cần đo lại latency end-to-end nếu báo cáo yêu cầu thời gian của cấu hình dịch mới.

## 5. Tệp đã cập nhật

- Prompt Ollama: llm_client.py
- Quy tắc giữ dự đoán TF-IDF có confidence cao: arbiter.py
- Cấu hình model: .env, ollama_client.py
- Gói dùng để upload Kaggle: kaggle_upload/project_clean.zip
