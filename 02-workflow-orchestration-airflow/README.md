# Module 2: Workflow Orchestration (Apache Airflow + MinIO + PostgreSQL + Snowflake + dbt)

Phiên bản chuyển đổi toàn diện của **Module 2 – Workflow Orchestration** (Data Engineering Zoomcamp) từ hệ sinh thái **Kestra + GCP + BigQuery** sang hệ sinh thái **Apache Airflow + Docker + PostgreSQL + pgAdmin + DuckDB + MinIO + Snowflake + dbt + Ollama**.

## 1. Bảng đối chiếu công nghệ (Cũ vs Mới)

| Thành phần | Hệ sinh thái gốc | Hệ sinh thái mới | Ghi chú chuyển đổi |
| :--- | :--- | :--- | :--- |
| **Workflow Orchestrator** | Kestra (`v1.1`, YAML Flows) | **Apache Airflow (`2.10.4`, Python DAGs)** | Chuyển từ YAML sang Python TaskFlow API (`@dag`, `@task`) |
| **Containerization** | Docker + Docker Compose | **Docker + Docker Compose** | Chạy Airflow (`LocalExecutor`), PostgreSQL, pgAdmin, MinIO, Ollama |
| **Local Database** | PostgreSQL 18 | **PostgreSQL 16** (port `5433`) | Tương thích hoàn toàn với `psycopg2`, `MERGE INTO`, Airflow metadata |
| **Database GUI** | pgAdmin | **pgAdmin 4** (port `8085`) hoặc DBeaver | Kết nối `ny-taxi-postgres:5432` (trong Docker) hoặc `localhost:5433` |
| **Data Query / Processing** | DuckDB (Kestra JDBC plugin) | **DuckDB (`duckdb` Python SDK)** | Dùng cho pipeline khởi đầu và làm vector store cho bài RAG |
| **Object Storage (Data Lake)** | Google Cloud Storage (GCS) | **MinIO** (API `9000`, Console `9001`) | S3-compatible local Data Lake, miễn phí 100% |
| **Data Warehouse** | Google BigQuery | **Snowflake** (Free Trial / Standard) | Dùng Internal Stage + `PUT` + `COPY INTO` + `MERGE INTO` |
| **Data Transformation** | SQL trong BigQuery | **dbt (`dbt-core` + `dbt-snowflake`)** | Bổ sung Staging views, Mart tables, Data Tests tích hợp Airflow |
| **Secrets & Config** | Kestra KV Store & Secrets | **`.env` + Environment Variables / Airflow Params** | Không hardcode credentials vào code |
| **AI & RAG** | Kestra AI Copilot + Gemini API | **AI hỗ trợ viết DAG + Ollama Local (miễn phí)** | Lưu trữ embeddings cục bộ bằng DuckDB + cosine similarity |

## 2. Kiến trúc Data Pipeline tổng thể

```mermaid
flowchart LR
    Src["NYC Taxi CSV.gz / REST API"] --> Py["Python Extract (Airflow Task)"]
    Py -->|Local ETL| PG["PostgreSQL (ny_taxi)"]
    Py -->|Raw Data Lake| MinIO["MinIO (s3://nyc-taxi-raw)"]
    MinIO -->|Python Download + PUT| Stage["Snowflake Internal Stage"]
    Stage -->|COPY INTO + MERGE| SF["Snowflake (RAW Schema)"]
    SF -->|dbt run & dbt test| dbt["dbt Models (ANALYTICS Schema)"]
```

> [!IMPORTANT]
> **Tại sao không kết nối trực tiếp MinIO với Snowflake như GCS với BigQuery?**
> BigQuery và GCS nằm cùng trên hạ tầng Google Cloud nên BigQuery có thể đọc trực tiếp `gs://...` qua External Table. Trong khi đó, MinIO chạy cục bộ trong Docker (`localhost:9000`), còn Snowflake chạy trên Cloud nên Snowflake Cloud **không thể** truy cập trực tiếp vào máy cá nhân qua `External Stage`. Giải pháp thực tế và ổn định nhất là Python tải file từ MinIO và đẩy lên **Snowflake Internal Stage** bằng lệnh `PUT`, sau đó chạy `COPY INTO` và `MERGE INTO`.

## 3. Danh sách 18 bài học

1. [What is Workflow Orchestration?](01-what-is-workflow-orchestration.md) — Khái niệm điều phối workflow và vai trò trong Data Engineering.
2. [What is Apache Airflow?](02-what-is-airflow.md) — Giới thiệu Apache Airflow, kiến trúc và sự khác biệt với Kestra.
3. [Installing Airflow](03-installing-airflow.md) — Cài đặt Airflow + PostgreSQL + pgAdmin + MinIO bằng Docker Compose trên Windows 11.
4. [Airflow Concepts](04-airflow-concepts.md) — DAG, Task, Operator, TaskFlow API, Params, XCom, Schedule và Concurrency.
5. [Orchestrate Python Code](05-orchestrate-python-code.md) — Thực thi code Python trong Airflow và truyền dữ liệu qua XCom.
6. [Getting Started Pipeline](06-getting-started-pipeline.md) — Pipeline mẫu: REST API → Python → DuckDB.
7. [Local DB: Load Taxi Data to Postgres](07-load-taxi-data-to-postgres.md) — Nạp dữ liệu Yellow & Green Taxi vào PostgreSQL với `COPY` và `MERGE`.
8. [Local DB: Learn Scheduling and Backfills](08-scheduling-and-backfills.md) — Lập lịch định kỳ và chạy Backfill dữ liệu lịch sử bằng Airflow CLI/UI.
9. [ETL vs ELT](09-etl-vs-elt.md) — So sánh ETL và ELT, lý do chuyển sang Data Lake (MinIO) + Data Warehouse (Snowflake).
10. [Setup MinIO and Snowflake](10-setup-minio-and-snowflake.md) — Cấu hình MinIO, Snowflake Internal Stage và quản lý biến môi trường `.env`.
11. [ELT Workflow: Load Taxi Data to Snowflake](11-load-taxi-data-to-snowflake.md) — Pipeline `CSV → MinIO → Snowflake Internal Stage → Snowflake`.
12. [ELT Workflow: Schedule, Backfill & dbt](12-schedule-and-backfill-full-dataset.md) — Lập lịch, Backfill và tích hợp **dbt** (Staging, Marts, Data Tests).
13. [Introduction: Why AI for Workflows?](13-why-ai-for-workflows.md) — Vai trò của AI trong phát triển workflow và giới hạn cần kiểm soát.
14. [Context Engineering with ChatGPT](14-context-engineering-with-chatgpt.md) — Tại sao LLM sinh code Airflow sai phiên bản khi thiếu ngữ cảnh.
15. [AI-Assisted Airflow DAG Development](15-ai-assisted-airflow-development.md) — Sử dụng AI kèm Context Engineering thay cho AI Copilot tích hợp.
16. [Bonus: Retrieval Augmented Generation (RAG)](16-retrieval-augmented-generation.md) — Thực hành RAG cục bộ với **Ollama + DuckDB** (100% miễn phí).
17. [Bonus: Deploy to the Cloud (Optional)](17-deploy-to-the-cloud.md) — Tổng quan triển khai Airflow lên Cloud và đồng bộ Git (Git-Sync).
18. [Additional Resources](18-additional-resources.md) — Tài liệu tham khảo và hướng dẫn xử lý lỗi thường gặp trên Windows 11.

## 4. Hướng dẫn cài đặt & chạy nhanh trên Windows 11

### Yêu cầu trước khi bắt đầu
- **Windows 11** đã cài **Docker Desktop** (bật WSL 2 backend, cấp tối thiểu 4 GB RAM).
- **Git** hoặc PowerShell để thao tác lệnh.
- (Tùy chọn cho bài 10–12) Tài khoản **Snowflake Free Trial** (30 ngày miễn phí, không cần thẻ tín dụng).

### Các bước khởi động
```powershell
cd "02-workflow-orchestration-airflow"
Copy-Item .env.example .env
# Mở file .env và điền thông tin Snowflake nếu chạy bài 10-12
docker compose build
docker compose up -d
```

Kiểm tra các dịch vụ đang chạy:
- **Airflow UI**: http://localhost:8080 (tài khoản mặc định: `airflow` / `airflow`)
- **pgAdmin**: http://localhost:8085 (`admin@admin.com` / `root`)
- **MinIO Console**: http://localhost:9001 (`minioadmin` / `minioadmin`)
- **PostgreSQL (`ny_taxi`)**: host `localhost`, port `5433`, user `root`, password `root`, db `ny_taxi`

## 5. Cấu trúc thư mục
- [`docker-compose.yml`](docker-compose.yml) — Toàn bộ dịch vụ Airflow, PostgreSQL, pgAdmin, MinIO, Ollama.
- [`Dockerfile`](Dockerfile) & [`requirements.txt`](requirements.txt) — Image Airflow 2.10.4 kèm thư viện Python cần thiết.
- [`.env.example`](.env.example) — Mẫu biến môi trường.
- [`dags/`](dags/) — 12 Airflow DAG tương ứng toàn bộ bài học và dbt.
- [`scripts/`](scripts/) — Module Python dùng chung cho ETL và RAG.
- [`dbt_project/`](dbt_project/) — Project dbt hoàn chỉnh cho Snowflake (Staging, Marts, Tests).
