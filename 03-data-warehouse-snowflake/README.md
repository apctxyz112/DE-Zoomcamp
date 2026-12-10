# Module 03: Data Warehouse (RustFS + Airflow + dlt + Snowflake + FastAPI ML)

Bạn sẽ tải NYC Yellow Taxi 2024, kiểm tra dữ liệu Parquet trong RustFS và nạp một tháng vào Snowflake để đọc Query Profile. Python tải và chuẩn hóa dữ liệu, dlt ghi manifest kiểm toán và Airflow điều phối từng bước. Phần nâng cao huấn luyện hồi quy dự đoán tip và phục vụ kết quả qua FastAPI.

---

## 1. Cấu trúc thư mục

```text
03-data-warehouse-snowflake/
├── .env.example                 # Biến môi trường RustFS, Airflow, Snowflake (không hardcode credentials)
├── docker-compose.yml           # Airflow (Webserver, Scheduler, Postgres) + RustFS + FastAPI ML
├── Dockerfile                   # Custom Airflow image cài sẵn dlt, minio, snowflake-connector, duckdb, sklearn
├── requirements.txt
├── dags/
│   ├── dag_01_ingest_yellow_2024_minio.py
│   ├── dag_02_minio_to_snowflake_warehouse.py
│   └── dag_03_train_tip_model.py
├── scripts/
│   ├── config.py                # Đọc cấu hình từ .env
│   ├── ingest_dlt_minio.py      # Download Parquet -> Bronze -> Upload RustFS (raw/bronze/parquet) + dlt manifest
│   ├── load_snowflake.py        # PUT lên Snowflake Stage -> COPY INTO STAGING -> CORE -> DATA_WAREHOUSE
│   └── local_verify.py          # Kiểm tra kết quả homework local bằng DuckDB
├── sql/
│   ├── 01_snowflake_setup.sql   # Tạo Warehouse, Database, STAGING/CORE/DATA_WAREHOUSE, Stage
│   ├── 02_snowflake_warehouse_demo.sql  # Tương đương big_query.sql (Stage, Non-clustered vs Clustered, Pruning)
│   └── 03_snowflake_hw.sql      # Tương đương big_query_hw.sql & câu hỏi homework 2024
├── ml/
│   ├── train_tip_model.py       # Tương đương big_query_ml.sql (LinearRegression + Ridge tuning)
│   └── serve_model.py           # FastAPI /health & /predict (thay TF Serving)
└── tests/
    └── test_pipeline.py
```

---

## 2. Đường đi của một file Parquet

1. NYC TLC cung cấp file theo tháng. Python quản lý việc tải và dlt ghi manifest với tên file và thời điểm ingest.
2. RustFS giữ file dưới các prefix `raw/`, `bronze/` và `parquet/` trong bucket `nyc-taxi-lake`.
3. Task tải object từ RustFS, dùng `PUT` để ghi lên Snowflake Internal Stage rồi `COPY INTO` bảng STAGING.
4. So sánh bảng CORE với bảng có clustering trong DATA_WAREHOUSE bằng Query Profile. Đối chiếu cùng dữ liệu và điều kiện lọc.
5. Spark ở [Module 6](../06-batch/13-spark-rustfs.md) dùng prefix Parquet của module này. [Module 4](../04-analytics-engineering/snowflake-power-bi.md) có thực hành dbt và BI trên các bảng RAW của Module 2.

## 3. Cách chạy

### Bước 1: Cấu hình biến môi trường
```bash
cd 03-data-warehouse-snowflake
cp .env.example .env
# Điền account, user, role và thông tin xác thực. Đặt TAXI_MONTHS=01 để chạy thử.
```
Để dùng key pair trong Airflow, đặt key PEM trong `secrets/`, dùng `SNOWFLAKE_PRIVATE_KEY_PATH=/opt/airflow/secrets/snowflake_key.p8` và cấu hình passphrase nếu cần. Nếu gọi script từ terminal host, dùng đường dẫn host tới cùng file. Xem [cách đăng ký public key](../02-workflow-orchestration-airflow/10-setup-minio-and-snowflake.md#xác-thực-cho-scheduler).

Các cổng host mặc định là 18080, 19000 và 19001. Trong Compose, task dùng `rustfs:9000`. Trong terminal host, Python đọc `S3_ENDPOINT=localhost:19000`. Khi dùng Codespaces, mở UI và Console từ tab **Ports**.

RustFS dùng volume riêng `rustfs_data`. Nếu từng lưu dữ liệu trên volume MinIO của module này, nhập lại object qua giao thức S3 hoặc chạy lại ingestion. Hai server có định dạng dữ liệu nội bộ riêng.

### Bước 2: Chạy bằng Docker Compose (Airflow + RustFS)
```bash
docker compose config --quiet
docker compose up -d --build --remove-orphans
```
- **Airflow UI**: http://localhost:18080 (`airflow` / `airflow`)
- **RustFS Console**: http://localhost:19001 (`minioadmin` / `minioadmin`)

Trong Airflow UI, bật và trigger lần lượt 3 DAG:
1. `01_ingest_yellow_2024_minio` — tải các tháng được đặt trong `TAXI_MONTHS` vào RustFS (`raw/`, `bronze/`, `parquet/`).
2. `02_minio_to_snowflake_warehouse` — đẩy Parquet từ RustFS lên Snowflake (`STAGING` → `CORE` → `DATA_WAREHOUSE`).
3. `03_train_tip_model` — train `tip_model.joblib`.

Để bật FastAPI ML Serving:
```bash
docker compose --profile ml up -d ml-api
# Test API: http://localhost:8501/health
```

### Bước 3: Chạy nhanh bằng Python CLI (không cần Docker)
```bash
# 1. Tải mẫu 1 tháng (01/2024) local + dlt audit (thêm --skip-minio nếu chưa bật RustFS)
python -m scripts.ingest_dlt_minio --dataset yellow --year 2024 --months 01 --skip-minio

# 2. Kiểm tra số liệu homework local bằng DuckDB
python -m scripts.local_verify

# 3. Load lên Snowflake (yêu cầu đã bật RustFS và điền .env)
python -m scripts.load_snowflake --dataset yellow --year 2024

# 4. Train model ML
python -m ml.train_tip_model --source local
```

---

## 4. Cách kiểm tra kết quả tương đương Homework gốc

1. **Chạy SQL đối chứng trên Snowflake**: Mở Snowflake Worksheet và chạy lần lượt [sql/01_snowflake_setup.sql](sql/01_snowflake_setup.sql), [sql/02_snowflake_warehouse_demo.sql](sql/02_snowflake_warehouse_demo.sql), và [sql/03_snowflake_hw.sql](sql/03_snowflake_hw.sql).
2. **So sánh kết quả với BigQuery Homework (Yellow Taxi 2024-01..06)**:
   - Tổng số dòng (`SELECT COUNT(*)`): **20,332,093** dòng (khi chạy đủ 6 tháng `01..06`).
   - `COUNT(DISTINCT PULocationID)`: khớp giữa query trên `@TAXI_STAGE` và bảng `CORE.yellow_tripdata_2024_non_clustered`.
   - Số chuyến có `fare_amount = 0`: **8,333** dòng (đủ 6 tháng).
   - Hiệu quả pruning: so sánh `PARTITIONS_SCANNED` và `BYTES_SCANNED` trong `QUERY_HISTORY` giữa `CORE.yellow_tripdata_2024_non_clustered` và `DATA_WAREHOUSE.yellow_tripdata_2024_clustered`.
3. **Chạy test tự động**:
   ```bash
   pytest -v tests/test_pipeline.py
   ```
