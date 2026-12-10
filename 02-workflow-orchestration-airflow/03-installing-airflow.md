---
prev_url: 02-what-is-airflow.md
next_url: 04-airflow-concepts.md
---
# Bài 03: Installing Airflow (Windows 11 + Docker Desktop)

## 1. Yêu cầu hệ thống trên Windows 11
- **Docker Desktop for Windows** đã cài đặt và đang chạy (khuyến nghị bật **WSL 2 backend** trong *Settings → General → Use the WSL 2 based engine*).
- **RAM**: Khuyến nghị cấp tối thiểu **4 GB** (tốt nhất 6–8 GB nếu chạy thêm Ollama ở Bài 15–16).
- **Ổ cứng trống**: Khoảng 5–8 GB cho Docker images và dữ liệu NYC Taxi tạm thời.

## 2. Giải thích cấu trúc Docker Compose ([`docker-compose.yml`](docker-compose.yml))

Thay vì dùng image Airflow mặc định (thiếu `duckdb`, `minio`, `snowflake-connector-python`, `dbt-snowflake`), chúng ta tạo một [`Dockerfile`](Dockerfile) kế thừa từ `apache/airflow:2.10.4-python3.11` và cài đặt toàn bộ thư viện trong [`requirements.txt`](requirements.txt).

Các service sẽ được khởi chạy:
1. `airflow-postgres` (`postgres:16`): Lưu metadata của Airflow.
2. `airflow-init`: Chạy một lần duy nhất để migrate database (`airflow db migrate`) và tạo tài khoản admin (`airflow` / `airflow`).
3. `airflow-webserver`: Giao diện Web UI tại cổng **`8080`**.
4. `airflow-scheduler`: Bộ lập lịch thực thi DAG.
5. `ny-taxi-postgres` (`postgres:16`): Database PostgreSQL riêng cho bài thực hành ETL NYC Taxi. Trên Windows host, service này map ra cổng **`5433`** (để tránh xung đột nếu máy bạn đã cài sẵn PostgreSQL ở cổng `5432`). Bên trong mạng Docker, các container vẫn kết nối tới nó qua `ny-taxi-postgres:5432`.
6. `pgadmin` (`dpage/pgadmin4:8.14`): Giao diện quản trị PostgreSQL tại cổng **`8085`**.
7. `minio` (`minio/minio`): Object Storage chuẩn S3 cục bộ. API cổng **`9000`**, giao diện Web Console cổng **`9001`**.
8. `ollama` (`ollama/ollama`, profile `ai`): Chỉ chạy khi bạn bật `--profile ai` ở Bài 15–16 để không tốn RAM ở các bài đầu.

## 3. Các bước cài đặt từng bước

Mở **PowerShell** và di chuyển vào thư mục `02-workflow-orchestration-airflow`:

```powershell
# Bước 1: Tạo file .env từ file mẫu
Copy-Item .env.example .env

# Bước 2: Build custom Docker image cho Airflow (lần đầu mất khoảng 2-4 phút)
docker compose build

# Bước 3: Khởi động toàn bộ hệ thống ở chế độ nền (-d)
docker compose up -d
```

## 4. Kiểm tra kết quả cài đặt

Chờ khoảng 30–60 giây để `airflow-init` hoàn thành và `airflow-webserver` đạt trạng thái `healthy`, sau đó chạy:

```powershell
docker compose ps
```

Bạn sẽ thấy `airflow-webserver`, `airflow-scheduler`, `airflow-postgres`, `ny-taxi-postgres`, `pgadmin`, `minio` đều ở trạng thái `Up` / `healthy` (riêng `airflow-init` ở trạng thái `Exited (0)` là bình thường).

Mở trình duyệt kiểm tra 3 giao diện:
1. **Airflow UI**: [http://localhost:8080](http://localhost:8080) — Đăng nhập `airflow` / `airflow`.
2. **pgAdmin 4**: [http://localhost:8085](http://localhost:8085) — Đăng nhập `admin@admin.com` / `root`.
3. **MinIO Console**: [http://localhost:9001](http://localhost:9001) — Đăng nhập `minioadmin` / `minioadmin`.

> [!TIP]
> **Dùng DBeaver thay cho pgAdmin:** Nếu bạn thích DBeaver, tạo kết nối PostgreSQL mới với Host: `localhost`, Port: `5433`, Database: `ny_taxi`, Username: `root`, Password: `root`.

## 5. Các lệnh Docker Compose hay dùng
```powershell
# Xem log của Airflow Scheduler
docker compose logs -f airflow-scheduler

# Khởi động lại sau khi sửa file .env
docker compose up -d

# Tắt hệ thống (giữ nguyên dữ liệu trong volumes)
docker compose down

# Tắt và XÓA SẠCH toàn bộ dữ liệu volumes (chỉ dùng khi muốn reset từ đầu)
docker compose down -v
```

<!-- nav:start -->
[← Trước: What is Apache Airflow?](02-what-is-airflow.md) · [Tiếp theo: Airflow Concepts →](04-airflow-concepts.md)
<!-- nav:end -->
