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

Hai DAG dùng cùng factory, chọn file bằng `data_interval_start` và tạo một run dbt sau khi nạp thành công. Hai DAG ID cho phép Green và Yellow cùng có một logical month mà không tranh cùng lịch sử run.

| Loại taxi | DAG ID | Lịch UTC |
| --- | --- | --- |
| Green | `09_minio_snowflake_taxi_scheduled` | Ngày 1 hằng tháng lúc 09:00 |
| Yellow | `09_minio_snowflake_taxi_scheduled_yellow` | Ngày 1 hằng tháng lúc 10:00 |

### Thử đúng một tháng trước

Đảm bảo setup ở bài 10 thành công và đã kiểm tra một file theo bài 11. Unpause `12_dbt_snowflake_transform` để scheduler xử lý các run mà DAG nạp tạo. Chạy lịch sử Green cho tháng 01 năm 2020:

```bash
docker compose exec airflow-scheduler airflow dags backfill -s 2020-01-01T09:00:00+00:00 -e 2020-01-01T09:00:00+00:00 09_minio_snowflake_taxi_scheduled
```

Xem Grid của DAG nạp và Grid của DAG dbt. `wait_for_completion=False` nghĩa là task trigger hoàn thành khi đã tạo run đích. Bạn cần đọc kết quả của run dbt riêng. Run ID dbt lấy từ DAG nguồn và run nguồn, để retry task trigger không xếp thêm một run dbt cho cùng lần nạp. Nếu dbt fail, xem và sửa run dbt ngay trong Grid.

### Mở rộng cả hai loại taxi

Phạm vi 2019–2020 gồm 24 tháng mỗi loại, tối đa 48 lần nạp nếu có đủ file nguồn. Chạy lần lượt và kiểm tra dung lượng Codespace/Docker, object storage, bảng tháng và credits. Các lệnh tạo run trong lịch sử, với biên theo giờ cron của từng DAG:

```bash
docker compose exec airflow-scheduler airflow dags backfill -s 2019-01-01T09:00:00+00:00 -e 2020-12-01T09:00:00+00:00 09_minio_snowflake_taxi_scheduled
docker compose exec airflow-scheduler airflow dags backfill -s 2019-01-01T10:00:00+00:00 -e 2020-12-01T10:00:00+00:00 09_minio_snowflake_taxi_scheduled_yellow
```

Kiểm tra `COUNT(DISTINCT filename)` trong cả bảng Green và Yellow. Nếu gặp lỗi giữa chừng, thu hẹp về tháng lỗi theo bài 08. Mỗi lần nạp thành công có thể kích hoạt lại cả project dbt và tiêu thụ compute. Khi backfill dài trong môi trường doanh nghiệp, thường tách batch nạp lịch sử khỏi lần build marts cuối cùng. Trong lab, tránh chạy cùng taxi và tháng ở DAG manual đồng thời với scheduled/backfill.

---

## Phần 2: Xây dựng & Hiểu Project dbt với Snowflake

**dbt (data build tool)** đảm nhận chữ **T (Transform)** trong ELT: bạn chỉ cần viết câu lệnh `SELECT`, dbt sẽ tự quản lý việc tạo `VIEW` / `TABLE`, thứ tự phụ thuộc (`ref()`, `source()`) và kiểm tra chất lượng dữ liệu (`dbt test`).

### 1. Cấu hình kết nối (`dbt_project/profiles.yml`)
File [`dbt_project/profiles.yml`](dbt_project/profiles.yml) dùng hàm `env_var(...)` để lấy thông tin từ `.env` (tuyệt đối không hardcode mật khẩu):
- `database`: `NYC_TAXI_DB`
- `schema`: `ANALYTICS` (tách biệt hoàn toàn với dữ liệu thô ở schema `RAW`).

### 2. Khai báo nguồn dữ liệu (`models/staging/sources.yml`)
File [sources.yml](dbt_project/models/staging/sources.yml) khai báo hai bảng nguồn `RAW.YELLOW_TRIPDATA` và `RAW.GREEN_TRIPDATA` để các model staging gọi qua `{{ source('nyc_taxi_raw', '...') }}`.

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
   SELECT revenue_month, service_type, total_trips, total_revenue
   FROM NYC_TAXI_DB.ANALYTICS.DM_MONTHLY_REVENUE
   ORDER BY revenue_month DESC, service_type;
   ```
   Khi cả hai loại đã được nạp, truy vấn có thể trả về cả `yellow` và `green`. So sánh `total_trips` theo loại và tháng với raw sau khi áp điều kiện lọc của staging. Kiểm tra từng test `PASS` ở log `dbt_test`. Tự giải thích vì sao `dbt debug` xanh chỉ xác nhận cấu hình/kết nối, và vì sao view phản ánh nguồn mới trong khi mart dạng table cần chạy lại.

<!-- nav:start -->
[← Trước: ELT Workflow: Load Taxi Data to Snowflake](11-load-taxi-data-to-snowflake.md) · [Tiếp theo: Introduction: Why AI for Workflows? →](13-why-ai-for-workflows.md)
<!-- nav:end -->
