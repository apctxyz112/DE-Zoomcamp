---
prev_url: 09-etl-vs-elt.md
next_url: 11-load-taxi-data-to-snowflake.md
---
# Bài 10: Setup MinIO and Snowflake

Bài học này thay thế hoàn toàn bước cài đặt GCP (`06_gcp_kv.yaml`, `07_gcp_setup.yaml`) bằng việc cấu hình **MinIO** và **Snowflake** thông qua biến môi trường `.env` và 2 DAG kiểm tra/khởi tạo.

## Bước 1: Kiểm tra MinIO (đã chạy sẵn trong Docker)
1. Truy cập MinIO Console tại [http://localhost:9001](http://localhost:9001).
2. Đăng nhập với tài khoản mặc định trong `.env`: `minioadmin` / `minioadmin`.
3. Hiện tại chưa cần tạo bucket bằng tay — DAG `07_minio_snowflake_setup` sẽ tự động tạo bucket `nyc-taxi-raw` bằng code.

## Bước 2: Tạo tài khoản Snowflake Free Trial (30 ngày, không cần thẻ)
1. Truy cập [https://signup.snowflake.com/](https://signup.snowflake.com/).
2. Điền họ tên, email, chọn:
   - **Snowflake Edition**: `Standard`
   - **Cloud Provider**: `AWS` (hoặc GCP/Azure), Region gần Việt Nam như `Asia Pacific (Singapore) - ap-southeast-1`.
3. Kiểm tra email và bấm link kích hoạt để tạo `Username` và `Password`.
4. Đăng nhập vào **Snowsight** (giao diện Web của Snowflake), nhìn xuống **góc dưới bên trái** (biểu tượng tài khoản) → chọn **Account → View account details** để lấy **Account Identifier** (dạng `orgname-accountname` hoặc `xy12345.ap-southeast-1`).

## Bước 3: Cấu hình `.env` (Không hardcode mật khẩu vào code!)

Mở file `.env` trong thư mục `02-workflow-orchestration-airflow` và điền thông tin Snowflake của bạn:

```ini
# --- MinIO ---
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin
MINIO_ENDPOINT=minio:9000
MINIO_BUCKET=nyc-taxi-raw
MINIO_SECURE=false

# --- Snowflake ---
SNOWFLAKE_ACCOUNT=your_account_identifier
SNOWFLAKE_USER=your_snowflake_user
SNOWFLAKE_PASSWORD=your_snowflake_password
SNOWFLAKE_ROLE=ACCOUNTADMIN
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=NYC_TAXI_DB
SNOWFLAKE_SCHEMA=RAW
SNOWFLAKE_DBT_SCHEMA=ANALYTICS
SNOWFLAKE_STAGE=NYC_TAXI_INTERNAL_STAGE
```

Sau đó, chạy lại lệnh sau để các container Airflow nạp biến môi trường mới:
```powershell
docker compose up -d
```

## Bước 4: Chạy DAG kiểm tra kết nối & khởi tạo tài nguyên

1. **Chạy DAG `06_env_and_connections_check`** ([`dags/dag_06_env_and_connections_check.py`](dags/dag_06_env_and_connections_check.py)):
   - Kiểm tra các biến môi trường đã được thiết lập chưa.
   - Chạy song song 2 task `test_minio_connection` và `test_snowflake_connection`.
   - Nếu cả 2 task đều xanh → kết nối từ Airflow tới MinIO và Snowflake đã thông suốt!
2. **Chạy DAG `07_minio_snowflake_setup`** ([`dags/dag_07_minio_snowflake_setup.py`](dags/dag_07_minio_snowflake_setup.py)):
   - `setup_minio`: Tạo bucket `nyc-taxi-raw` trên MinIO nếu chưa có.
   - `setup_snowflake`: Tự động chạy SQL trên Snowflake để tạo:
     - Database `NYC_TAXI_DB`
     - Schema `RAW` (chứa dữ liệu thô nạp từ MinIO) và Schema `ANALYTICS` (chứa các bảng dbt)
     - Named Internal Stage `NYC_TAXI_INTERNAL_STAGE` với định dạng CSV (`SKIP_HEADER = 1`, xử lý `NULL`).

<!-- nav:start -->
[← Trước: ETL vs ELT](09-etl-vs-elt.md) · [Tiếp theo: ELT Workflow: Load Taxi Data to Snowflake →](11-load-taxi-data-to-snowflake.md)
<!-- nav:end -->
