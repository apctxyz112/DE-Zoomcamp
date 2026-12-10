---
prev_url: 14-context-engineering-with-chatgpt.md
next_url: 16-retrieval-augmented-generation.md
---
# Bài 15: AI-Assisted Airflow DAG Development

## 1. Đọc và chỉnh sửa DAG trong IDE

DAG của module là file Python quản lý qua Git. Dùng AI để đề xuất một patch, dùng diff để đọc patch và Airflow CLI để chạy kiểm tra. Web UI dùng để theo dõi và vận hành run.

## 2. Quy trình 4 bước viết Airflow DAG với AI

### Bước 1: Dùng mẫu Context Prompt chuẩn cho dự án này
Mỗi khi cần AI (ChatGPT, Claude, Gemini hoặc Ollama local) viết một DAG mới cho repo này, hãy copy mẫu prompt sau:

```text
Bạn là Senior Data Engineer. Hãy viết 1 file Python DAG cho hệ thống sau:
- Orchestrator: Apache Airflow 2.10.3 (Python 3.11), dùng TaskFlow API (@dag, @task).
- Quy ước: dùng `schedule=...`, `catchup=False`, `default_args` có `retries=2`.
- Hạ tầng sẵn có:
  1. PostgreSQL (`ny-taxi-postgres`), thư viện `psycopg2`
  2. MinIO (`MINIO_ENDPOINT`), thư viện `minio`
  3. Snowflake (`SNOWFLAKE_ACCOUNT`), thư viện `snowflake-connector-python` (nạp qua Internal Stage + PUT + COPY INTO)
  4. Helper dùng chung: `scripts/taxi_utils.py`
- Bảo mật: Không hardcode mật khẩu/key, đọc toàn bộ qua `os.getenv(...)`.
- Yêu cầu nghiệp vụ: [Mô tả pipeline bạn muốn xây dựng tại đây]
```

### Bước 2: Chạy thử với Ollama
Nếu bạn muốn dùng AI hoàn toàn miễn phí và riêng tư trên máy Windows 11, hãy bật container `ollama` đã cấu hình sẵn trong `docker-compose.yml`:

```powershell
# Khởi động service Ollama (chỉ tải khi dùng profile ai)
docker compose --profile ai up -d ollama

# Tải model nhẹ llama3.2:3b (~2 GB)
docker compose exec ollama ollama pull llama3.2:3b

# Hỏi Ollama trực tiếp từ terminal
docker compose exec ollama ollama run llama3.2:3b "Write a minimal Airflow 2.10 TaskFlow DAG with 2 tasks and retries=2"
```

### Bước 3: Kiểm tra lỗi Import & Cú pháp DAG bằng Airflow CLI
Trước khi mở Web UI, luôn dùng Airflow Scheduler CLI để kiểm tra file `.py` vừa tạo có lỗi syntax hay import không:

```powershell
# 1. Chạy parse trực tiếp file DAG bằng Python
docker compose exec airflow-scheduler python /opt/airflow/dags/dag_08_minio_snowflake_taxi.py

# 2. Kiểm tra toàn bộ thư mục dags/ xem có DAG nào bị lỗi import không
docker compose exec airflow-scheduler airflow dags list-import-errors
```
Nếu lệnh `list-import-errors` trả về rỗng (không có lỗi), DAG của bạn đã hợp lệ để Airflow nạp.

### Bước 4: Chạy thử một Task / DAG bằng CLI (`airflow dags test`)
Bạn có thể chạy thử toàn bộ DAG cho một ngày logic cụ thể ngay trên terminal mà không cần chờ Scheduler:
```powershell
docker compose exec airflow-scheduler airflow dags test 03_getting_started_pipeline 2024-01-01
```

## Thực hành một thay đổi bạn có thể kiểm chứng

Dùng DAG lab trong [Airflow từ DAG đầu tiên đến vận hành](airflow-thuc-hanh.md). Yêu cầu AI thêm một task ghi log sau `choose_file` để thử hai nhánh song song. Chạy `git diff` và xác nhận patch chỉ chứa thay đổi chủ đích. Sau đó dùng CLI:

```bash
docker compose exec airflow-scheduler airflow dags list-import-errors
docker compose exec airflow-scheduler airflow tasks list lab_airflow_basics --tree
docker compose exec airflow-scheduler airflow dags test lab_airflow_basics 2024-01-01
```

Kết quả mong đợi: parser không báo lỗi, cây task hiện đúng dependency và log cả hai nhánh xuất hiện. Thử một input sai rồi kiểm tra xem validation có chặn hay không. Lệnh `dags test` chạy task thật, vì vậy dùng DAG lab này khi chỉ đang thử code.

<!-- nav:start -->
[← Trước: Context Engineering with ChatGPT](14-context-engineering-with-chatgpt.md) · [Tiếp theo: Bonus: Retrieval Augmented Generation (RAG) →](16-retrieval-augmented-generation.md)
<!-- nav:end -->
