---
prev_url: 06-why-flink.md
next_url: 08-the-pass-through-flink-job.md
---
# 07 · Build image và chạy JobManager, TaskManager

Từ `07-streaming/code`:

~~~bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs --tail=50 jobmanager taskmanager
~~~

[Dockerfile.flink](code/Dockerfile.flink) bổ sung Python, PyFlink và connector. File [Compose](code/docker-compose.yml) chạy Kafka, JobManager, TaskManager và PostgreSQL. JobManager nhận và điều phối job; TaskManager cung cấp slot để chạy task. Container Flink đọc Kafka qua `kafka:29092`.

Mở Flink UI ở 8081 và xem TaskManager đã đăng ký chưa. Nếu job đứng chờ, kiểm tra slot còn trống. Nếu build lỗi khi lấy JAR, đọc lệnh tải thất bại trước khi thay phiên bản connector. Khi thực hành ghi RustFS, đọc thêm [cấu hình S3 Hadoop](kafka-flink-rustfs.md).

[Tiếp theo: Chạy job chuyển tiếp](08-the-pass-through-flink-job.md)
