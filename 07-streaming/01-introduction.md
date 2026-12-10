---
video_url: https://www.youtube.com/watch?v=YDUgFeHQzJU
video_duration_seconds: 5553
prev_url: ../06-batch/16-spark-output-snowflake.md
next_url: 02-kafka.md
---
# 01 · Làm quen với xử lý luồng bằng Kafka và Flink

Ứng dụng phát sinh sự kiện theo thời gian, ví dụ mỗi chuyến taxi đã hoàn thành. Producer đưa mỗi sự kiện vào Kafka. Consumer có thể đọc để kiểm tra. Flink biến đổi và tổng hợp sự kiện; PostgreSQL dùng cho lab kiểm chứng và RustFS giữ bản raw để xử lý lại.

Bạn sẽ chạy theo thứ tự: mở broker, gửi vài sự kiện, xem một consumer đọc được dữ liệu, chạy Flink, rồi kiểm chứng bằng SQL hoặc tệp. Hãy tạo topic riêng cho bài học và ghi nhớ lần phát lại có thể tái tạo cùng dữ liệu.

**Chuẩn bị**

Docker, Docker Compose, `uv` và một trình khách SQL. Mã thực hành nằm trong [code](code/). Nếu dùng Codespaces, chạy producer trong terminal từ xa và mở giao diện Flink ở cổng 8081 từ tab **Ports**.

[Tiếp theo: Khởi động Apache Kafka](02-kafka.md)
