---
prev_url: 06-getting-started-pipeline.md
next_url: 08-scheduling-and-backfills.md
---
# Bài 07: Local DB — Load Taxi Data to Postgres

## 1. Mục tiêu bài học
Trong bài này, bạn sẽ xây dựng một pipeline **ETL cục bộ** hoàn chỉnh để tải dữ liệu **Yellow Taxi** và **Green Taxi** của NYC TLC, giải nén, nạp vào **PostgreSQL (`ny-taxi-postgres`)** bằng kỹ thuật `COPY` tốc độ cao và hợp nhất dữ liệu chống trùng lặp (**Idempotency**) bằng `MERGE INTO`.

> [!NOTE]
> Dữ liệu chính thức trên trang [nyc.gov](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) hiện dùng định dạng Parquet, nhưng khóa học sử dụng các file **CSV nén (`.csv.gz`)** tại [DataTalksClub/nyc-tlc-data](https://github.com/DataTalksClub/nyc-tlc-data/releases) để người học dễ kiểm tra trực quan bằng pgAdmin, DBeaver hoặc trình soạn thảo văn bản.

## 2. Kiến trúc luồng xử lý

```mermaid
flowchart LR
  Params["Params:\ntaxi, year, month"] --> Extract["1. extract\nTải .csv.gz & giải nén"]
  Extract --> Stage["2. load_and_merge\nCOPY vào *_tripdata_staging"]
  Stage --> MD5["Tính unique_row_id (MD5)\nvà gắn filename"]
  MD5 --> Merge["MERGE INTO bảng chính\n(Chống trùng lặp)"]
  Merge --> Clean["3. cleanup\nXóa file CSV tạm"]
```

## 3. Phân tích kỹ thuật trong [`scripts/taxi_utils.py`](scripts/taxi_utils.py) & [`dags/dag_04_postgres_taxi.py`](dags/dag_04_postgres_taxi.py)

1. **Tại sao không dùng `INSERT INTO` từng dòng?**
   Khi dữ liệu lớn, gửi một lệnh cho từng dòng tạo nhiều round trip tới DB. Hàm `load_csv_to_postgres()` sử dụng `cur.copy_expert("COPY ... FROM STDIN WITH (FORMAT csv, HEADER true)", f)` — đẩy luồng file thẳng vào PostgreSQL theo một luồng ghi.
2. **Tại sao phải qua bảng Staging (`*_tripdata_staging`)?**
   - Bảng staging luôn được `TRUNCATE` sạch trước mỗi lần nạp.
   - Sau khi `COPY` dữ liệu thô từ CSV vào bảng staging, ta chạy câu lệnh `UPDATE` để sinh 2 cột bổ sung:
     - `filename`: Lưu tên file nguồn (ví dụ `green_tripdata_2020-01.csv`) để dễ truy vết hoặc xóa dữ liệu theo file.
     - `unique_row_id`: Băm `MD5` từ tổ hợp các cột (`VendorID`, `pickup_datetime`, `dropoff_datetime`, `PULocationID`, `DOLocationID`, `fare_amount`, `trip_distance`).
3. **Chạy lặp an toàn (idempotency) với `MERGE INTO`:**
   - Khi chạy lại cùng một file (ví dụ do retry hoặc chạy nhầm 2 lần), lệnh `MERGE INTO ... WHEN NOT MATCHED THEN INSERT` bỏ qua khóa `unique_row_id` đã tồn tại. Thử các run lần lượt khi dùng bảng staging chung.
   - Lưu ý: `MERGE INTO` là tính năng có từ **PostgreSQL 15+**, và container `postgres:16` của chúng ta hỗ trợ hoàn toàn.
4. **Dọn dẹp ổ cứng (`cleanup`)**:
   - Sau khi `MERGE` thành công, task `cleanup` xóa file `.csv` tạm trong `/opt/airflow/data/tmp/` để không làm đầy ổ đĩa Windows.

## 4. Thực hành & Kiểm tra kết quả

### Bước 1: Chạy DAG
1. Trong Airflow UI, Unpause DAG **`04_postgres_taxi`**.
2. Nhấn **Trigger DAG w/ config**, chọn thử:
   - `taxi`: `"green"`
   - `year`: `"2020"`
   - `month`: `"01"`
3. Theo dõi các task `extract` → `load_and_merge` → `cleanup` chuyển sang màu xanh (`success`).

### Bước 2: Kết nối pgAdmin hoặc DBeaver để kiểm tra
- **Nếu dùng pgAdmin (`http://localhost:8085`)**:
  1. Chuột phải **Servers → Register → Server...**
  2. Tab **General**: Name = `ny_taxi_local`.
  3. Tab **Connection**:
     - Host name/address: `ny-taxi-postgres` *(tên service trong Docker network)*
     - Port: `5432`
     - Maintenance database: `ny_taxi`
     - Username: `root` | Password: `root`
- **Nếu dùng DBeaver trên Windows**:
  - Host: `localhost` | Port: `5433` | Database: `ny_taxi` | User: `root` | Password: `root`.

Chạy câu SQL kiểm tra:
```sql
SELECT filename, COUNT(*) AS total_rows
FROM public.green_tripdata
GROUP BY filename
ORDER BY filename;
```
**Kết quả mong đợi:** có một dòng tổng hợp cho `green_tripdata_2020-01.csv`. Lưu số dòng lần đầu và dùng cùng truy vấn để kiểm tra sau lần chạy lại.

## Kiểm chứng ngay trong terminal

Nếu không dùng pgAdmin, mở `psql` trong container DB:

```bash
docker compose exec ny-taxi-postgres psql -U root -d ny_taxi
```

```sql
SELECT filename,
       COUNT(*) AS rows_loaded,
       COUNT(DISTINCT unique_row_id) AS distinct_keys
FROM public.green_tripdata
WHERE filename = 'green_tripdata_2020-01.csv'
GROUP BY filename;
```

Hoàn thành run đầu, ghi số dòng rồi trigger lần nữa với cùng Params. Khi kiểm tra trên một PostgreSQL 16 sạch, file Green tháng 01/2020 cho 447.625 dòng đích và 447.625 khóa khác nhau. Dữ liệu nguồn có thể được cập nhật, nên mốc chính là số dòng lần đầu của bạn. Trong log task nạp, `Merged 0 rows` diễn ra sau khi đã nạp lại staging. Số dòng bảng chính giữ nguyên. `\q` thoát psql.

**Đọc ranh giới transaction:** COPY đọc cột theo thứ tự. Thứ tự cột trong schema phải khớp header CSV. File nằm ở scheduler nên `COPY FROM STDIN` đọc qua kết nối thay vì yêu cầu máy DB thấy đường dẫn CSV. `TRUNCATE` staging, COPY, tính khóa và MERGE nằm trong một transaction. File tạm mỗi lần tải có thư mục riêng. Nếu task nạp chưa xanh, file có thể vẫn còn để phục vụ retry. Công thức MD5 là khóa học tập từ các thuộc tính chuyến đi. Hai chuyến độc lập có thể trùng bộ thuộc tính, nên khóa này cần được đánh giá trước khi dùng cho dữ liệu thật. Staging loại các dòng trùng khóa của nguồn trước khi merge.

<!-- nav:start -->
[← Trước: Getting Started Pipeline](06-getting-started-pipeline.md) · [Tiếp theo: Local DB: Learn Scheduling and Backfills →](08-scheduling-and-backfills.md)
<!-- nav:end -->
