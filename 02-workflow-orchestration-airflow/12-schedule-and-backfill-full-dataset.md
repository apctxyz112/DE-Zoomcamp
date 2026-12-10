---
prev_url: 11-load-taxi-data-to-snowflake.md
next_url: 13-why-ai-for-workflows.md
---
# Bài 12: ELT Workflow — Schedule, Backfill & dbt Transformation

Bài học này kết hợp 2 phần quan trọng:
1. Lập lịch & Backfill dữ liệu lên MinIO + Snowflake ([`dags/dag_09_minio_snowflake_taxi_scheduled.py`](dags/dag_09_minio_snowflake_taxi_scheduled.py)).
2. Biến đổi dữ liệu và kiểm thử chất lượng dữ liệu bằng **dbt** trên Snowflake ([`dbt_project/`](dbt_project/) và [`dags/dag_12_dbt_snowflake_transform.py`](dags/dag_12_dbt_snowflake_transform.py)).

---

## Phần 1: Lập lịch & Backfill lên Snowflake

DAG `09_minio_snowflake_taxi_scheduled` sử dụng `logical_date` để tự động tải dữ liệu theo từng tháng (`schedule="0 9 1 * *"`), đẩy lên MinIO → Snowflake, và cuối cùng dùng `TriggerDagRunOperator` để tự động kích hoạt DAG dbt (`12_dbt_snowflake_transform`).

Chạy Backfill mẫu cho 3 tháng đầu năm 2020 của Green Taxi:
```powershell
docker compose exec airflow-scheduler airflow dags backfill `
  --start-date 2020-01-01 `
  --end-date 2020-03-01 `
  --reset-dagruns `
  09_minio_snowflake_taxi_scheduled
```

---

## Phần 2: Xây dựng & Hiểu Project dbt với Snowflake

**dbt (data build tool)** đảm nhận chữ **T (Transform)** trong ELT: bạn chỉ cần viết câu lệnh `SELECT`, dbt sẽ tự quản lý việc tạo `VIEW` / `TABLE`, thứ tự phụ thuộc (`ref()`, `source()`) và kiểm tra chất lượng dữ liệu (`dbt test`).

### 1. Cấu hình kết nối (`dbt_project/profiles.yml`)
File [`dbt_project/profiles.yml`](dbt_project/profiles.yml) dùng hàm `env_var(...)` để lấy thông tin từ `.env` (tuyệt đối không hardcode mật khẩu):
- `database`: `NYC_TAXI_DB`
- `schema`: `ANALYTICS` (tách biệt hoàn toàn với dữ liệu thô ở schema `RAW`).

### 2. Khai báo nguồn dữ liệu (`models/staging/sources.yml`)
Khai báo 2 bảng nguồn `RAW.YELLOW_TRIPDATA` và `RAW.GREEN_TRIPDATA` để các model staging gọi qua `{{ source('nyc_taxi_raw', '...') }}`.

### 3. Tầng Staging (`materialized='view'`)
- [`stg_yellow_tripdata.sql`](dbt_project/models/staging/stg_yellow_tripdata.sql)
- [`stg_green_tripdata.sql`](dbt_project/models/staging/stg_green_tripdata.sql)
- **Nhiệm vụ**: Làm sạch (`where vendorid is not null`), chuẩn hóa tên cột (`tpep_pickup_datetime` / `lpep_pickup_datetime` → `pickup_datetime`), ép kiểu `NUMBER(18,2)`, `TIMESTAMP_NTZ`, và thêm cột `service_type` (`'yellow'` hoặc `'green'`).
- **Materialization (`view`)**: Staging chỉ lưu dưới dạng View để không tốn dung lượng lưu trữ trùng lặp với bảng RAW.

### 4. Tầng Marts (`materialized='table'`)
- [`fct_taxi_trips.sql`](dbt_project/models/marts/fct_taxi_trips.sql): Hợp nhất (`UNION ALL`) dữ liệu Yellow và Green Taxi thành một bảng Fact thống nhất, tính thêm `trip_duration_minutes`.
- [`dm_monthly_revenue.sql`](dbt_project/models/marts/dm_monthly_revenue.sql): Bảng tổng hợp doanh thu theo tháng và loại xe (`total_trips`, `total_passengers`, `avg_trip_distance`, `total_revenue`...).
- **Materialization (`table`)**: Lưu thành bảng vật lý trên Snowflake để các công cụ BI (Power BI, Metabase, Looker...) truy vấn tức thì.

### 5. Data Tests (`schema.yml`)
Trong [`staging/schema.yml`](dbt_project/models/staging/schema.yml) và [`marts/schema.yml`](dbt_project/models/marts/schema.yml), ta cấu hình các bài test tự động:
- `not_null` trên `unique_row_id`, `pickup_datetime`, `service_type`, `revenue_month`.
- `unique` trên `unique_row_id` ở tầng staging (đảm bảo `MERGE` không bị trùng).
- `accepted_values` cho `service_type` chỉ nhận `'yellow'` hoặc `'green'`.

---

## Phần 3: Tích hợp dbt vào Airflow & Kiểm tra kết quả

DAG [`dags/dag_12_dbt_snowflake_transform.py`](dags/dag_12_dbt_snowflake_transform.py) chạy 3 task `BashOperator` tuần tự:
```text
dbt_debug  >>  dbt_run  >>  dbt_test
```

### Cách chạy và kiểm tra
1. Unpause và Trigger DAG **`12_dbt_snowflake_transform`** trên Airflow UI (hoặc chạy trực tiếp từ CLI để xem output ngay):
   ```powershell
   docker compose exec airflow-scheduler bash -c "cd /opt/airflow/dbt_project && dbt run --profiles-dir . && dbt test --profiles-dir ."
   ```
2. Mở **Snowflake Snowsight** và truy vấn bảng Mart cuối cùng:
   ```sql
   SELECT *
   FROM NYC_TAXI_DB.ANALYTICS.DM_MONTHLY_REVENUE
   ORDER BY revenue_month DESC, service_type;
   ```
   Nếu thấy dữ liệu tổng hợp theo tháng của cả `yellow` và `green` và `dbt test` báo `PASS` toàn bộ → bạn đã hoàn thành trọn vẹn pipeline ELT hiện đại!

<!-- nav:start -->
[← Trước: ELT Workflow: Load Taxi Data to Snowflake](11-load-taxi-data-to-snowflake.md) · [Tiếp theo: Introduction: Why AI for Workflows? →](13-why-ai-for-workflows.md)
<!-- nav:end -->
