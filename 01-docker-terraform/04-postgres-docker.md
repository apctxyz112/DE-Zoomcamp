---
prev_url: 03-dockerizing-pipeline.md
next_url: 05-data-ingestion.md
---
# 04 · Chạy PostgreSQL bằng Docker

**Mục tiêu**

Tạo cơ sở dữ liệu, kết nối bằng SQL và biết dữ liệu được lưu ở đâu.

Từ `01-docker-terraform/pipeline`, chạy:

~~~bash
docker compose up -d pgdatabase
docker compose ps
docker compose exec pgdatabase pg_isready -U root -d ny_taxi
docker compose exec pgdatabase psql -U root -d ny_taxi -c 'SELECT current_database(), version();'
~~~

`pgdatabase` là tên dịch vụ trong mạng Compose. PostgreSQL nghe ở 5432 trong container. Từ chương trình chạy trên máy chủ Docker, dùng `localhost:5432`. Từ container cùng mạng, dùng `pgdatabase:5432`. Compose dùng một named volume để giữ dữ liệu sau khi container được tạo lại.

Khi cổng 5432 của máy chủ bận, đổi cổng bên trái của ánh xạ, ví dụ `15432:5432`, rồi cập nhật cổng trong chương trình chạy bên ngoài. Kết nối trong mạng Compose vẫn dùng 5432. Nếu PostgreSQL khởi tạo chậm, xem `docker compose logs pgdatabase` và thử lại `pg_isready`.

[Tiếp theo: Tìm hiểu dữ liệu nguồn](05-data-ingestion.md)
