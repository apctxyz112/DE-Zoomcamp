---
video_url: https://www.youtube.com/watch?v=jrHljAoD6nM
video_duration_seconds: 1384
prev_url: ../02-workflow-orchestration-airflow/18-additional-resources.md
next_url: 02-micro-partitions-vs-clustering.md
---
# Bài 01: Data Warehouse và Snowflake

Trong bài học này, chúng ta đi sâu vào bản chất của Data Warehouse và sử dụng **Snowflake** (thay cho Google BigQuery) kết hợp với **RustFS** (thay cho Google Cloud Storage) và **Airflow + dlt**. Bạn sẽ nắm vững:
- Sự khác biệt cốt lõi giữa **OLTP** và **OLAP**
- Kiến trúc tổng thể của một **Data Warehouse** (từ nguồn dữ liệu → Staging → Core → Data Warehouse / Data Marts)
- Cách **Snowflake** tách biệt Compute & Storage và mô hình tính phí (Credits + Storage) so với BigQuery
- Dữ liệu mẫu công khai (**Sample Datasets**) trong Snowflake
- Cách tạo **Named Internal Stage** (tương đương External Table trên GCS), truy vấn trực tiếp file Parquet trên Stage, nạp vào bảng vật lý, và tối ưu bằng **Clustering**

---

## 1. OLTP vs OLAP

Hệ quản trị cơ sở dữ liệu được chia làm hai nhóm chính tùy theo bài toán sử dụng:

### OLTP (Online Transaction Processing)
Đây là loại cơ sở dữ liệu đứng sau các ứng dụng web/mobile hằng ngày (như PostgreSQL, MySQL). Trong OLTP, các câu lệnh SQL thường được gom thành một **transaction** (giao dịch) ngắn và có tính nguyên tử (ACID): nếu một bước lỗi, toàn bộ transaction sẽ rollback.
- *Ví dụ*: Khi khách mua hàng trên sàn thương mại điện tử, thao tác tạo đơn hàng, trừ tiền ví, và giảm tồn kho phải cùng thành công hoặc cùng hủy bỏ.
- Dữ liệu được **chuẩn hóa (Normalized)** thành nhiều bảng nhỏ (3NF) để tránh dư thừa và đảm bảo ghi/sửa nhanh, chính xác.

### OLAP (Online Analytical Processing)
Đây là loại cơ sở dữ liệu phục vụ phân tích (như Snowflake, BigQuery, Redshift, ClickHouse). Mục tiêu là đưa khối lượng dữ liệu rất lớn vào để tổng hợp, tính toán xu hướng và tìm ra insight hỗ trợ ra quyết định.
- Dữ liệu được cập nhật **theo lô định kỳ (batch)** hoặc micro-batch, ít khi sửa/xóa từng dòng đơn lẻ.
- Dữ liệu thường được **phi chuẩn hóa (Denormalized)** hoặc tổ chức theo Star Schema / Snowflake Schema để giảm số lượng phép JOIN tốn kém khi phân tích hàng trăm triệu dòng.

| Tiêu chí | OLTP | OLAP |
|---|---|---|
| **Mục đích** | Điều hành và xử lý nghiệp vụ thời gian thực | Lập kế hoạch, giải quyết bài toán phân tích, hỗ trợ ra quyết định |
| **Cập nhật dữ liệu** | Ngắn, nhanh, từng dòng do người dùng/hệ thống phát sinh | Cập nhật định kỳ theo batch lớn (giờ, ngày) |
| **Thiết kế DB** | Chuẩn hóa (Normalized) để tối ưu ghi & toàn vẹn | Phi chuẩn hóa (Denormalized) để tối ưu đọc & tổng hợp |
| **Dung lượng** | Thường nhỏ hơn (dữ liệu cũ thường được archive) | Rất lớn vì lưu lịch sử nhiều năm để phân tích |
| **Người dùng** | Nhân viên vận hành, khách hàng, backend services | Data Analyst, Data Engineer, Data Scientist, Lãnh đạo |

---

## 2. Data Warehouse là gì?

**Data Warehouse** là một giải pháp OLAP trung tâm dùng cho báo cáo và phân tích dữ liệu toàn doanh nghiệp.

Một Data Warehouse tiêu chuẩn bao gồm: **dữ liệu thô (raw data)**, **siêu dữ liệu (metadata)** và **dữ liệu tổng hợp (summary data)**:
1. **Data Sources**: Dữ liệu đến từ nhiều nguồn khác nhau — hệ thống vận hành (OLTP), file CSV/Parquet, log, API bên thứ ba.
2. **Data Lake (RustFS)**: Lưu trữ dữ liệu thô và chuẩn hóa theo 3 lớp `raw/` → `bronze/` → `parquet/` trước khi nạp vào kho dữ liệu.
3. **Staging Area (`STAGING` schema trong Snowflake)**: Vùng đệm tiếp nhận dữ liệu từ Stage (`COPY INTO`), giữ nguyên cấu trúc gần với nguồn để kiểm tra và đối soát.
4. **Core & Data Warehouse (`CORE` và `DATA_WAREHOUSE` schema)**: Nơi dữ liệu được làm sạch, chuẩn hóa kiểu dữ liệu và tổ chức clustering để truy vấn hiệu năng cao.
5. **Data Marts (Module 4 với dbt)**: Các lát cắt dữ liệu theo từng phòng ban/nghiệp vụ cụ thể (Sales, Marketing, Operations) để analyst và Power BI kết nối trực tiếp. Tuy nhiên, Data Scientist vẫn có thể truy vấn trực tiếp vào `STAGING`/`CORE` khi cần dữ liệu chi tiết để train mô hình ML.

---

## 3. Giới thiệu Snowflake (và so sánh với BigQuery)

Trong bản gốc, khóa học dùng **BigQuery** vì nó là dịch vụ serverless không cần cài đặt hay quản trị server, tách biệt hoàn toàn Storage và Compute, có khả năng mở rộng từ vài GB lên hàng PB.

**Snowflake** cũng sở hữu các ưu điểm tương tự nhưng với kiến trúc linh hoạt đa đám mây (chạy được trên AWS, GCP, Azure):
- **Tách biệt hoàn toàn Storage và Compute**:
  - **Storage**: Lưu trữ dữ liệu dạng nén theo cột trên cloud object storage (S3/GCS/Azure Blob) với chi phí lưu trữ rất rẻ (~$23–$40 / TB / tháng tùy vùng).
  - **Compute (Virtual Warehouse)**: Các cụm máy chủ độc lập (`XSMALL`, `SMALL`, `MEDIUM`...) chỉ chạy khi có query. Khi không dùng, Virtual Warehouse tự động tạm ngưng (`AUTO_SUSPEND = 60` giây) và **ngừng tính tiền**.
- **Mô hình tính phí (Pricing)** — đối chiếu với BigQuery:
  - **BigQuery On-demand**: Tính theo lượng dữ liệu quét (khoảng `$5 / TB` dữ liệu đọc). Nếu quét nhầm `SELECT *` trên bảng 10 TB, bạn mất ngay `$50`. BigQuery Flat-rate (100 slots ~ `$2,000/tháng`) chỉ có lợi khi quét trên ~200–400 TB/tháng.
  - **Snowflake**: Tính theo **Credits** dựa trên **kích cỡ Virtual Warehouse** và **thời gian chạy thực tế** (tính theo giây, tối thiểu 60 giây khi bật), **không tính tiền theo số GB quét**! Ví dụ: `XSMALL` tiêu tốn `1 credit/giờ` (~`$2–$3/giờ` tùy edition). Nếu 1 query chạy mất 6 giây trên `XSMALL` rồi tự tắt sau 60 giây, bạn chỉ tốn khoảng `1/60` credit.
- **Query Result Cache**: Giống BigQuery, Snowflake mặc định cache kết quả query trong **24 giờ**. Trong bài thực hành đo tốc độ/lượng dữ liệu quét, nếu muốn đo chính xác khi không dùng cache, bạn có thể tắt tạm bằng:
  ```sql
  ALTER SESSION SET USE_CACHED_RESULT = FALSE;
  ```

---

## 4. Public / Sample Datasets trong Snowflake

Tương tự BigQuery có `bigquery-public-data.new_york_citibike.citibike_stations` (1,584 dòng), tài khoản Snowflake mới nào cũng được gắn sẵn database **`SNOWFLAKE_SAMPLE_DATA`** (chứa dữ liệu TPC-H, TPC-DS, Weather...) để bạn thử nghiệm SQL ngay mà không tốn dung lượng lưu trữ của mình:

```sql
-- Xem thử dữ liệu mẫu TPC-H có sẵn trong Snowflake
SELECT
    N_NATIONKEY,
    N_NAME,
    N_REGIONKEY
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.NATION
LIMIT 20;
```

---

## 5. External Table vs Named Internal Stage (RustFS → Snowflake)

Trong bài gốc trên GCP, dữ liệu NYC Taxi đã nằm sẵn trên Google Cloud Storage (`gs://...`), nên BigQuery tạo `EXTERNAL TABLE` trỏ thẳng vào bucket GCS:
- External Table trong BigQuery có dung lượng lưu trữ trong kho = `0 B`, số dòng hiển thị = `0` vì dữ liệu vẫn nằm ngoài GCS, BigQuery chỉ giữ metadata.

Khi chuyển sang stack **RustFS (chạy local) + Snowflake (chạy trên Cloud)**:
- RustFS của lab chỉ có endpoint Docker nội bộ `rustfs:9000` và port host `19000`. Airflow tải object rồi dùng PUT để gửi file vào Snowflake Internal Stage.
- **Giải pháp chuẩn**:
  1. Dữ liệu được Python + `dlt` tải về và tổ chức trên **RustFS** theo 3 lớp:
     - `raw/yellow_2024/*.parquet`
     - `bronze/yellow_2024/ingest_date=YYYY-MM-DD/*.parquet` (đã thêm cột lineage `_source_file`, `_ingested_at_utc`)
     - `parquet/yellow_2024/*.parquet`
  2. Pipeline Airflow / Python (`scripts/load_snowflake.py`) dùng lệnh **`PUT`** đẩy các file Parquet từ RustFS lên **Snowflake Named Internal Stage** (`@NYC_TAXI_DB.STAGING.TAXI_STAGE`).
  3. Từ Named Internal Stage, bạn **có thể chạy `SELECT` trực tiếp trên file Parquet trước khi nạp vào bảng** (hoàn toàn tương đương trải nghiệm External Table của BigQuery!):

```sql
-- Truy vấn trực tiếp Parquet nằm trong Stage (chưa nạp vào bảng vật lý)
SELECT
    $1:VendorID::INT AS VendorID,
    $1:tpep_pickup_datetime::TIMESTAMP_NTZ AS tpep_pickup_datetime,
    $1:PULocationID::INT AS PULocationID,
    $1:fare_amount::FLOAT AS fare_amount
FROM @NYC_TAXI_DB.STAGING.TAXI_STAGE/yellow_2024/
LIMIT 10;
```

> **Ghi chú**: Nếu sau này bạn deploy RustFS lên server có domain HTTPS hoặc dùng AWS S3 thật, Snowflake cũng hỗ trợ `CREATE EXTERNAL TABLE` trỏ thẳng qua Storage Integration S3.

---

## 6. Nạp vào Bảng Vật lý & So sánh Non-Clustered vs Clustered

Sau khi kiểm tra dữ liệu trên Stage, ta dùng `INFER_SCHEMA` + `COPY INTO` để nạp dữ liệu vào bảng vật lý trong schema `STAGING`, sau đó tạo 2 bảng đối chứng:

1. **Bảng không Cluster (`CORE.yellow_tripdata_2024_non_clustered`)**:
   Tương đương `yellow_tripdata_non_partitioned` trong BigQuery. Dữ liệu nằm theo thứ tự file nạp vào.
   ```sql
   CREATE OR REPLACE TABLE NYC_TAXI_DB.CORE.yellow_tripdata_2024_non_clustered AS
   SELECT * FROM NYC_TAXI_DB.STAGING.yellow_tripdata_2024;
   ```

2. **Bảng có Cluster (`DATA_WAREHOUSE.yellow_tripdata_2024_clustered`)**:
   Tương đương `yellow_tripdata_partitioned_clustered` (`PARTITION BY DATE(tpep_pickup_datetime) CLUSTER BY VendorID`) trong BigQuery. Trong Snowflake, Micro-partitioning diễn ra tự động và ta khai báo `CLUSTER BY`:
   ```sql
   CREATE OR REPLACE TABLE NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered
   CLUSTER BY (TO_DATE("tpep_pickup_datetime"), "VendorID")
   AS
   SELECT * FROM NYC_TAXI_DB.STAGING.yellow_tripdata_2024;
   ```

### Thực nghiệm tác động của Pruning (Cắt tỉa Micro-partitions)
Chạy cùng một câu truy vấn lọc theo tháng 06/2024 trên cả 2 bảng (nhớ tắt Result Cache trước khi đo):

```sql
ALTER SESSION SET USE_CACHED_RESULT = FALSE;

-- Query 1: Trên bảng Non-clustered (CORE) -> phải quét nhiều micro-partitions hơn
SELECT DISTINCT("VendorID")
FROM NYC_TAXI_DB.CORE.yellow_tripdata_2024_non_clustered
WHERE TO_DATE("tpep_pickup_datetime") BETWEEN '2024-06-01' AND '2024-06-30';

-- Query 2: Trên bảng Clustered (DATA_WAREHOUSE) -> tỉa bớt micro-partitions không thuộc tháng 06
SELECT DISTINCT("VendorID")
FROM NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered
WHERE TO_DATE("tpep_pickup_datetime") BETWEEN '2024-06-01' AND '2024-06-30';
```

Trong Snowsight, mở tab **Query Profile** (hoặc chạy truy vấn `INFORMATION_SCHEMA.QUERY_HISTORY` ở cuối file [sql/02_snowflake_warehouse_demo.sql](sql/02_snowflake_warehouse_demo.sql)) để so sánh trực tiếp 2 chỉ số:
- `PARTITIONS_SCANNED` / `PARTITIONS_TOTAL` (tương đương kiểm tra partition trong BigQuery)
- `BYTES_SCANNED` (dung lượng thực tế phải đọc từ storage)

Trong bản gốc BigQuery (tập 2019–2020), query không partition quét `1.6 GB`, khi partition theo ngày giảm xuống `105.9 MB`, và khi thêm clustering theo `VendorID` tiếp tục giảm từ `1.1 GB` xuống `843.5 MB`. Trên Snowflake, bạn sẽ thấy hiện tượng tương tự qua tỷ lệ `PARTITIONS_SCANNED / PARTITIONS_TOTAL` giảm mạnh ở bảng `DATA_WAREHOUSE`.

---

## 7. Tài liệu thực hành của bài này

- [sql/01_snowflake_setup.sql](sql/01_snowflake_setup.sql): Khởi tạo Warehouse, Database `NYC_TAXI_DB`, 3 Schema (`STAGING`, `CORE`, `DATA_WAREHOUSE`), File Format Parquet và Stage.
- [sql/02_snowflake_warehouse_demo.sql](sql/02_snowflake_warehouse_demo.sql): Toàn bộ câu lệnh thực hành Stage, Non-clustered vs Clustered, `SYSTEM$CLUSTERING_INFORMATION`, và `QUERY_HISTORY`.
- [dags/dag_01_ingest_yellow_2024_minio.py](dags/dag_01_ingest_yellow_2024_minio.py) & [dags/dag_02_minio_to_snowflake_warehouse.py](dags/dag_02_minio_to_snowflake_warehouse.py): Pipeline Airflow tự động hóa toàn bộ quy trình trên.

<!-- nav:start -->
[← Trước: Additional Resources (Module 02)](../02-workflow-orchestration-airflow/18-additional-resources.md) · [Tiếp theo: Micro-partitions vs Clustering →](02-micro-partitions-vs-clustering.md)
<!-- nav:end -->
