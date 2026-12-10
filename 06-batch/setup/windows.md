# Chuẩn bị Spark khi dùng Windows

Với VS Code kết nối Codespaces, cài Java và Python trong terminal từ xa theo [hướng dẫn Linux](linux.md). Trình duyệt Windows mở Spark UI thông qua tab **Ports**. Nếu học local, lựa chọn thuận tiện là WSL2 và terminal Linux có quyền chạy Docker.

Trước khi đọc RustFS, xác nhận endpoint từ terminal Spark. Khi Docker Engine và Spark ở môi trường khác nhau, `localhost` có thể trỏ tới máy khác. Hãy kiểm tra cổng host đã publish theo [bài Spark với RustFS](../13-spark-rustfs.md).
