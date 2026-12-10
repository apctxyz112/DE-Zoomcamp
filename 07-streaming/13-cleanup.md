---
prev_url: 12-understanding-window-types.md
next_url: 14-questions-and-answers.md
---
# 13 · Dừng job và dọn tài nguyên streaming

Dừng producer bằng Ctrl+C. Trước khi tắt container, xem job nào còn chạy:

~~~bash
docker compose exec jobmanager ./bin/flink list
docker compose exec jobmanager ./bin/flink cancel JOB_ID
docker compose down
~~~

Thay `JOB_ID` bằng mã job thật. Chạy các lệnh trong `07-streaming/code`. `down` giữ named volume Kafka. Nếu xóa volume, topic và log sự kiện trong volume đó mất. Tệp RustFS thuộc stack Module 3 nên còn ở đó theo vòng đời volume của Module 3. PostgreSQL của bài streaming hiện không khai báo named volume riêng, vì vậy hãy xuất dữ liệu cần giữ trước khi chạy `down`.

**Kiểm tra**

Lưu job ID, topic, prefix raw và truy vấn đối chứng trước khi dọn.

[Tiếp theo: Tự kiểm tra](14-questions-and-answers.md)
