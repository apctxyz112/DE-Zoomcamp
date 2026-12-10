---
prev_url: 14-context-engineering-with-chatgpt.md
next_url: 16-retrieval-augmented-generation.md
---
# Bài 15: AI-Assisted Airflow DAG Development

## 1. Làm rõ khác biệt giữa Kestra và Apache Airflow

Ở phiên bản gốc của khóa học, Kestra có tính năng **AI Copilot** gắn sẵn ngay trong Web UI (nút ✨) để sinh YAML flow từ một ô chat.

**Thực tế về Apache Airflow:**
Apache Airflow (bao gồm bản `2.10.4`) **không có tính năng AI Copilot tích hợp sẵn trong Web UI**. Lý do đến từ triết lý thiết kế: Airflow xem DAG là **mã nguồn Python (Workflows as Code)** được viết trong IDE (như VS Code), kiểm soát bằng Git và kiểm thử qua CLI/CI, chứ không phải viết trực tiếp trên trình duyệt.

Vì vậy, trong hệ sinh thái Airflow, chúng ta áp dụng quy trình **AI hỗ trợ phát triển DAG trên IDE / Terminal kết hợp Context Engineering & Kiểm thử CLI**.

## 2. Quy trình 4 bước viết Airflow DAG với AI

### Bước 1: Dùng mẫu Context Prompt chuẩn cho dự án này
Mỗi khi cần AI (ChatGPT, Claude, Gemini hoặc Ollama local) viết một DAG mới cho repo này, hãy copy mẫu prompt sau:

```text
Bạn là Senior Data Engineer. Hãy viết 1 file Python DAG cho hệ thống sau:
- Orchestrator: Apache Airflow 2.10.4 (Python 3.11), dùng TaskFlow API (@dag, @task).
- Quy ước: dùng `schedule=...`, `catchup=False`, `default_args` có `retries=2`.
- Hạ tầng sẵn có:
  1. PostgreSQL (`ny-taxi-postgres`), thư viện `psycopg2`
  2. MinIO (`MINIO_ENDPOINT`), thư viện `minio`
  3. Snowflake (`SNOWFLAKE_ACCOUNT`), thư viện `snowflake-connector-python` (nạp qua Internal Stage + PUT + COPY INTO)
  4. Helper dùng chung: `scripts/taxi_utils.py`
- Bảo mật: Không hardcode mật khẩu/key, đọc toàn bộ qua `os.getenv(...)`.
- Yêu cầu nghiệp vụ: [Mô tả pipeline bạn muốn xây dựng tại đây]
```

### Bước 2: Chạy thử với Ollama Local (Miễn phí 100%, không cần API Key trả phí)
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

<!-- nav:start -->
[← Trước: Context Engineering with ChatGPT](14-context-engineering-with-chatgpt.md) · [Tiếp theo: Bonus: Retrieval Augmented Generation (RAG) →](16-retrieval-augmented-generation.md)
<!-- nav:end -->
