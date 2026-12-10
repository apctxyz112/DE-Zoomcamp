---
prev_url: 01-what-is-workflow-orchestration.md
next_url: 03-installing-airflow.md
---
# Bài 02: What is Apache Airflow?

## 1. Giới thiệu Apache Airflow

**Apache Airflow** (ban đầu được phát triển tại Airbnb năm 2014 và trở thành dự án top-level của Apache Software Foundation) là nền tảng điều phối workflow mã nguồn mở tiêu chuẩn trong ngành Data Engineering.

Triết lý cốt lõi của Airflow là **"Workflows as Code"** (định nghĩa quy trình bằng mã nguồn Python):
- **Linh hoạt tuyệt đối**: Mọi thứ đều là Python — bạn có thể dùng vòng lặp `for`, điều kiện `if/else`, gọi hàm từ module dùng chung, hoặc tạo DAG động.
- **Kiểm soát phiên bản (Git-friendly)**: Code DAG nằm trong Git, có thể review Pull Request, chạy linter và unit test như phần mềm thông thường.
- **Hệ sinh thái khổng lồ**: Hàng trăm **Providers** chính thức kết nối tới PostgreSQL, Snowflake, AWS/MinIO, Google Cloud, dbt, Spark, Docker...

## 2. Kiến trúc bên trong Apache Airflow

Trong Docker Compose của module này, bạn sẽ thấy 4 thành phần chính của Airflow:

```mermaid
flowchart TB
  User["Người dùng (Web Browser)"] -->|HTTP :8080| Web["Airflow Webserver"]
  Web <-->|Đọc/Ghi trạng thái| MetaDB[("Metadata DB\n(PostgreSQL 16)")]
  Sched["Airflow Scheduler"] <-->|Đọc DAG & Lập lịch| MetaDB
  Sched -->|Thực thi Task\n(LocalExecutor)| Workers["Task Processes"]
  DAGs["Thư mục ./dags/ & ./scripts/"] -->|Mount Volume| Web
  DAGs -->|Mount Volume| Sched
```

- **Metadata Database (`airflow-postgres`)**: Lưu toàn bộ lịch sử chạy DAG, trạng thái từng Task, Variables, Connections, XCom và thông tin người dùng.
- **Scheduler (`airflow-scheduler`)**: "Bộ não" của Airflow. Liên tục quét thư mục `dags/`, kiểm tra lịch chạy, tạo `DAG Run` và đẩy các Task đủ điều kiện vào hàng đợi thực thi.
- **Webserver (`airflow-webserver`)**: Cung cấp giao diện Web UI tại `http://localhost:8080` để bạn bật/tắt DAG, trigger thủ công, xem biểu đồ Graph/Grid/Gantt và đọc log.
- **Executor (`LocalExecutor`)**: Trong Docker Compose này ta dùng `LocalExecutor` — Scheduler trực tiếp sinh các tiến trình con song song trên cùng container để chạy Task, rất gọn nhẹ cho máy cá nhân nhưng vẫn hỗ trợ chạy song song nhiều task cùng lúc (khác với `SequentialExecutor` chỉ chạy từng task một).

## 3. So sánh Apache Airflow vs Kestra (Bản gốc của khóa học)

| Đặc điểm | Kestra (Bản gốc) | Apache Airflow (Hệ sinh thái mới) |
| :--- | :--- | :--- |
| **Ngôn ngữ định nghĩa** | YAML (Declarative) | **Python** (Code-first, TaskFlow API) |
| **Cách thêm Workflow** | Copy/Paste trên Web UI hoặc gọi API import | Đặt file `.py` vào thư mục `dags/`, Scheduler tự nhận diện |
| **Truyền dữ liệu giữa Task** | `outputs.<task_id>.<key>` | **XCom** (tự động khi trả về giá trị từ `@task`) |
| **Tham số đầu vào** | `inputs:` trong YAML | `params={...}` với `Param(...)` trong `@dag` |
| **Cấu hình mặc định** | `pluginDefaults:` | `default_args={...}` |
| **Trình chạy dữ liệu lớn** | Thường đẩy ra container ngoài hoặc JDBC plugin | Gọi Python SDK / Hook / `BashOperator` / `dbt` |

## 4. Tài liệu tham khảo
- [Apache Airflow Official Docs](https://airflow.apache.org/docs/)
- [Airflow Architecture Overview](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/overview.html)

<!-- nav:start -->
[← Trước: What is Workflow Orchestration?](01-what-is-workflow-orchestration.md) · [Tiếp theo: Installing Airflow →](03-installing-airflow.md)
<!-- nav:end -->
