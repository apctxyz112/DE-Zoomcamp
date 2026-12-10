---
prev_url: 04-consume-messages-with-python.md
next_url: 06-why-flink.md
---
# 05 · Ghi sự kiện Kafka vào PostgreSQL

Từ `07-streaming/code`, nếu chạy riêng bài này, khởi động `docker compose up -d kafka postgres`. Nếu đã chạy [môi trường chung](../README.md#bắt-đầu-trên-windows-hoặc-codespaces), broker và PostgreSQL đã sẵn sàng. Tạo bảng bằng `docker compose exec postgres psql -U postgres -d postgres`:

~~~sql
CREATE TABLE IF NOT EXISTS processed_events (
    PULocationID INTEGER,
    DOLocationID INTEGER,
    trip_distance DOUBLE PRECISION,
    total_amount DOUBLE PRECISION,
    pickup_datetime TIMESTAMP
);
~~~

Với môi trường chung, chạy `docker compose exec client python src/consumers/consumer_postgres.py`. Nếu chạy riêng từ terminal, dùng `uv run python src/consumers/consumer_postgres.py`. [Consumer ghi DB](code/src/consumers/consumer_postgres.py) có group riêng nên không phụ thuộc offset của consumer hiển thị. Dùng `SELECT COUNT(*) FROM processed_events;` để xác nhận dữ liệu đến.

Luồng mẫu chèn thêm bản ghi. Nếu phát lại nguồn, số dòng có thể tăng. Muốn ghi an toàn khi retry, định nghĩa khóa sự kiện, ghi idempotent và xem xét thời điểm cam kết offset so với transaction đích.

[Tiếp theo: Vì sao dùng Flink?](06-why-flink.md)
