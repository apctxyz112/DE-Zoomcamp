---
prev_url: 08-dockerizing-ingestion.md
next_url: 10-sql-refresher.md
---
# 09 · Quản lý nhiều dịch vụ bằng Docker Compose

Mở [docker-compose.yaml](pipeline/docker-compose.yaml). Mục `services` khai báo PostgreSQL và pgAdmin. `environment` truyền cấu hình lúc khởi tạo. `ports` ánh xạ cổng máy chủ sang cổng container. `volumes` giữ state của ứng dụng. Compose tạo mạng mặc định để các dịch vụ gọi nhau theo tên.

~~~bash
docker compose config --quiet
docker compose up -d
docker compose ps
docker compose logs --tail=30 pgdatabase
~~~

Chạy các lệnh trên trong thư mục `pipeline`. Nếu các bài trước dùng `-p zoomcamp-m1`, dùng lại cùng tên project hoặc dừng project trước khi chạy project khác. Nếu mở pgAdmin và Airflow cùng lúc, kiểm tra trùng cổng host trước.

**Bài tập**

Chạy `docker compose stop pgadmin`, xác nhận PostgreSQL vẫn chạy, rồi khởi động lại `pgadmin`. Xem [Docker thực hành](../02-workflow-orchestration-airflow/docker-thuc-hanh.md) để hiểu thêm mạng, volume, log và biến môi trường.

[Tiếp theo: Kiểm tra dữ liệu bằng SQL](10-sql-refresher.md)
