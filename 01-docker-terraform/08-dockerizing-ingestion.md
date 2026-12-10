---
prev_url: 07-pgadmin.md
next_url: 09-docker-compose.md
---
# 08 · Chạy script nạp bên trong container

Dùng image ở bài 03 để kiểm tra pipeline có thể chạy với toàn bộ phụ thuộc nằm trong container. Từ thư mục pipeline, đặt tên project Compose là `zoomcamp-m1` để biết chính xác tên mạng:

~~~bash
docker compose -p zoomcamp-m1 up -d pgdatabase
docker build -t zoomcamp-taxi:local .
docker run --rm --network zoomcamp-m1_default zoomcamp-taxi:local --pg-host pgdatabase --year 2021 --month 1 --target-table yellow_taxi_data
docker compose -p zoomcamp-m1 exec pgdatabase psql -U root -d ny_taxi -c 'SELECT COUNT(*) FROM yellow_taxi_data;'
~~~

Nếu bạn đang chạy một stack khác của Module 1 trên cùng cổng 5432, hãy dừng stack đó hoặc dùng đúng project đang có. Tham số `--network` đặt container nạp vào mạng của PostgreSQL. Trong container nạp, `localhost` trỏ về chính container nạp.

**Tự kiểm tra**

Xem `docker network inspect zoomcamp-m1_default` và thử giải thích tại sao tên `pgdatabase` vẫn dùng được khi địa chỉ IP container đổi.

[Tiếp theo: Đọc cấu hình Compose](09-docker-compose.md)
