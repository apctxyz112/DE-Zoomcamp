---
video_url: https://www.youtube.com/watch?v=hqUbB9c8sKg
video_duration_seconds: 856
prev_url: 02-introduction-to-spark.md
next_url: 04-first-look-at-spark.md
---
# 03 · Cài Spark và chạy phép thử đầu tiên

Dùng Java 17 và một môi trường Python riêng. Trong terminal Codespaces hoặc WSL, từ `06-batch`:

~~~bash
java -version
uv venv --python 3.11
uv pip install pyspark==3.5.3
source .venv/bin/activate
python -c "from pyspark.sql import SparkSession; s=SparkSession.builder.master('local[2]').getOrCreate(); print(s.version, s.range(5).count()); s.stop()"
~~~

Kết quả cần có Spark `3.5.3` và số dòng `5`. Nếu lỗi Java gateway, kiểm tra `java -version` và Java mà terminal đang dùng. Nếu IDE báo thiếu `pyspark`, trỏ interpreter về `.venv`. Khi có notebook, chọn đúng kernel của môi trường này.

Phiên bản Hadoop trong bộ PySpark dùng cho bài RustFS là 3.3.4. [Bài S3A](13-spark-rustfs.md) cài connector cùng phiên bản.

[Cài trên Linux](setup/linux.md) · [macOS](setup/macos.md) · [Windows](setup/windows.md) · [Tiếp theo: Chạy DataFrame đầu tiên](04-first-look-at-spark.md)
