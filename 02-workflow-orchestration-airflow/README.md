# Module 2 · Điều phối quy trình với Airflow

**[Bắt đầu với tài liệu tự học](tu-hoc.md).** Đọc theo thứ tự, làm bài thực hành và đối chiếu với phần nghiệm thu. Mục lục bên dưới dùng để tra cứu từng bài.

Bạn sẽ lấy dữ liệu NYC Taxi, nạp một tháng vào PostgreSQL, chạy bù khi thiếu dữ liệu, rồi lặp lại trên Snowflake và kiểm tra bảng phân tích bằng dbt. Mỗi bài có ví dụ, thao tác thực hành và dấu hiệu để tự kiểm tra. Bắt đầu ở bài 01 nếu bạn mới học data engineering. Nếu đang mở nhầm Airflow của dự án cũ trên Windows, xem thẳng [bài 03, mục mở đúng cổng](03-installing-airflow.md#4-mở-đúng-airflow-khi-windows-đã-chiếm-8080).

## Học theo thứ tự của Zoomcamp

| Bài | Bài thực hành hoặc kết quả cần thấy |
| --- | --- |
| [01 · Workflow orchestration là gì?](01-what-is-workflow-orchestration.md) | Tách một script thành task, đặt dependency và biết điều gì xảy ra khi bước giữa thất bại |
| [02 · Airflow là gì?](02-what-is-airflow.md) | Giải thích DAG chạy ở đâu, ai lên lịch, ai lưu trạng thái |
| [03 · Cài Airflow](03-installing-airflow.md) | Build image, đọc Compose và mở đúng UI trên Windows hoặc Codespaces |
| [04 · Khái niệm Airflow](04-airflow-concepts.md) | Chạy DAG Hello World, đổi Params và xem XCom |
| [05 · Điều phối Python](05-orchestrate-python-code.md) | Lấy pull count từ Docker Hub API, phân biệt lỗi HTTP với lỗi import |
| [06 · Pipeline nhập môn](06-getting-started-pipeline.md) | Extract JSON → lọc bằng Python → chạy SQL DuckDB |
| [07 · Nạp Taxi vào PostgreSQL](07-load-taxi-data-to-postgres.md) | Chạy `COPY` + `MERGE` và kiểm tra kết quả khi chạy lại |
| [08 · Lịch và backfill PostgreSQL](08-scheduling-and-backfills.md) | Đọc interval theo tháng, nạp bù và truy vấn một tháng bị thiếu |
| [09 · ETL và ELT](09-etl-vs-elt.md) | Truy vết một dòng dữ liệu qua PostgreSQL hoặc Snowflake |
| [10 · Cấu hình S3 và Snowflake](10-setup-minio-and-snowflake.md) | Tạo bucket, database, schema và Internal Stage bằng hai DAG |
| [11 · Nạp Taxi vào Snowflake](11-load-taxi-data-to-snowflake.md) | Kiểm tra object, staged file, bảng tháng và bảng RAW |
| [12 · Lịch, backfill cả hai loại Taxi và dbt](12-schedule-and-backfill-full-dataset.md) | Backfill kho dữ liệu, dựng staging/mart và chạy data tests |
| [13 · Vì sao dùng AI cho workflow?](13-why-ai-for-workflows.md) | Kiểm tra AI đề xuất dependency, retry và xử lý dữ liệu đúng mục đích |
| [14 · Context Engineering](14-context-engineering-with-chatgpt.md) | So sánh prompt thiếu bối cảnh và prompt có version, file, đầu ra |
| [15 · Thực hành AI hỗ trợ viết DAG](15-ai-assisted-airflow-development.md) | Đề xuất một thay đổi nhỏ, đọc diff và kiểm tra Airflow import |
| [16 · RAG với Ollama và DuckDB](16-retrieval-augmented-generation.md) | So sánh câu trả lời với release notes gốc |
| [17 · Đưa lên cloud](17-deploy-to-the-cloud.md) | Mô tả dịch vụ, lưu trữ, quyền và cách đồng bộ DAG ở production |
| [18 · Gỡ lỗi và bài tổng kết](18-additional-resources.md) | Tìm nguyên nhân qua log, kiểm tra SQL và giải thích cách chạy bù |

[Docker từ đầu qua Airflow, PostgreSQL và Codespaces](docker-thuc-hanh.md) là bài thực hành đi kèm bài 03. Đọc lại các mục network và volume khi tới bài 06, 07, 10 và 16.

[Airflow từ DAG đầu tiên đến vận hành](airflow-thuc-hanh.md) là bài thực hành mở rộng của bài 04 và 08. Bạn sẽ tự viết một DAG, quan sát retry, sửa lỗi rồi chạy lại cùng một task instance.

Tài liệu học song song: [Module 2 của Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/7cd81ea554641cb389204a509a1273f58ca8e33b/02-workflow-orchestration/README.md).

Service Compose mang tên `rustfs`, có alias DNS `minio`. Các biến hiện có dùng tiền tố `MINIO_*`. Image chạy thực tế là **RustFS**, được gọi qua thư viện Python `minio` bằng giao thức S3.

## Bắt đầu sau khi clone repo

Trong terminal ở Codespaces:

```bash
cd 02-workflow-orchestration-airflow
cp -n .env.example .env
docker compose config --quiet
docker compose up -d --build airflow-webserver airflow-scheduler pgadmin
docker compose ps -a
```

Ở Windows local, tạo `.env` bằng PowerShell theo [bài 03](03-installing-airflow.md) rồi dùng cùng các lệnh Docker. Trong Codespaces, mở cổng 8080 qua tab **Ports**. Tên đăng nhập lab của Airflow là `airflow` / `airflow`. Chạy các bài 01–09 với stack này. Chỉ bật `rustfs` ở bài 10 và `ollama` ở bài 16. Snowflake cần tài khoản và có thể sử dụng credits. Học với một tháng Green trước.

## Tìm mã nguồn theo từng bước xử lý

- [docker-compose.yml](docker-compose.yml), [Dockerfile](Dockerfile), [requirements.txt](requirements.txt) và [.env.example](.env.example) giải thích service, image, thư viện và cấu hình.
- [dags/](dags/) chứa khai báo workflow và dependency. Airflow nhận diện DAG bằng `dag_id`, tên file Python có thể khác.
- [scripts/taxi_utils.py](scripts/taxi_utils.py) chứa phần tải CSV, nạp từng hệ thống và SQL. [scripts/rag_utils.py](scripts/rag_utils.py) giữ logic gọi Ollama, chunk và tìm kiếm.
- [dbt_project/](dbt_project/) định nghĩa nguồn, staging, marts và tests. Chủ đề được học tiếp ở Module Analytics Engineering.

**Chuẩn hoàn thành:** Tự khởi động stack trong đúng terminal, giải thích đường đi từ trình duyệt tới container, kiểm tra hai lần nạp cùng một file bằng SQL, backfill một tháng thiếu, rồi theo dõi dữ liệu từ object đến bảng phân tích. [Bài 18 có bài tổng kết](18-additional-resources.md#bài-tổng-kết-module).
