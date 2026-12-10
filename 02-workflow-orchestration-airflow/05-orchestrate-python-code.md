---
prev_url: 04-airflow-concepts.md
next_url: 06-getting-started-pipeline.md
---
# Bài 05: Orchestrate Python Code

## 1. Thực thi Python trong Airflow

Khác với Kestra cần cấu hình `io.kestra.plugin.scripts.python.Script` và đóng gói lại trong YAML, Apache Airflow chạy Python trực tiếp dưới dạng native code.

Trong module này, mọi thư viện cần thiết (`requests`, `duckdb`, `minio`, `snowflake-connector-python`, `psycopg2-binary`, `dbt-snowflake`) đã được cài đặt sẵn trong custom image thông qua [`Dockerfile`](Dockerfile) và [`requirements.txt`](requirements.txt). Nhờ vậy:
- Task chạy cực nhanh (không mất thời gian `pip install` lại mỗi lần thực thi).
- Môi trường đồng bộ 100% giữa các lần chạy.

## 2. Phân tích [`dags/dag_02_python_dockerhub.py`](dags/dag_02_python_dockerhub.py)

DAG `02_python_dockerhub` minh họa cách gọi một REST API bên ngoài bằng `requests` và truyền kết quả qua XCom:

1. **Task `collect_stats`**:
   - Nhận tham số `image_name` từ `context["params"]["image_name"]` (mặc định `"apache/airflow"`).
   - Gửi HTTP GET tới `https://hub.docker.com/v2/repositories/{image_name}/`.
   - Kiểm tra lỗi HTTP bằng `response.raise_for_status()` (nếu mạng lỗi hoặc 404/500, Airflow sẽ tự động retry tối đa 2 lần theo `default_args`).
   - Trả về dictionary `{"image": image_name, "downloads": downloads}`.
2. **Task `report_stats(stats: dict)`**:
   - Nhận trực tiếp dictionary từ XCom của `collect_stats` và ghi ra log.

```python
# Kết nối task và truyền XCom chỉ trong 1 dòng:
report_stats(collect_stats())
```

> [!IMPORTANT]
> **Giới hạn của XCom:** XCom lưu dữ liệu dưới dạng serialized trong PostgreSQL Metadata DB. Chỉ dùng XCom cho dữ liệu nhỏ (< vài KB như số đếm, đường dẫn file, trạng thái). Với file CSV hàng trăm MB, luôn lưu ra đĩa hoặc MinIO rồi chỉ truyền **đường dẫn (string)** qua XCom.

## 3. Thực hành & Kiểm tra kết quả

1. Trên Airflow UI, tìm DAG **`02_python_dockerhub`**, gạt nút **Unpause**.
2. Nhấn **Trigger DAG w/ config**, có thể giữ nguyên `"apache/airflow"` hoặc đổi sang `"minio/minio"`.
3. Vào task `report_stats` → **Logs**, bạn sẽ thấy dòng log tương tự:
   ```text
   INFO - Docker Hub stats -> Image: apache/airflow | Total Pulls: ...
   ```

<!-- nav:start -->
[← Trước: Airflow Concepts](04-airflow-concepts.md) · [Tiếp theo: Getting Started Pipeline →](06-getting-started-pipeline.md)
<!-- nav:end -->
