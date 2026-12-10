---
prev_url: 17-deploy-to-the-cloud.md
next_url: README.md
---
# Bài 18: Additional Resources & Troubleshooting (Windows 11)

## 1. Tài liệu tham khảo chính thức
- **Apache Airflow**: [https://airflow.apache.org/docs/](https://airflow.apache.org/docs/)
- **DuckDB Python API**: [https://duckdb.org/docs/api/python/overview](https://duckdb.org/docs/api/python/overview)
- **MinIO Python SDK**: [https://min.io/docs/minio/linux/developers/python/API.html](https://min.io/docs/minio/linux/developers/python/API.html)
- **Snowflake Connector for Python**: [https://docs.snowflake.com/en/developer-guide/python-connector/python-connector](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector)
- **dbt Core & dbt-snowflake**: [https://docs.getdbt.com/docs/core/connect-data-platform/snowflake-setup](https://docs.getdbt.com/docs/core/connect-data-platform/snowflake-setup)
- **Ollama**: [https://github.com/ollama/ollama/tree/main/docs](https://github.com/ollama/ollama/tree/main/docs)

---

## 2. Xử lý lỗi thường gặp trên Windows 11 + Docker Desktop

### Lỗi 1: Xung đột cổng (`port is already allocated`)
- **Nguyên nhân**: Máy Windows đã có dịch vụ khác chiếm cổng `8080` (Airflow), `8085` (pgAdmin), `9000`/`9001` (MinIO) hoặc `5433` (PostgreSQL).
- **Cách sửa**: Mở `docker-compose.yml`, đổi số cổng bên trái (cổng host), ví dụ đổi `"8080:8080"` thành `"18080:8080"`, rồi chạy lại `docker compose up -d` và truy cập `http://localhost:18080`.

### Lỗi 2: `airflow-webserver` hoặc `airflow-scheduler` không khởi động
- **Cách kiểm tra**:
  ```powershell
  docker compose logs airflow-init
  docker compose logs airflow-scheduler
  ```
- **Cách sửa**: Đảm bảo `AIRFLOW_UID=50000` có trong `.env`. Nếu database bị kẹt trạng thái cũ, reset sạch volume và khởi tạo lại:
  ```powershell
  docker compose down -v
  docker compose up -d
  ```

### Lỗi 3: Lỗi kết nối Snowflake (`Snowflake credentials are not configured` hoặc `250001`)
- **Nguyên nhân**:
  1. Chưa điền `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD` vào `.env`.
  2. Điền nhầm `SNOWFLAKE_ACCOUNT` có kèm `https://` hoặc `.snowflakecomputing.com`.
  3. Đã sửa `.env` nhưng quên chạy `docker compose up -d` để container nhận biến mới.
- **Cách sửa**: Chỉ điền phần định danh (ví dụ `xy12345.ap-southeast-1` hoặc `orgname-accountname`), sau đó chạy `docker compose up -d`.

### Lỗi 4: Lỗi tải CSV bị đứt mạng khi nạp vào PostgreSQL hoặc Snowflake
- **Triệu chứng**: Lỗi `EOF`, `IncompleteRead`, hoặc `COPY INTO` báo thiếu cột.
- **Cách sửa**: Do file `.csv.gz` tải từ GitHub bị gián đoạn giữa chừng. Vào Airflow UI → bấm vào task bị lỗi → chọn **Clear** để chạy lại. Nhờ thiết kế `MERGE INTO` idempotent, chạy lại hoàn toàn không gây trùng dữ liệu.

### Lỗi 5: Máy Windows chậm hoặc hết RAM khi chạy Ollama (Bài 15–16)
- **Cách sửa**: Ollama chỉ chạy khi bật `--profile ai`. Khi học xong Bài 15–16, tắt riêng Ollama để giải phóng RAM:
  ```powershell
  docker compose stop ollama
  ```

---

## 3. Cheat Sheet các lệnh hay dùng

```powershell
# Khởi động toàn bộ hệ thống (trừ Ollama)
docker compose up -d

# Khởi động kèm Ollama cho bài AI/RAG
docker compose --profile ai up -d

# Kiểm tra lỗi import của tất cả DAG
docker compose exec airflow-scheduler airflow dags list-import-errors

# Chạy backfill Green Taxi 2019 vào PostgreSQL
docker compose exec airflow-scheduler airflow dags backfill --start-date 2019-01-01 --end-date 2019-12-01 --reset-dagruns 05_postgres_taxi_scheduled

# Chạy dbt thủ công bên trong container
docker compose exec airflow-scheduler bash -c "cd /opt/airflow/dbt_project && dbt run --profiles-dir . && dbt test --profiles-dir ."
```

<!-- nav:start -->
[← Trước: Bonus: Deploy to the Cloud (Optional)](17-deploy-to-the-cloud.md) · [Quay lại README →](README.md)
<!-- nav:end -->
