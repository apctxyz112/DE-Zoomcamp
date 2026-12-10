# Module 03: Data Warehouse (MinIO + Airflow + dlt + Snowflake + FastAPI ML)

Phiên bản chuyển đổi của [03-data-warehouse](../03-data-warehouse/) giữ nguyên **mục tiêu học** và **logic nghiệp vụ homework** (NYC Yellow Taxi 2024-01..06 & mô hình dự đoán `tip_amount`), thay thế stack GCP bằng:

- **Ingestion**: Python + `dlt` (audit manifest)
- **Data Lake**: **MinIO** tổ chức theo 3 lớp `raw/` → `bronze/` → `parquet/`
- **Orchestration**: **Apache Airflow** (`LocalExecutor` qua `docker-compose.yml`)
- **Data Warehouse**: **Snowflake** tổ chức theo 3 schema `STAGING` → `CORE` → `DATA_WAREHOUSE` (`CLUSTER BY`)
- **ML & Serving**: Python (`scikit-learn` `LinearRegression` + `Ridge` hyperparameter tuning) + **FastAPI** (thay cho BigQuery ML + TensorFlow Serving)

---

## 1. Cấu trúc thư mục

```text
03-data-warehouse-snowflake/
├── .env.example                 # Biến môi trường MinIO, Airflow, Snowflake (không hardcode credentials)
├── docker-compose.yml           # Airflow (Webserver, Scheduler, Postgres) + MinIO + FastAPI ML
├── Dockerfile                   # Custom Airflow image cài sẵn dlt, minio, snowflake-connector, duckdb, sklearn
├── requirements.txt
├── dags/
│   ├── dag_01_ingest_yellow_2024_minio.py
│   ├── dag_02_minio_to_snowflake_warehouse.py
│   └── dag_03_train_tip_model.py
├── scripts/
│   ├── config.py                # Đọc cấu hình từ .env
│   ├── ingest_dlt_minio.py      # Download Parquet -> Bronze -> Upload MinIO (raw/bronze/parquet) + dlt manifest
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

## 2. Điểm khác biệt so với bản gốc (`03-data-warehouse`)

| Thành phần | Bản gốc (GCP / BigQuery) | Bản mới (MinIO / Snowflake) |
|---|---|---|
| **Data Lake** | `load_yellow_taxi_data.py` upload thẳng lên GCS bucket | `ingest_dlt_minio.py` tải Parquet, bổ sung lineage ở lớp `bronze/`, lưu đủ 3 prefix `raw/`, `bronze/`, `parquet/` trên **MinIO** và ghi audit bằng **dlt** |
| **External Table** | `CREATE EXTERNAL TABLE ... uris=['gs://...']` | Snowflake cloud không truy cập trực tiếp `http://minio:9000` local → dùng `PUT` đẩy Parquet lên **Snowflake Named Internal Stage** (`@STAGING.TAXI_STAGE`), query trực tiếp trên stage bằng `$1:...` rồi `COPY INTO` |
| **Partitioning & Clustering** | `PARTITION BY DATE(...) CLUSTER BY ...` + `INFORMATION_SCHEMA.PARTITIONS` | Snowflake tự chia **Micro-partitions** và dùng `CLUSTER BY (TO_DATE("tpep_pickup_datetime"), "VendorID")` ở schema `DATA_WAREHOUSE`; kiểm tra pruning qua `SYSTEM$CLUSTERING_INFORMATION` và `QUERY_HISTORY` (`PARTITIONS_SCANNED`) |
| **BigQuery ML** | `CREATE MODEL ... OPTIONS(model_type='linear_reg')` & `ML.EVALUATE` | `ml/train_tip_model.py` dùng `scikit-learn` (`LinearRegression` + `GridSearchCV(Ridge)`), giữ nguyên tập 7 features và điều kiện `fare_amount != 0 AND tip_amount IS NOT NULL` |
| **Model Serving** | Export SavedModel ra GCS + TensorFlow Serving Docker | `ml/serve_model.py` (FastAPI `/predict` trên port `8501`) |

---

## 3. Cách chạy

### Bước 1: Cấu hình biến môi trường
```bash
cd 03-data-warehouse-snowflake
cp .env.example .env
# Mở .env và điền SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_PASSWORD
```
> **Lưu ý bảo mật**: Không bao giờ commit file `.env` lên Git.

### Bước 2: Chạy bằng Docker Compose (Airflow + MinIO)
```bash
docker compose up -d --build
```
- **Airflow UI**: http://localhost:8080 (`airflow` / `airflow`)
- **MinIO Console**: http://localhost:9001 (`minioadmin` / `minioadmin`)

Trong Airflow UI, bật và trigger lần lượt 3 DAG:
1. `01_ingest_yellow_2024_minio` — tải Yellow Taxi 2024 (01–06) vào MinIO (`raw/`, `bronze/`, `parquet/`).
2. `02_minio_to_snowflake_warehouse` — đẩy Parquet từ MinIO lên Snowflake (`STAGING` → `CORE` → `DATA_WAREHOUSE`).
3. `03_train_tip_model` — train `tip_model.joblib`.

Để bật FastAPI ML Serving:
```bash
docker compose --profile ml up -d ml-api
# Test API: http://localhost:8501/health
```

### Bước 3: Chạy nhanh bằng Python CLI (không cần Docker)
```bash
# 1. Tải mẫu 1 tháng (01/2024) local + dlt audit (thêm --skip-minio nếu chưa bật MinIO)
python -m scripts.ingest_dlt_minio --dataset yellow --year 2024 --months 01 --skip-minio

# 2. Kiểm tra số liệu homework local bằng DuckDB
python -m scripts.local_verify

# 3. Load lên Snowflake (yêu cầu đã bật MinIO và điền .env)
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
