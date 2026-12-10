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
   Một file CSV NYC Taxi có từ 100.000 đến hơn 7.000.000 dòng. Nếu dùng `INSERT` từng dòng sẽ mất hàng giờ. Thay vào đó, hàm `load_csv_to_postgres()` sử dụng `cur.copy_expert("COPY ... FROM STDIN WITH (FORMAT csv, HEADER true)", f)` — đẩy luồng file thẳng vào PostgreSQL chỉ trong vài giây.
2. **Tại sao phải qua bảng Staging (`*_tripdata_staging`)?**
   - Bảng staging luôn được `TRUNCATE` sạch trước mỗi lần nạp.
   - Sau khi `COPY` dữ liệu thô từ CSV vào bảng staging, ta chạy câu lệnh `UPDATE` để sinh 2 cột bổ sung:
     - `filename`: Lưu tên file nguồn (ví dụ `green_tripdata_2020-01.csv`) để dễ truy vết hoặc xóa dữ liệu theo file.
     - `unique_row_id`: Băm `MD5` từ tổ hợp các cột (`VendorID`, `pickup_datetime`, `dropoff_datetime`, `PULocationID`, `DOLocationID`, `fare_amount`, `trip_distance`).
3. **Đảm bảo tính bất biến (Idempotency) với `MERGE INTO`:**
   - Khi chạy lại cùng một file (ví dụ do retry hoặc chạy nhầm 2 lần), lệnh `MERGE INTO ... WHEN NOT MATCHED THEN INSERT` đảm bảo **không bao giờ chèn trùng dòng đã tồn tại** dựa trên `unique_row_id`.
   - Lưu ý: `MERGE INTO` là tính năng có từ **PostgreSQL 15+**, và container `postgres:16` của chúng ta hỗ trợ hoàn toàn.
4. **Dọn dẹp ổ cứng (`cleanup`)**:
   - Sau khi `MERGE` thành công, task `cleanup` xóa file `.csv` tạm trong `/opt/airflow/data/tmp/` để không làm đầy ổ đĩa Windows.

## 4. Thực hành & Kiểm tra kết quả

### Bước 1: Chạy DAG
1. Trên Airflow UI (`http://localhost:8080`), Unpause DAG **`04_postgres_taxi`**.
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
**Kết quả mong đợi:** `green_tripdata_2020-01.csv` với khoảng ~447.770 dòng. Nếu bạn chạy lại DAG với đúng tham số trên một lần nữa, số dòng trong bảng chính vẫn giữ nguyên không bị nhân đôi!

<!-- nav:start -->
[← Trước: Getting Started Pipeline](06-getting-started-pipeline.md) · [Tiếp theo: Local DB: Learn Scheduling and Backfills →](08-scheduling-and-backfills.md)
<!-- nav:end -->
