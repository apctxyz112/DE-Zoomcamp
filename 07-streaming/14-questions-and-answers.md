---
prev_url: 13-cleanup.md
---
# 14 · Câu hỏi tự kiểm tra Kafka và Flink

**Vì sao consumer không nhận sự kiện cũ?** Kiểm tra group và offset đã cam kết, topic, tên listener và thời điểm producer chạy.

**Có dữ liệu Kafka nhưng PostgreSQL chưa xuất hiện kết quả tổng hợp?** Kiểm tra job đã chạy, bảng JDBC tồn tại, watermark đã vượt cuối cửa sổ và log TaskManager có báo lỗi hay không.

**Checkpoint và savepoint khác nhau thế nào?** Checkpoint phục vụ khôi phục tự động. Savepoint thường dùng có chủ đích khi dừng hoặc chuyển job giữa môi trường. Cần giữ được tệp state và cấu hình tương thích.

**RustFS có thể xuất hiện dữ liệu trùng khi chạy lại không?** Có, khi submit một job mới với offset sớm nhất và ghi thêm vào cùng prefix. Dùng prefix khác cho lần thử độc lập, hoặc xác định khóa và quy tắc loại trùng khi xử lý tiếp.

**Bài tổng kết**

Ghi một prefix raw qua [Kafka, Flink và RustFS](kafka-flink-rustfs.md), chọn hai sự kiện để đối chứng, rồi dùng Spark chuyển dữ liệu mẫu thành Parquet.
