# Từ Kafka qua Flink đến RustFS

**Đầu ra:** phát sự kiện taxi vào Kafka, đọc bằng Flink, kiểm tra checkpoint và thấy file JSON raw trong RustFS. [Spark ở Module 6](../06-batch/13-spark-rustfs.md) có thể đọc file đó để tạo Parquet. Các bài window và JDBC trong module dùng cùng broker để bạn so luồng xử lý sự kiện với luồng lưu file.

## 1. Chuẩn bị bucket và kết nối Docker

Chạy RustFS từ [Module 3](../03-data-warehouse-snowflake/README.md). Vào Console port 19001 và tạo bucket `nyc-taxi-lake` nếu ingestion chưa tạo. Flink job và task manager cùng lấy endpoint mặc định `http://host.docker.internal:19000`; Docker ánh xạ tên này về host gateway. Port 19000 phải publish trên **cùng Docker Engine**. Nếu bạn đổi cấu hình, truyền `FLINK_S3_ENDPOINT`, `S3_ACCESS_KEY` và `S3_SECRET_KEY` cho Compose của module streaming.

## 2. Chạy broker và gửi sự kiện

Từ thư mục `07-streaming/code`, dùng terminal của Docker host. Kafka dùng KRaft trong container; producer ngoài container dùng `localhost:9092`, còn Flink đọc từ `kafka:29092`.

```bash
docker compose up -d --build --remove-orphans
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --create --if-not-exists --topic rides --partitions 1 --replication-factor 1
uv sync
uv run python src/producers/producer.py
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --describe --topic rides
```

Nếu port host 9092 bận, đặt cùng giá trị mới cho `KAFKA_HOST_PORT` và đổi `KAFKA_BOOTSTRAP_SERVERS` cho Python, ví dụ `localhost:19092`. Trong Codespaces, chạy producer ngay tại terminal Codespace để dùng đúng listener broker quảng bá. Nếu broker đang khởi động, kiểm tra `docker compose logs --tail=50 kafka` rồi chạy lại lệnh topic.

## 3. Ghi raw JSON bằng Flink

```bash
docker compose exec jobmanager ./bin/flink run -d -py /opt/src/job/rustfs_sink.py -- --run-label lab-01
```

Job đọc topic từ offset sớm nhất và ghi vào `raw/stream/rides/lab-01/`. Thuộc tính epoch trong sự kiện dùng mili giây. Plugin S3 Hadoop xử lý upload multipart và filesystem sink đóng các part file theo rolling policy/checkpoint. Mở Flink UI port 8081 và xem task `RUNNING` cùng ít nhất một checkpoint thành công. Đợi trên 30 giây sau khi có sự kiện, refresh prefix trên Console RustFS và kiểm tra part file hoàn tất.

Để thử lại toàn bộ từ đầu, dùng run label mới. Với job phục hồi cần giữ offsets và trạng thái, khôi phục từ checkpoint/savepoint tương ứng. Output append-only có thể chứa lại cùng sự kiện nếu bạn submit mới với offset sớm nhất vào cùng prefix. Bài Spark dùng một prefix của một run, thay vì đọc tất cả các lần replay cùng lúc.

Dừng một job bằng `docker compose exec jobmanager ./bin/flink cancel <JOB_ID>`. Dừng stack bằng `docker compose down`. Named volume của Kafka giữ log sự kiện khi chỉ gỡ container; PostgreSQL JDBC của workshop là bước thực hành riêng.

[Kafka Docker](https://kafka.apache.org/41/getting-started/docker/) · [Flink FileSystem connector](https://nightlies.apache.org/flink/flink-docs-release-2.2/docs/connectors/table/filesystem/)

## Nghiệm thu một lần chạy

Ghi lại bốn bằng chứng cùng một run label: bản ghi mẫu của Kafka hoặc log producer, trạng thái checkpoint trong Flink, tên tệp đã hoàn tất trong RustFS và số dòng mà Spark đọc.

| Hiện tượng | Kiểm tra theo thứ tự |
| --- | --- |
| Producer gửi được nhưng UI không có job | Job đã được submit và JobManager đã nhận chưa? |
| Job chạy nhưng không thấy dữ liệu | Topic đã có dữ liệu chưa, listener nội bộ có đúng và offset ban đầu ở đâu? |
| RustFS báo lỗi xác thực | Kiểm tra endpoint, credential và quyền ghi bucket từ TaskManager |
| Có tệp nhưng dữ liệu tăng khi thử lại | So run label và chế độ đọc offset, tránh đọc đồng thời hai bản phát lại |

Nếu đích cuối là tổng doanh thu, dùng Spark đọc đúng prefix của một run và đối chiếu với sự kiện nguồn trước khi đưa vào Snowflake.
