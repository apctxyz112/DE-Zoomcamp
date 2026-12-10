---
prev_url: 04-airflow-concepts.md
next_url: 06-getting-started-pipeline.md
---
# Bài 05 · Điều phối mã Python bằng Airflow

## 1. Thực thi Python trong Airflow

Airflow chạy hàm Python được khai báo bằng `@task` khi task instance đến lượt thực thi.

Trong module này, mọi thư viện cần thiết (`requests`, `duckdb`, `minio`, `snowflake-connector-python`, `psycopg2-binary`, `dbt-snowflake`) đã được cài đặt sẵn trong custom image thông qua [`Dockerfile`](Dockerfile) và [`requirements.txt`](requirements.txt). Nhờ vậy:
- Task dùng package đã cài lúc build image.
- Webserver và scheduler dùng cùng cấu hình image.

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

## Mổ xẻ một request HTTP

`requests.get(url, timeout=30)` gửi HTTP GET trong container scheduler. `raise_for_status()` phát hiện lỗi HTTP, còn `response.json()` giải mã response body. Đặt timeout để một endpoint chậm không giữ worker vô thời hạn. Hai retry nghĩa là tối đa ba lần thử kể cả lần đầu. Output dictionary tự qua XCom, và `report_stats(collect_stats())` tạo dependency ngay khi parse DAG.

Chạy một run với `{"image_name": "apache/airflow"}`. Vào task `collect_stats`, đối chiếu log với XCom, rồi vào `report_stats` kiểm tra giá trị đã nhận. Mở run khác với một namespace/repo giả để quan sát HTTP error. Nếu lỗi import `requests`, Airflow chưa tạo được DAG và bạn phải kiểm tra image. Nếu import ổn nhưng lỗi HTTP 404, task đã chạy và cần kiểm tra URL hoặc Params.

<!-- nav:start -->
[← Các khái niệm cốt lõi của Airflow](04-airflow-concepts.md) · [Pipeline đầu tiên với REST API, Python và DuckDB →](06-getting-started-pipeline.md)
<!-- nav:end -->
