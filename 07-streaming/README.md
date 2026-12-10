# Module 07 · Xử lý luồng với Kafka, Flink và RustFS

**[Bắt đầu với tài liệu tự học](tu-hoc.md).** Đọc theo thứ tự, làm bài thực hành và đối chiếu với phần nghiệm thu. Mục lục bên dưới dùng để tra cứu từng bài.

**Kết quả**

chạy Kafka và Flink, đọc các bản ghi taxi, quan sát offset và watermark, sau đó lưu một tập sự kiện vào RustFS. Các bài PostgreSQL dùng để kiểm chứng luồng trực tiếp và cửa sổ thời gian.

## Danh sách bài học

1. [Làm quen với xử lý luồng bằng Kafka và Flink](01-introduction.md)
2. [Apache Kafka trên Docker](02-kafka.md)
3. [Gửi sự kiện taxi vào Kafka bằng Python](03-produce-messages-to-kafka.md)
4. [Đọc và giải mã sự kiện Kafka bằng Python](04-consume-messages-with-python.md)
5. [Ghi sự kiện Kafka vào PostgreSQL](05-save-events-to-postgresql.md)
6. [Flink xử lý điều gì trên luồng dữ liệu?](06-why-flink.md)
7. [Build image và chạy JobManager, TaskManager](07-the-flink-image-and-services.md)
8. [Chuyển tiếp sự kiện từ Kafka qua Flink đến PostgreSQL](08-the-pass-through-flink-job.md)
9. [Hiểu offset và lựa chọn điểm bắt đầu](09-offsets-earliest-vs-latest.md)
10. [Đếm chuyến theo cửa sổ thời gian cố định](10-aggregation-with-tumbling-windows.md)
11. [Sự kiện đến trễ, watermark và upsert](11-late-events-and-upserts.md)
12. [Chọn loại cửa sổ cho bài toán](12-understanding-window-types.md)
13. [Dừng job và dọn tài nguyên streaming](13-cleanup.md)
14. [Câu hỏi tự kiểm tra Kafka và Flink](14-questions-and-answers.md)
15. [Từ Kafka qua Flink đến RustFS](kafka-flink-rustfs.md)

## Cách học

Từ [thư mục code](code/), dùng Docker Compose để mở Kafka và Flink. Chạy producer trong terminal cùng máy chủ Docker để dùng đúng listener. Khi tập ghi RustFS, mở Module 3 và kiểm tra endpoint từ container Flink.

**Bài thực hành cuối:** Lưu một prefix raw theo run label, chọn hai sự kiện đối chứng, rồi đọc dữ liệu bằng Spark. Lưu topic, job ID, checkpoint và prefix để truy lại kết quả.

[Hướng dẫn dự án cuối khóa](../projects/huong-dan-du-an.md)
