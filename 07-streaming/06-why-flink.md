---
prev_url: 05-save-events-to-postgresql.md
next_url: 07-the-flink-image-and-services.md
---
# 06 · Flink xử lý điều gì trên luồng dữ liệu?

Một consumer Python là điểm bắt đầu hữu ích để xem sự kiện hoặc ghi xuống DB. Flink hỗ trợ xử lý nhiều partition, quản lý state, tổng hợp theo cửa sổ thời gian và lưu checkpoint để phục hồi từ trạng thái đã ghi.

| Khái niệm | Ví dụ |
| --- | --- |
| State | Số chuyến của từng khu trong một cửa sổ đang mở |
| Event time | Thời điểm chuyến đi từ payload |
| Watermark | Mốc hệ thống dùng để biết mức tiến triển của event time |
| Checkpoint | Ảnh chụp trạng thái và tiến độ nguồn dùng khi khôi phục |
| Sink | Nơi nhận kết quả, ví dụ PostgreSQL hoặc RustFS |

Checkpoint không tự bảo đảm hiệu ứng ghi đúng một lần ở mọi đích. Kết quả phụ thuộc connector, cách lưu state và cách đích ghi hoặc cam kết.

**Bài tập**

Giả sử chuyến ghi nhận lúc 10:03 nhưng đến hệ thống lúc 10:10. Giải thích vì sao phân nhóm theo giờ xử lý có thể sai câu hỏi nghiệp vụ.

[Tiếp theo: Image và dịch vụ Flink](07-the-flink-image-and-services.md)
