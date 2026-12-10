---
prev_url: 09-offsets-earliest-vs-latest.md
next_url: 11-late-events-and-upserts.md
---
# 10 · Đếm chuyến theo cửa sổ thời gian cố định

Cửa sổ tumbling chia thời gian thành các khoảng không chồng lấn. Lab dùng một giờ, nhóm thêm theo điểm đón và ghi vào PostgreSQL. Khóa đích phục vụ upsert gồm `window_start` và `PULocationID`.

~~~sql
CREATE TABLE IF NOT EXISTS processed_events_aggregated (
    window_start TIMESTAMP,
    PULocationID INTEGER,
    num_trips BIGINT,
    total_revenue DOUBLE PRECISION,
    PRIMARY KEY (window_start, PULocationID)
);
~~~

Sau khi tạo bảng, chạy trong `07-streaming/code`:

~~~bash
docker compose exec jobmanager ./bin/flink run -d -py /opt/src/job/aggregation_job.py
~~~

[Job tổng hợp](code/src/job/aggregation_job.py) chuyển epoch sang timestamp, khai báo watermark và dùng `TUMBLE`. Khi dữ liệu không tiến đủ xa để watermark vượt cuối cửa sổ, PostgreSQL có thể chưa thấy kết quả. Kiểm tra timestamp của nguồn và tiến độ trước khi nghĩ sink lỗi.

**Bài tập**

Xem tổng số chuyến theo một giờ và từng điểm đón. Ghi rõ giờ UTC hay giờ nghiệp vụ khi đối chứng.

[Tiếp theo: Sự kiện đến trễ](11-late-events-and-upserts.md)
