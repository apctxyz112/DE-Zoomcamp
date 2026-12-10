---
prev_url: 08-scheduling-and-backfills.md
next_url: 10-setup-minio-and-snowflake.md
---
# Bài 09: ETL vs ELT

## 1. Phân biệt ETL và ELT

Trong Bài 07–08, chúng ta đã xây dựng pipeline theo mô hình **ETL** truyền thống trên PostgreSQL:
- **E (Extract)**: Tải dữ liệu CSV từ GitHub.
- **T (Transform)**: Xử lý, làm sạch hoặc sinh cột hash trước/trong quá trình nạp staging.
- **L (Load)**: Lưu vào bảng đích trong PostgreSQL.

Khi quy mô dữ liệu tăng lên hàng chục triệu đến hàng tỷ dòng (như toàn bộ lịch sử Yellow Taxi), máy cá nhân và database giao dịch (OLTP) như PostgreSQL sẽ bị nghẽn cổ chai về CPU, RAM và dung lượng đĩa. Lúc này, ngành Data Engineering chuyển sang mô hình **ELT**:
- **E (Extract)**: Trích xuất dữ liệu thô từ nguồn.
- **L (Load)**: Đẩy thẳng dữ liệu thô lên **Data Lake (Object Storage)** để lưu trữ rẻ và bền vững, sau đó nạp nguyên trạng vào vùng **RAW của Cloud Data Warehouse**.
- **T (Transform)**: Tận dụng sức mạnh tính toán phân tán (MPP) của Cloud Data Warehouse để biến đổi dữ liệu bằng SQL/dbt thành các bảng Staging và Mart phục vụ phân tích.

## 2. So sánh chi tiết ETL vs ELT

| Tiêu chí | ETL (PostgreSQL Local) | ELT (MinIO + Snowflake + dbt) |
| :--- | :--- | :--- |
| **Thứ tự xử lý** | Extract → Transform → Load | Extract → Load (Lake + DW RAW) → Transform |
| **Nơi tính toán Transform** | Máy cục bộ / Python / Staging nhỏ | Cloud Data Warehouse (**Snowflake**) điều phối bởi **dbt** |
| **Lưu trữ dữ liệu thô** | Không giữ lâu (xóa sau khi nạp) | Giữ lại toàn bộ bản gốc trên **Data Lake (MinIO)** để tái xử lý khi cần |
| **Khả năng mở rộng** | Giới hạn bởi phần cứng máy cá nhân | Tách biệt Compute & Storage trên Snowflake, scale dễ dàng |

## 3. Chuyển đổi kiến trúc: Từ GCP sang MinIO + Snowflake

Trong phiên bản gốc của khóa học:
- **Data Lake**: Google Cloud Storage (GCS)
- **Data Warehouse**: Google BigQuery (tạo `EXTERNAL TABLE` đọc thẳng từ `gs://...`).

Trong hệ sinh thái mới của chúng ta:
- **Data Lake**: **MinIO** (Object Storage chuẩn S3 chạy local trong Docker, hoàn toàn miễn phí).
- **Data Warehouse**: **Snowflake** (Cloud Data Warehouse, dùng tài khoản Free Trial 30 ngày).
- **Data Transformation**: **dbt** (`dbt-snowflake`).

> [!IMPORTANT]
> **Tại sao không tạo External Stage từ Snowflake trỏ thẳng vào MinIO?**
> BigQuery và GCS nằm cùng trên mạng nội bộ Google Cloud nên kết nối trực tiếp được. Trong khi đó, MinIO của bạn chạy trên `localhost` (mạng Docker cục bộ sau NAT/Router nhà bạn), còn Snowflake chạy trên Cloud. Snowflake Cloud **không thể** mở kết nối ngược về `http://minio:9000` trên máy bạn.
>
> Vì vậy, giải pháp thực tế và chuẩn xác nhất là:
> `Python tải CSV từ MinIO` → `Upload lên Snowflake Internal Stage (lệnh PUT)` → `COPY INTO bảng Staging` → `MERGE INTO bảng RAW` → `dbt run & dbt test`.

<!-- nav:start -->
[← Trước: Local DB: Learn Scheduling and Backfills](08-scheduling-and-backfills.md) · [Tiếp theo: Setup MinIO and Snowflake →](10-setup-minio-and-snowflake.md)
<!-- nav:end -->
