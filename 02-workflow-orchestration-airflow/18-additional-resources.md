---
prev_url: 17-deploy-to-the-cloud.md
next_url: README.md
---
# Bài 18 · Gỡ lỗi, tài liệu và bài tổng kết

Khi có lỗi, ghi lại DAG ID, run ID, task ID, lần thử, tháng dữ liệu và nơi chạy lệnh. Đọc thông báo lỗi đầu tiên của task rồi kiểm tra từ tầng gần nhất.

| Triệu chứng | Lệnh hoặc dấu hiệu cần xem | Cách xử lý |
| --- | --- | --- |
| `Cannot connect to the Docker daemon` | `docker version` thiếu phần Server | Windows local mở Docker Desktop. Codespaces dùng terminal remote và kiểm tra dev container có Docker |
| `minio refers to undefined volume minio_data` | `docker compose -f docker-compose.yml config --quiet`; xem `volumes:` gốc | Khôi phục khai báo `minio_data:` cùng cấp `services:`. Kiểm tra override và thư mục terminal |
| Windows mở Airflow của dự án cũ | Tab **Ports**, `docker compose port airflow-webserver 8080` | Mở đúng forwarded address hoặc URL Codespaces. Nếu chính host Docker bận cổng, đổi `AIRFLOW_WEB_PORT` |
| UI chưa chạy, `airflow-init` thoát khác 0 | `docker compose ps -a`, `docker compose logs --tail=100 airflow-init airflow-postgres` | Đọc lỗi migrate/đăng nhập DB. Kiểm tra Docker disk, credentials và volume DB hiện tại |
| UI chạy, DAG biến mất hoặc báo Broken DAG | `docker compose exec airflow-scheduler airflow dags list-import-errors` và xem files trong `/opt/airflow/dags` | Sửa lỗi Python, mount hoặc dependency. Build lại nếu đổi requirements |
| Task `queued` lâu | Log `airflow-scheduler`, DAG bị pause, số task/runs đang chạy | Kiểm tra scheduler/LocalExecutor, concurrency, RAM và pool |
| `connection refused` tới Postgres/S3 | Đọc host từ lỗi và kiểm tra `docker compose ps` | Task trong Compose dùng service DNS và cổng container, ví dụ `ny-taxi-postgres:5432` hoặc `minio:9000` |
| GitHub file trả 404 hoặc lỗi giải nén | URL, taxi và tháng trong log extract | Xác nhận file có trong Releases. Retry lỗi mạng. Đối chiếu schema nếu COPY vẫn sai sau khi tải lại |
| `COPY` Snowflake hoặc PostgreSQL lỗi | CSV header, số cột, định dạng số và câu lệnh nạp | Phân biệt nguồn lỗi, file tải thiếu và khác schema. Kiểm tra bảng đích trước khi chạy lại |
| Snowflake báo login/authorization | `06_env_and_connections_check`, role/warehouse/account trong Snowsight | Kiểm tra account identifier, chính sách xác thực và quyền. Xem [bài 10](10-setup-minio-and-snowflake.md) |
| dbt chạy nhưng bảng thiếu hoặc test đỏ | Mở `dbt_run` và `dbt_test`, xem RAW và tên schema | Kiểm tra volume mount project, state của cả hai nguồn và giá trị test cụ thể |
| Ollama không phản hồi hoặc hết RAM | `docker compose --profile ai ps`, `docker compose exec ollama ollama list` | Kéo đúng model. Dừng bằng `docker compose --profile ai stop ollama` sau khi học |

[Giải thích từng lệnh Docker](docker-thuc-hanh.md) · [Airflow 2.10.3](https://airflow.apache.org/docs/apache-airflow/2.10.3/) · [RustFS Docker](https://docs.rustfs.com/en/installation/container/docker) · [Snowflake COPY INTO](https://docs.snowflake.com/en/sql-reference/sql/copy-into-table)

## Thử tự phục hồi một run

1. Trong DAG `02_python_dockerhub`, trigger với image không tồn tại. Xem `collect_stats` bị lỗi HTTP, số lần retry và trạng thái của `report_stats`.
2. Trigger **run mới** với `apache/airflow`. Lỗi do Params của run cũ sẽ quay lại nếu chỉ clear run đó. Kiểm tra log đầu ra và XCom.
3. Với bài 08, nạp tháng 01 và 03, dùng SQL thấy chính xác tháng 02 thiếu rồi chạy bù. Ghi lại tên file, số dòng trước và sau, logical date và run ID.
4. Dừng stack bằng `docker compose down`, mở lại các service bài 03 và kiểm tra dữ liệu đã nạp. Kết quả còn trong named volume. Khi đã có dữ liệu cần giữ, hãy xác định volume và sao lưu trước khi cân nhắc reset.

## Bài tổng kết module

Tạo một ghi chú ngắn mô tả pipeline của bạn và đính kèm các kết quả kiểm tra.

- **Docker:** vẽ luồng từ trình duyệt tới webserver. Ghi cổng ở Windows, Codespace và container theo đúng môi trường đã dùng. Nêu khác nhau giữa `./dags` và `airflow_data`.
- **Điều phối:** chụp Grid run của một tháng Green Taxi và cho biết task nào tải, nạp, dọn file. Giải thích logical date, retry, clear và backfill bằng chính ví dụ này.
- **Chất lượng dữ liệu:** lưu truy vấn `COUNT(*)` theo filename trước và sau khi chạy lại. Kiểm tra trùng `unique_row_id`.
- **Warehouse:** nếu dùng Snowflake, đính kèm object key, `LIST @stage`, số dòng RAW và trạng thái dbt test. Nếu học local, dùng DuckDB bài 06 hoặc một SQL tổng hợp doanh thu tháng trong PostgreSQL để minh họa đầu ra tương đương về mục tiêu học tập.
- **Tình huống ở doanh nghiệp:** giải thích bạn sẽ báo lỗi, chống chạy chồng và cấp credentials cho scheduler như thế nào khi pipeline chạy định kỳ.

<!-- nav:start -->
[← Tùy chọn triển khai Airflow lên đám mây](17-deploy-to-the-cloud.md) · [Module 2 · Workflow Orchestration với Airflow](README.md)
<!-- nav:end -->
