# Chuẩn bị Spark trên macOS

Cài JDK 17 phù hợp kiến trúc máy, rồi kiểm tra `java -version`. Nếu có nhiều bản Java, dùng `/usr/libexec/java_home -v 17` để xác định đường dẫn và đặt `JAVA_HOME` trong shell đang chạy Spark.

Cài PySpark trong môi trường riêng theo [bài cài Spark](../03-installing-spark.md). Kiểm tra bằng phép đếm DataFrame nhỏ trước khi chạy notebook hoặc đọc tệp từ RustFS. Nếu Java chạy được trong terminal nhưng notebook lỗi, kiểm tra kernel và môi trường của tiến trình notebook.
