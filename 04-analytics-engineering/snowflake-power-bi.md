# dbt trên Snowflake và báo cáo Power BI

**Đầu ra:** xây model staging, intermediate và marts từ các bảng taxi, chạy data tests và mở báo cáo doanh thu theo tháng trong Power BI.

## 1. Chuẩn bị hai nguồn RAW

Chạy bài [nạp Taxi vào Snowflake](../02-workflow-orchestration-airflow/11-load-taxi-data-to-snowflake.md) cho Green và Yellow. Chọn cùng tháng, ví dụ 01/2020. Trong Snowsight:

```sql
SELECT 'green' AS service, COUNT(*) AS row_count FROM NYC_TAXI_DB.RAW.GREEN_TRIPDATA
UNION ALL
SELECT 'yellow', COUNT(*) FROM NYC_TAXI_DB.RAW.YELLOW_TRIPDATA;
```

Bài warehouse (Module 3) có các bảng 2024 phục vụ phân tích micro-partitioning. Bài này dùng cặp bảng RAW của Module 2 để có cùng hợp đồng cột Green và Yellow. Trong dbt, `source()` định danh bảng nguồn và `ref()` nối model với model. `staging` chuẩn hóa kiểu và tên cột, `intermediate` nối và hợp nhất tập dữ liệu, `marts` làm bảng phục vụ báo cáo.

## 2. Cài dbt Core và xây các model

Chạy trong terminal repo ở Codespaces hoặc Python trên Windows. Tạo môi trường Python với dbt và Snowflake adapter:

```bash
cd 04-analytics-engineering/taxi_rides_ny
uv venv --python 3.11
uv pip install 'dbt-core>=1.10.6,<1.12' 'dbt-snowflake>=1.10,<1.12'
cp -n profiles.snowflake.example.yml profiles.yml
```

Trong PowerShell, dùng `if (!(Test-Path profiles.yml)) { Copy-Item profiles.snowflake.example.yml profiles.yml }` để tạo file profile. Nếu đã có profile riêng, chép target `warehouse` từ mẫu vào file hiện tại và thêm `--target warehouse` khi chạy dbt.

Đặt `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_ROLE`, `SNOWFLAKE_WAREHOUSE` và thông tin xác thực vào môi trường terminal. Bash dùng `export`, PowerShell dùng `$env:TEN_BIEN = 'gia_tri'`. Nếu dùng key pair, `SNOWFLAKE_PRIVATE_KEY_PATH` là đường dẫn mà terminal hiện tại truy cập được. Giá trị mẫu mặc định là database `NYC_TAXI_DB`, schema nguồn `RAW` và schema output `REPORTING`. Role cần đọc RAW và có quyền sử dụng warehouse, tạo model trong schema báo cáo.

```bash
uv run --no-project dbt deps --profiles-dir .
uv run --no-project dbt debug --profiles-dir .
uv run --no-project dbt build --profiles-dir .
```

`build` chạy seeds, model và tests theo dependency. Không áp `dbt source freshness` theo mốc giờ thực tế lên bộ chuyến lịch sử khi chỉ đang học. Đọc từng test thất bại để xác định cột và điều kiện nguồn liên quan.

## 3. Tạo báo cáo trong Power BI Desktop

Trên **Windows**, mở **Home → Get data → Snowflake**. Điền server Snowflake từ thông tin tài khoản, warehouse và role đọc schema báo cáo. Dùng kiểu xác thực tài khoản đã bật. Chọn **Import** cho bài lab, mở database và chọn bảng `REPORTING.FCT_MONTHLY_ZONE_REVENUE`. Codespaces chạy Python/dbt, Power BI Desktop kết nối thẳng từ Windows tới Snowflake.

Tạo hai measure, thay tên bảng nếu bạn đã đổi trong Power Query:

```dax
Total Trips = SUM('FCT_MONTHLY_ZONE_REVENUE'[TOTAL_MONTHLY_TRIPS])
Total Revenue = SUM('FCT_MONTHLY_ZONE_REVENUE'[REVENUE_MONTHLY_TOTAL_AMOUNT])
```

Tạo biểu đồ đường theo `REVENUE_MONTH` và thêm slicer theo `SERVICE_TYPE`. Trên biểu đồ cột, dùng `PICKUP_ZONE` và `Total Trips`. Thử lọc Green Taxi, rồi đối chiếu một tháng với Snowflake:

```sql
SELECT revenue_month, service_type,
       SUM(total_monthly_trips) AS trips,
       SUM(revenue_monthly_total_amount) AS revenue
FROM NYC_TAXI_DB.REPORTING.FCT_MONTHLY_ZONE_REVENUE
GROUP BY revenue_month, service_type
ORDER BY revenue_month, service_type;
```

**Tự kiểm tra:** phiên import là ảnh chụp dữ liệu tại lúc refresh. Sau một lần nạp bù và chạy lại dbt, refresh báo cáo và so số liệu của đúng một tháng trước/sau.

[Snowflake connector của Power BI](https://learn.microsoft.com/en-us/power-query/connectors/snowflake)
