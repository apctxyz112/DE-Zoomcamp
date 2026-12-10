---
prev_url: 02-kafka.md
next_url: 04-consume-messages-with-python.md
---
# 03 · Gửi sự kiện taxi vào Kafka bằng Python

Producer tải dữ liệu mẫu, chọn các cột thời gian, vị trí, khoảng cách, số tiền, chuyển từng chuyến sang JSON và gửi vào topic `rides`. Phần thời gian dùng epoch mili giây để Flink chuyển đổi thành event time.

Từ `07-streaming/code`, khởi động broker và tạo topic theo [bài Kafka](02-kafka.md), sau đó:

~~~bash
uv sync
uv run python src/producers/producer.py
~~~

[Mã producer](code/src/producers/producer.py) cấu hình serializer. Nếu terminal nằm trên cùng máy chủ Docker với broker, dùng mặc định `localhost:9092`. Khi đổi cổng host, cập nhật `KAFKA_BOOTSTRAP_SERVERS`. Gửi xong cần `flush()` để chờ các bản ghi đã đưa vào bộ đệm.

**Kiểm tra**

Chạy [consumer ở bài 04](04-consume-messages-with-python.md), chọn một bản ghi rồi đối chiếu mã địa điểm, số tiền và timestamp. Để phân biệt lần nạp dữ liệu mới với việc phát lại mẫu, ghi lại số lần chạy producer.
