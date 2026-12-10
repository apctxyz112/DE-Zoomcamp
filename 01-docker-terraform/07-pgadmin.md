---
prev_url: 06-ingestion-script.md
next_url: 08-dockerizing-ingestion.md
---
# 07 · Quản lý PostgreSQL với pgAdmin

Từ thư mục pipeline, chạy `docker compose up -d pgdatabase pgadmin`. Mở pgAdmin ở cổng 8085 của máy chạy Docker, hoặc mở cổng tương ứng từ tab **Ports** của Codespaces. Dùng tài khoản lab `admin@admin.com` và mật khẩu `root`.

Trong pgAdmin, chọn **Register → Server** và điền hostname `pgdatabase`, port `5432`, database `ny_taxi`, username/password `root`. pgAdmin chạy trong container nên dùng tên dịch vụ của PostgreSQL. Nếu bạn dùng một trình khách SQL chạy trực tiếp trên cùng máy chủ Docker, dùng `localhost` và cổng host tương ứng.

Mở **Query Tool**, chạy `SELECT current_database();`. Sau khi nạp dữ liệu, chạy `SELECT * FROM yellow_taxi_data LIMIT 5;`. Nếu danh sách bảng chưa hiện, xác nhận đúng database, schema `public` và refresh cây đối tượng.

[Tiếp theo: Nạp từ container](08-dockerizing-ingestion.md)
