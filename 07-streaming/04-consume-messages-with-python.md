---
prev_url: 03-produce-messages-to-kafka.md
next_url: 05-save-events-to-postgresql.md
---
# 04 · Đọc và giải mã sự kiện Kafka bằng Python

Consumer đọc byte từ Kafka, giải mã JSON rồi ánh xạ trở lại đối tượng chuyến taxi. Trong `07-streaming/code`:

~~~bash
uv run python src/consumers/consumer.py
~~~

[Mã consumer](code/src/consumers/consumer.py) dùng group `rides-console`. Mỗi consumer group theo dõi offset riêng. Nếu đã đọc xong, lần mở lại với cùng group thường chờ bản ghi mới. `earliest` chỉ được dùng khi group chưa có offset hợp lệ; nó không tự đặt lại lịch sử đã cam kết.

**Bài tập**

Mở consumer trước khi chạy producer. Ghi nhận thời điểm sự kiện xuất hiện và so giờ đọc với timestamp trong payload. Dùng Ctrl+C để thoát. Nếu consumer đứng chờ, kiểm tra topic, listener và offset của group trước khi kết luận producer lỗi.

[Tiếp theo: Ghi sự kiện vào PostgreSQL](05-save-events-to-postgresql.md)
