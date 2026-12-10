---
video_url: https://www.youtube.com/watch?v=HXBwSlXo5IA
video_duration_seconds: 929
prev_url: 13-spark-rustfs.md
next_url: 16-spark-output-snowflake.md
---
# 14 · Chạy thử Spark với master và worker local

Bài [Spark với RustFS](13-spark-rustfs.md) dùng `local[2]` để chạy trong một tiến trình driver. Để quan sát dịch vụ master và worker riêng, dùng bản Spark standalone đã tải theo hướng dẫn nền tảng. Trong terminal Linux:

~~~bash
"$SPARK_HOME/sbin/start-master.sh"
"$SPARK_HOME/sbin/start-worker.sh" spark://localhost:7077
"$SPARK_HOME/bin/spark-submit" --master spark://localhost:7077 --version
~~~

Lấy URL master từ UI hoặc log nếu hostname công bố khác `localhost`. Chỉ dùng địa chỉ có thể phân giải từ worker. Mở UI master để xác nhận worker đã đăng ký, rồi submit [script Spark](code/06_spark_sql.py) với tham số nguồn và đầu ra trong môi trường của mình. Kiểm tra mỗi worker đọc được cùng đường dẫn; khi nhiều máy, dùng kho đối tượng hoặc filesystem dùng chung.

Khi học xong, dùng `stop-worker.sh` và `stop-master.sh` trong `$SPARK_HOME/sbin`.

[Tiếp theo: Nạp kết quả Spark vào Snowflake](16-spark-output-snowflake.md)
