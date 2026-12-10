---
prev_url: 10-setup-minio-and-snowflake.md
next_url: 12-schedule-and-backfill-full-dataset.md
---
# Bài 11: ELT Workflow — Load Taxi Data to Snowflake

## 1. Luồng dữ liệu thực tế (Data Flow)

Trong bài này, chúng ta chạy DAG [`dags/dag_08_minio_snowflake_taxi.py`](dags/dag_08_minio_snowflake_taxi.py) để thực hiện luồng ELT hoàn chỉnh:

```mermaid
flowchart LR
  A["1. extract\nTải .csv.gz & giải nén"] --> B["2. upload_to_minio\nLưu vào s3://nyc-taxi-raw/..."]
  B --> C["3. cleanup_local_csv\nXóa file CSV tạm"]
  B --> D["4. load_to_snowflake\nMinIO -> PUT -> COPY INTO -> MERGE"]
```

## 2. Chi tiết 5 bước bên trong `load_minio_object_to_snowflake()`

Hàm `load_minio_object_to_snowflake()` trong [`scripts/taxi_utils.py`](scripts/taxi_utils.py) thực hiện chính xác quy trình chuẩn của Snowflake:

1. **Lấy file từ Data Lake (MinIO)**:
   Tải file CSV từ bucket `nyc-taxi-raw` vào một thư mục tạm (`tempfile.TemporaryDirectory()`), thư mục này tự động xóa sạch sau khi chạy xong.
2. **Đẩy lên Snowflake Internal Stage (`PUT`)**:
   ```sql
   PUT 'file:///tmp/.../green_tripdata_2020-01.csv'
   @NYC_TAXI_DB.RAW.NYC_TAXI_INTERNAL_STAGE/green/2020/01
   AUTO_COMPRESS=TRUE OVERWRITE=TRUE;
   ```
   `AUTO_COMPRESS=TRUE` giúp tự động nén gzip trước khi truyền qua mạng Internet lên Snowflake, có thể giảm dung lượng truyền.
3. **Nạp vào bảng tạm theo tháng (`COPY INTO`)**:
   Tạo/ghi đè bảng `RAW.GREEN_TRIPDATA_2020_01` và dùng `COPY INTO` đọc file `.csv.gz` từ Internal Stage vào bảng.
4. **Tạo khóa định danh duy nhất (`MD5`)**:
   Cập nhật `unique_row_id = MD5(...)` và `filename` trên bảng tháng.
5. **Hợp nhất vào bảng chính (`MERGE INTO`)**:
   Chèn các dòng chưa tồn tại từ bảng tháng vào `RAW.GREEN_TRIPDATA` (hoặc `RAW.YELLOW_TRIPDATA`). Khi chạy lại tuần tự với cùng file, khóa đã tồn tại được bỏ qua.

## 3. Thực hành & Kiểm tra kết quả

1. Trên Airflow UI, Unpause DAG **`08_minio_snowflake_taxi`**.
2. Chạy thử 2 lần với cấu hình:
   - Lần 1: `taxi="green"`, `year="2020"`, `month="01"`
   - Lần 2: `taxi="yellow"`, `year="2020"`, `month="01"`
3. **Kiểm tra trên MinIO Console** (`http://localhost:9001`):
   Vào bucket `nyc-taxi-raw` → bạn sẽ thấy cấu trúc thư mục `green/2020/green_tripdata_2020-01.csv` và `yellow/2020/yellow_tripdata_2020-01.csv`.
4. **Kiểm tra trên Snowflake Snowsight**:
   ```sql
   SELECT filename, COUNT(*) AS total_rows
   FROM NYC_TAXI_DB.RAW.GREEN_TRIPDATA
   GROUP BY filename;

   SELECT filename, COUNT(*) AS total_rows
   FROM NYC_TAXI_DB.RAW.YELLOW_TRIPDATA
   GROUP BY filename;
   ```

## Đối chiếu dữ liệu qua bốn điểm

Ở RustFS, xem key và kích thước object. Trong Snowflake worksheet, dùng cùng role với Airflow và thay tên theo `.env` nếu đã đổi:

```sql
LIST @NYC_TAXI_DB.RAW.NYC_TAXI_INTERNAL_STAGE/green/2020/01;

SELECT COUNT(*) AS stage_rows, COUNT(DISTINCT unique_row_id) AS stage_keys
FROM NYC_TAXI_DB.RAW.GREEN_TRIPDATA_2020_01;

SELECT COUNT(*) AS raw_rows, COUNT(DISTINCT unique_row_id) AS raw_keys
FROM NYC_TAXI_DB.RAW.GREEN_TRIPDATA
WHERE filename = 'green_tripdata_2020-01.csv';
```

Log `load_to_snowflake` cho biết bước gặp lỗi là tải object, PUT, COPY hay MERGE. COPY ánh xạ cột CSV theo vị trí `$1`, `$2`, … và dừng khi lỗi nạp. Nếu `stage_rows` lớn hơn `stage_keys`, nguồn có khóa lặp và MERGE dùng một dòng đại diện cho mỗi khóa. So kết quả RAW sau khi chạy lại cùng file. Key object giữ nguyên và số dòng RAW kỳ vọng không tăng. Thử Green trước rồi mới chạy Yellow vì Yellow thường lớn hơn.

**Tự kiểm tra:** Vì sao task cleanup xóa được CSV ở scheduler trong lúc task Snowflake vẫn chạy? Task Snowflake nhận object key qua XCom và tải bản riêng từ S3. File trong Snowflake Internal Stage và file S3 là hai bản ở hai hệ thống.

<!-- nav:start -->
[← Trước: Setup RustFS and Snowflake](10-setup-minio-and-snowflake.md) · [Tiếp theo: ELT Workflow: Schedule, Backfill & dbt →](12-schedule-and-backfill-full-dataset.md)
<!-- nav:end -->
