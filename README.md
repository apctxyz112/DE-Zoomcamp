# Data Engineering Zoomcamp · Lộ trình thực hành

Bảy module thực hành từ Docker và PostgreSQL đến Airflow, RustFS, Snowflake, dbt, Spark, Kafka, Flink và Power BI. Bạn có thể chạy các bài local trong Codespaces hoặc trên máy có Docker. Tài liệu nền và video do cộng đồng DataTalksClub phát triển.

## Lộ trình thực hành

```mermaid
flowchart TD
    Source["REST API, CSV, PostgreSQL, ứng dụng"]
    Ingest["Ingestion · Python và dlt"]
    Batch["Batch · Airflow và Spark"]
    Stream["Streaming · Kafka và Flink"]
    Lake["RustFS · raw, bronze, Parquet"]
    Warehouse["Snowflake · staging, core, warehouse"]
    Dbt["dbt · intermediate, marts, data tests"]
    BI["Power BI · báo cáo"]
    Source --> Ingest --> Batch --> Lake
    Source --> Stream --> Lake
    Lake --> Warehouse --> Dbt --> BI
```

| Module | Công cụ | Kết quả thực hành |
| --- | --- | --- |
| [01 · Docker và IaC](01-docker-terraform/) | Docker, PostgreSQL, pgAdmin, Terraform | Nạp dữ liệu cục bộ và tạo RustFS bằng Terraform |
| [02 · Workflow Orchestration](02-workflow-orchestration-airflow/) | Airflow, PostgreSQL, RustFS, Snowflake | Viết DAG, retry, lập lịch và backfill một tháng Taxi |
| [03 · Data Warehouse](03-data-warehouse-snowflake/) | Python, dlt, RustFS, Airflow, Snowflake | Giữ Parquet theo lớp, nạp qua Internal Stage, so micro-partition pruning |
| [04 · Analytics Engineering](04-analytics-engineering/) | dbt Core, Snowflake, Power BI | Xây staging và marts, chạy data tests, tạo báo cáo |
| [05 · Data Platforms](05-data-platforms/) | Airflow, RustFS, Snowflake, dbt, Power BI | Chạy pipeline báo cáo đầu cuối cho một tháng |
| [06 · Batch Processing](06-batch/) | Spark, Spark SQL, RustFS, Snowflake | Đọc và ghi Parquet trên S3A, nạp kết quả tổng hợp |
| [07 · Streaming](07-streaming/) | Apache Kafka, PyFlink, RustFS | Phát sự kiện, kiểm tra checkpoint, lưu raw và xử lý window |
| [Dự án cuối khóa](projects/huong-dan-du-an.md) | Chọn nhánh batch hoặc streaming | Truy vết từ nguồn tới số liệu trên dashboard |

**Bắt đầu trên Codespaces:** học Module 1 rồi chạy stack Module 2 trong terminal từ xa. Tab **Ports** mở UI, còn terminal nói chuyện với Docker Engine trong Codespace. Stack Module 2 mặc định dùng Airflow 8080 và RustFS 9000/9001. Stack Module 3 dùng Airflow 18080 và RustFS 19000/19001. Bài Spark/Flink nối vào RustFS của **Module 3**. [Hướng dẫn Docker](02-workflow-orchestration-airflow/docker-thuc-hanh.md)

[Đề cương và tài liệu các cohort Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp) · [Workshop dlt](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/cohorts/2026/workshops/dlt.md)

## Final Project

Hoàn thành [bài tổng hợp của repo](projects/huong-dan-du-an.md) và tự kiểm chứng kết quả bằng object key, lịch sử chạy, SQL và dashboard. [Tài liệu dự án của Zoomcamp](projects/)

## Tài liệu và cộng đồng

- [Khóa học gốc và các cohort](https://github.com/DataTalksClub/data-engineering-zoomcamp)
- [Video bài giảng](https://www.youtube.com/playlist?list=PL3MmuxUbc_hJed7dXYoJw8DoCuVHhGEQb)
- [Cộng đồng DataTalksClub](https://datatalks.club/slack.html)
