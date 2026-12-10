---
prev_url: 05-data-ingestion.md
next_url: 07-pgadmin.md
---
# 06 · Tạo và chạy script nạp dữ liệu

[Script Python](pipeline/ingest_data.py) nhận năm, tháng, địa chỉ PostgreSQL và tên bảng qua Click. Nó xây URL nguồn, đọc CSV theo lô, tạo bảng bằng lô đầu và ghi nối các lô tiếp theo. Vì lần chạy mới thay bảng đích, dành tên bảng này cho bài thực hành.

~~~bash
cd 01-docker-terraform/pipeline
docker compose up -d pgdatabase
uv sync --locked
uv run python ingest_data.py --year 2021 --month 1 --chunksize 100000 --target-table yellow_taxi_data
docker compose exec pgdatabase psql -U root -d ny_taxi -c 'SELECT COUNT(*) FROM yellow_taxi_data;'
~~~

Nếu URL báo 404, kiểm tra lại năm, tháng và tệp trên GitHub Releases. Nếu báo connection refused, kiểm tra cổng, `pg_isready` và vị trí terminal. Nếu cỡ lô quá lớn, giảm `--chunksize`.

**Tự kiểm tra**

Ghi lại số dòng rồi nạp lại cùng tháng vào một bảng khác. So sánh số dòng giữa hai bảng. Module Airflow sẽ dùng `MERGE` để minh họa cách chạy lại mà giữ được dữ liệu của những tháng đã nạp.

[Tiếp theo: Quan sát bảng bằng pgAdmin](07-pgadmin.md)

## Chẩn đoán lần nạp chậm hoặc dở dang

- Nếu tải nguồn chậm, thử trước một yêu cầu chỉ đọc mẫu như bài 05. Một yêu cầu HTTP thành công chưa xác nhận DB đã nhận dữ liệu.
- Nếu đã thấy thanh tiến độ nhưng số dòng thấp, kiểm tra SQL và log terminal. Script thực hành ghi từng lô, vì vậy lỗi giữa chừng có thể để lại bảng mới chỉ có một phần dữ liệu.
- Nếu một lô dùng quá nhiều bộ nhớ, giảm `--chunksize` và chạy lại toàn bộ lab với cùng bảng học tập. Ghi lại số dòng trước/sau.

**Mở rộng:** Thử nạp tháng khác vào bảng riêng rồi dùng `UNION ALL` để xem số dòng theo từng tháng. Đừng dùng script này để thay bảng đang phục vụ báo cáo, vì nó chưa kiểm tra đủ dữ liệu trước khi thay bảng đích.
