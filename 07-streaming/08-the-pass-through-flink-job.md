---
prev_url: 07-the-flink-image-and-services.md
next_url: 09-offsets-earliest-vs-latest.md
---
# 08 · Chuyển tiếp sự kiện từ Kafka qua Flink đến PostgreSQL

Chạy broker, Flink và PostgreSQL. Tạo bảng `processed_events` như [bài 05](05-save-events-to-postgresql.md) trước khi gửi job. Nếu bạn muốn đếm riêng kết quả Flink, dùng bảng lab sạch hoặc ghi số dòng trước bài thử.

~~~bash
docker compose exec jobmanager ./bin/flink run -d -py /opt/src/job/pass_through_job.py
docker compose exec postgres psql -U postgres -d postgres -c 'SELECT COUNT(*) FROM processed_events;'
~~~

[Job mẫu](code/src/job/pass_through_job.py) dùng connector Kafka để đọc JSON, chuẩn hóa thời điểm và gửi bản ghi qua JDBC. Trong Flink UI, mở job và kiểm tra các bước Source, Calc và Sink. Nếu nguồn có dữ liệu nhưng đích chưa tăng, xem log TaskManager, database và bảng.

**Tự kiểm tra**

So một timestamp trong PostgreSQL với timestamp epoch từ Kafka. Giải thích sự khác nhau giữa chuyển tiếp dữ liệu và tổng hợp theo cửa sổ.

[Tiếp theo: Offset và chế độ đọc](09-offsets-earliest-vs-latest.md)
