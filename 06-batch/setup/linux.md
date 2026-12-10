# Chuẩn bị Spark trên Linux và Codespaces

Cài Java 17 bằng trình quản lý gói của hệ thống. Kiểm tra `java -version` trong terminal. Từ thư mục `06-batch`, tạo môi trường `uv venv --python 3.11`, cài `uv pip install pyspark==3.5.3` và kích hoạt bằng `source .venv/bin/activate`.

Chạy phép thử trong [bài cài Spark](../03-installing-spark.md). Nếu dùng Codespaces, UI Spark nằm ở môi trường từ xa. Mở cổng từ tab **Ports** khi SparkSession còn chạy. Khi đọc RustFS, kiểm tra cổng 19000 của Module 3 từ chính terminal đang chạy Spark.
