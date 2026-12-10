# Data Engineering Zoomcamp · Lộ trình thực hành bằng tiếng Việt

Từ một tệp dữ liệu taxi, bạn sẽ xây dựng pipeline có thể nạp dữ liệu, chạy lại khi lỗi, xử lý lịch sử và đưa số liệu đã kiểm tra lên Power BI. Mỗi module có bài đọc, thao tác thực hành và dấu hiệu để tự kiểm chứng kết quả.

**Nếu mới bắt đầu, hãy làm [Module 1](01-docker-terraform/README.md) trước.** Bạn chỉ cần kiến thức Python và SQL cơ bản. Những bài đầu chạy bằng Docker và PostgreSQL. Tài khoản Snowflake chỉ cần khi đến phần kho dữ liệu, còn Power BI Desktop dùng ở phần báo cáo.

## Lộ trình học theo thứ tự

| Module | Bạn sẽ làm gì? | Kết quả cần kiểm tra |
| --- | --- | --- |
| [01 · Docker, PostgreSQL và Terraform](01-docker-terraform/README.md) | Đóng gói script Python, chạy PostgreSQL và pgAdmin, tạo một kho RustFS bằng Terraform | Truy vấn được bảng taxi và giải thích đường đi từ container đến cơ sở dữ liệu |
| [02 · Điều phối với Airflow](02-workflow-orchestration-airflow/README.md) | Viết DAG, đọc log, cấu hình retry và nạp bù một tháng dữ liệu | Chạy xanh trong Airflow và SQL xác nhận lần nạp lại không tăng số dòng |
| [03 · Kho dữ liệu với Snowflake](03-data-warehouse-snowflake/README.md) | Giữ Parquet trong RustFS, dùng Internal Stage để nạp vào Snowflake và so sánh chi phí quét | Kiểm tra được tệp trên kho, số dòng trong bảng và thông tin trong Query Profile |
| [04 · Biến đổi và kiểm thử dữ liệu với dbt](04-analytics-engineering/README.md) | Dựng staging, intermediate, marts rồi kết nối Power BI | dbt báo kết quả kiểm thử và số liệu dashboard khớp với SQL |
| [05 · Vận hành pipeline báo cáo](05-data-platforms/README.md) | Điều phối hai nguồn taxi và chờ dbt chạy xong trước khi công bố mart | Theo dõi được run chính, run con và lỗi ở từng bước |
| [06 · Xử lý theo lô với Spark](06-batch/README.md) | Đọc dữ liệu từ RustFS, nhóm theo ngày/điểm đón, ghi Parquet và nạp kết quả vào Snowflake | Đối chiếu số lượt chuyến và tổng tiền theo ngày |
| [07 · Xử lý luồng với Kafka và Flink](07-streaming/README.md) | Gửi sự kiện, đọc Kafka, xử lý theo cửa sổ thời gian và lưu raw vào RustFS | Quan sát offset, checkpoint và tệp dữ liệu sau khi ghi |
| [Dự án cuối khóa](projects/huong-dan-du-an.md) | Tự chọn bài toán theo lô hoặc theo luồng rồi xây dashboard | Có mã chạy lại được, truy vấn đối chứng và một tình huống phục hồi lỗi |

## Dữ liệu đi qua hệ thống thế nào?

~~~mermaid
flowchart TD
    S["Nguồn dữ liệu"]
    B["Theo lô · Python, dlt, Airflow, Spark"]
    F["Theo luồng · Kafka, Flink"]
    R["RustFS · kho tệp dữ liệu"]
    W["Snowflake · kho dữ liệu phân tích"]
    D["dbt · mô hình và kiểm thử"]
    P["Power BI · báo cáo"]
    S --> B --> R
    S --> F --> R
    R --> W --> D --> P
~~~

RustFS lưu tệp qua giao thức S3. Snowflake lưu các bảng phục vụ truy vấn. Airflow quản lý lịch và trạng thái công việc. Spark và Flink thực thi xử lý dữ liệu. Đường dẫn tệp, tên bảng và mã lần chạy là ba thông tin bạn có thể dùng để lần theo một bộ dữ liệu.

## Bắt đầu trên Windows hoặc Codespaces

Trong terminal **Codespaces**, hoặc Bash trong WSL với Docker Desktop đang chạy, mở thư mục gốc của repo. Dùng Docker Compose v2.24 trở lên và chạy:

```bash
bash scripts/zoomcamp up
```

Lệnh này tạo các file `.env` còn thiếu từ mẫu, khởi động các stack hiện có của Module 1, 2, 3 và 7, tải hai model Ollama và mở container `lab` chứa dbt, Spark và Java. Module 5 dùng lại Airflow của Module 2. Lần chạy đầu cần tải image, thư viện và model. Các lần sau dùng lại dữ liệu trong volume và model đã tải.

| Thành phần | Cổng trên máy chạy Docker |
| --- | --- |
| PostgreSQL và pgAdmin Module 1 | 5432 và 8085 |
| Airflow, PostgreSQL taxi và pgAdmin Module 2 | 8080, 5433 và 8086 |
| RustFS Module 2 | 9000 (API), 9001 (console) |
| Airflow và RustFS Module 3 | 18080, 19000 (API), 19001 (console) |
| API mô hình Module 3 và Ollama Module 2 | 8501 và 11434 |
| Kafka, Flink và PostgreSQL Module 7 | 9092, 8081 và 5434 |

Trong Codespaces, mở các giao diện từ tab **Ports**. pgAdmin dùng tên service PostgreSQL và cổng `5432` bên trong Docker. Nếu Windows mở nhầm dự án khác ở `localhost:8080`, dùng URL forwarded của Codespace hiện tại. [Hướng dẫn cổng Docker và Codespaces](02-workflow-orchestration-airflow/docker-thuc-hanh.md)

Điền thông tin Snowflake một lần trong `.env` **ở thư mục gốc**. Nếu dùng key pair, đặt file trong `secrets/` ở thư mục gốc và điền đường dẫn trong container, ví dụ `/opt/airflow/secrets/snowflake_key.p8`. Chạy lại lệnh `up` để áp dụng cấu hình. Nếu bạn đã đặt cấu hình riêng cho từng module, có thể tiếp tục dùng các file `.env` tại chỗ. Biến đã điền ở `.env` gốc được ưu tiên. [Mẫu cấu hình chung](.env.example) · [Cấu hình Snowflake và RustFS](02-workflow-orchestration-airflow/10-setup-minio-and-snowflake.md)

| Buổi học | Cách vào môi trường đã khởi động |
| --- | --- |
| Module 1 · Docker và Terraform | Dùng PostgreSQL/pgAdmin đã mở. Chạy các lệnh build, ingest và Terraform theo bài thực hành. |
| Module 2, 3 và 5 · Airflow | Mở đúng giao diện theo cổng ở trên, rồi trigger DAG theo bài. Các bài Snowflake cần tài khoản và warehouse. |
| Module 4 · dbt | Từ repo gốc chạy `docker compose exec -w /workspace/04-analytics-engineering/taxi_rides_ny lab bash`, rồi chạy `dbt deps`, `dbt debug`, `dbt build`. Mở Power BI Desktop trên Windows khi đến phần báo cáo. |
| Module 6 · Spark | Từ repo gốc chạy `docker compose exec -w /workspace/06-batch lab bash`, rồi chạy `spark-submit` theo bài với thông tin RustFS đã truyền vào container. |
| Module 7 · Kafka và Flink | Từ `07-streaming/code` chạy `docker compose exec client python src/producers/producer.py` sau khi tạo topic theo bài. Các lệnh `docker compose exec jobmanager` vẫn dùng để submit Flink job. |

Kiểm tra hoặc dừng cả môi trường từ repo gốc:

```bash
bash scripts/zoomcamp status
bash scripts/zoomcamp stop
```

`stop` giữ lại container và volume. Nếu học riêng từng module, dùng hướng dẫn Compose ở đầu module đó. Các ví dụ khởi động riêng dùng cổng mặc định của module, còn bảng trên áp dụng khi dùng lệnh chung.

Học xong mỗi bài, lưu lại **lệnh đã chạy**, **dấu hiệu thành công** và **một lỗi bạn đã tự xử lý**. Với Snowflake, bắt đầu bằng một tháng dữ liệu và kiểm tra warehouse trước khi chạy bù hàng loạt.

## Tài liệu tham khảo

- [Khóa học gốc của DataTalksClub](https://github.com/DataTalksClub/data-engineering-zoomcamp)
- [Danh sách video bài giảng](https://www.youtube.com/playlist?list=PL3MmuxUbc_hJed7dXYoJw8DoCuVHhGEQb)
- [Workshop nạp dữ liệu với dlt](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/cohorts/2026/workshops/dlt.md)
