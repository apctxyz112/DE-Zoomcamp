# Module 03 · Kho dữ liệu với RustFS và Snowflake

**[Bắt đầu với tài liệu tự học](tu-hoc.md).** Đọc theo thứ tự, làm bài thực hành và đối chiếu với phần nghiệm thu. Mục lục bên dưới dùng để tra cứu từng bài.

Tải một tháng dữ liệu Yellow Taxi, kiểm tra tệp Parquet trong RustFS và nạp vào Snowflake. Sau đó truy vấn cùng dữ liệu ở hai bảng và dùng Query Profile để giải thích số phân vùng đã quét. Phần nâng cao huấn luyện mô hình dự đoán tiền tip và mở API dự đoán bằng FastAPI.

| Bài | Kết quả thực hành |
| --- | --- |
| [01 · Kho dữ liệu với Snowflake](01-data-warehouse-and-snowflake.md) | Nhìn được một tệp từ nguồn đến bảng |
| [02 · Phân vùng vi mô và clustering](02-micro-partitions-vs-clustering.md) | So sánh hai truy vấn với cùng điều kiện lọc |
| [03 · Thực hành tối ưu Snowflake](03-snowflake-best-practices.md) | Xem lượng dữ liệu quét, thời gian chạy và warehouse |
| [04 · Snowflake lưu và truy vấn dữ liệu thế nào?](04-internals-of-snowflake.md) | Giải thích việc bỏ qua các cột và phân vùng không cần đọc |
| [05 · Huấn luyện mô hình dự đoán](05-machine-learning-with-snowflake.md) | So sánh sai số và lưu mô hình |
| [06 · Triển khai mô hình bằng FastAPI](06-deploying-a-machine-learning-model.md) | Gửi một yêu cầu dự đoán và đọc kết quả |

## Luồng dữ liệu và các tệp cần xem

1. Python tải Parquet theo tháng. dlt lưu bản ghi theo dõi thời điểm và kết quả nạp. [Mã nạp dữ liệu](scripts/ingest_dlt_minio.py)
2. RustFS giữ tệp dưới các tiền tố `raw/`, `bronze/` và `parquet/` trong bucket `nyc-taxi-lake`.
3. Airflow tải đối tượng, dùng `PUT` để chuyển tệp vào Snowflake Internal Stage rồi `COPY INTO` bảng STAGING. [Mã nạp Snowflake](scripts/load_snowflake.py)
4. Bảng CORE và DATA_WAREHOUSE phục vụ phép so sánh. Bài Spark ở [Module 6](../06-batch/13-spark-rustfs.md) dùng tệp Parquet của module này. Bài dbt ở [Module 4](../04-analytics-engineering/snowflake-power-bi.md) dùng bảng RAW do Module 2 nạp.

## Chạy lần đầu

Trong terminal Codespaces hoặc terminal trên máy chạy Docker, chuyển vào thư mục `03-data-warehouse-snowflake`. Tạo `.env` từ [tệp mẫu](.env.example) nếu chưa có. Bash dùng `cp -n .env.example .env`; PowerShell dùng `if (!(Test-Path .env)) { Copy-Item .env.example .env }`. Điền tài khoản, người dùng, role, warehouse và thông tin xác thực Snowflake. Đặt `TAXI_MONTHS=01` để thử một tháng.

Khi dùng cặp khóa trong Airflow, đặt tệp PEM trong `secrets/` và cấu hình đường dẫn bên trong container, ví dụ `SNOWFLAKE_PRIVATE_KEY_PATH=/opt/airflow/secrets/snowflake_key.p8`. Nếu chạy script trên host, dùng đường dẫn của host. [Cấu hình xác thực Snowflake](../02-workflow-orchestration-airflow/10-setup-minio-and-snowflake.md#xác-thực-cho-scheduler)

~~~bash
docker compose config --quiet
docker compose up -d --build --remove-orphans
docker compose ps
~~~

| Dịch vụ | Cổng host mặc định | Tài khoản lab |
| --- | --- | --- |
| Airflow | 18080 | `airflow` / `airflow` |
| Giao diện RustFS | 19001 | `minioadmin` / `minioadmin` |
| API S3 của RustFS | 19000 | Dùng biến môi trường S3 trong `.env` |

Trong Compose, task gọi RustFS qua `rustfs:9000`. Trong terminal host, Python mặc định dùng `localhost:19000`. Với Codespaces, mở tab **Ports** để vào giao diện. Các DAG còn dùng tên định danh chứa `minio`, vì đó là tên đã khai báo trong mã.

Trong Airflow, chạy lần lượt:

1. `01_ingest_yellow_2024_minio` tải dữ liệu các tháng trong `TAXI_MONTHS`. Kiểm tra bucket và tệp Parquet.
2. `02_minio_to_snowflake_warehouse` nạp tệp vào Snowflake. Kiểm tra bảng STAGING, CORE và DATA_WAREHOUSE.
3. Tùy chọn, chạy `03_train_tip_model` và mở FastAPI bằng `docker compose --profile ml up -d ml-api`. Kiểm tra cổng 8501 và đường dẫn `/health`.

## Kiểm tra từng bước

| Tình huống | Kiểm tra đầu tiên |
| --- | --- |
| Có tệp local nhưng chưa có đối tượng RustFS | Kiểm tra biến `S3_*`, cổng và log tác vụ tải lên |
| Có đối tượng nhưng bảng Snowflake trống | Xem tác vụ `PUT`/ `COPY INTO`, role và warehouse |
| Số dòng CORE và DATA_WAREHOUSE khác nhau | Đối chiếu kỳ, tập tệp và câu SQL đã dùng để tạo bảng |
| Truy vấn clustering chạy nhanh hơn | So thêm số phân vùng quét và lượng byte đọc với cùng điều kiện lọc |

Truy vấn đối chứng nằm ở [tạo tài nguyên Snowflake](sql/01_snowflake_setup.sql), [phép thử kho dữ liệu](sql/02_snowflake_warehouse_demo.sql) và [bài kiểm tra số liệu](sql/03_snowflake_hw.sql). Các câu hỏi toàn bộ nửa đầu năm 2024 cần sáu tháng dữ liệu. Kết quả một tháng dùng để đối chiếu nguồn, tệp đã nạp và bảng cùng phạm vi.

### Thử riêng script Python

Tạo môi trường Python 3.11 và cài `requirements.txt`. Trong thư mục module:

~~~bash
python -m scripts.ingest_dlt_minio --dataset yellow --year 2024 --months 01 --skip-minio
python -m scripts.local_verify
~~~

Tham số `--skip-minio` chỉ dùng để kiểm tra bước tải và xử lý cục bộ. Muốn thử nối tới Snowflake, chạy nạp lại với RustFS đang mở và bỏ tham số đó, rồi dùng `python -m scripts.load_snowflake --dataset yellow --year 2024`. Có thể chạy kiểm thử bằng `python -m pytest -q tests`.

[Tiếp theo: Biến đổi và kiểm thử bằng dbt](../04-analytics-engineering/README.md)
