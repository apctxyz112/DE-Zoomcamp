# Tự học Module 02 · Điều phối pipeline với Airflow

Bạn sẽ đi từ một lần chạy thủ công đến nạp bù theo tháng. Bài địa phương dùng PostgreSQL. Phần mở rộng giữ CSV trên RustFS, nạp Snowflake và chạy dbt. Các bài này dùng Airflow 2.10.3 trong repo.

## 1. Đọc Airflow theo ba lớp

| Lớp | Thành phần | Câu hỏi khi xảy ra lỗi |
| --- | --- | --- |
| Định nghĩa | File DAG, dependency, Params, timetable | Airflow đã nạp DAG và hiểu các bước chưa? |
| Điều phối | Scheduler, executor, cơ sở dữ liệu metadata | DAG Run có chưa, task đang chờ slot hay đã được chạy? |
| Dữ liệu | File, bucket RustFS, PostgreSQL Taxi, Snowflake | File đúng kỳ chưa, bảng ghi đủ chưa? |

Một **DAG** mô tả công việc và thứ tự. Một **DAG Run** là lần thực thi đồ thị. Một **Task Instance** là một task của một lần chạy cụ thể. **Scheduler** quyết định task nào chạy; **LocalExecutor** thực thi các tiến trình trong môi trường scheduler. **Webserver** cung cấp UI. `airflow-postgres` lưu metadata, còn `ny-taxi-postgres` lưu chuyến Taxi.

Duy trì hàm task nhỏ và có đầu vào/đầu ra rõ. Airflow đọc tệp DAG nhiều lần để dựng đồ thị; tránh tải file hay gọi API ngay ở cấp module Python. Đưa công việc đó vào task để lỗi nằm trong log đúng lần chạy.

## 2. Khởi động và quan sát một pipeline

Từ thư mục Module 2, tạo `.env` nếu chưa có theo [bài cài đặt](03-installing-airflow.md), sau đó chạy:

~~~bash
docker compose config --quiet
docker compose up -d --build airflow-webserver airflow-scheduler pgadmin
docker compose ps -a
docker compose exec airflow-scheduler airflow version
docker compose exec airflow-scheduler airflow dags list-import-errors
~~~

`airflow-init` có thể hiện `Exited (0)` vì nó đã hoàn thành công việc khởi tạo DB. UI mở được chưa chứng minh scheduler đang hoạt động. Nếu DAG chưa hiện, xem import errors và kiểm tra mount `/opt/airflow/dags`. Nếu DAG có nhưng task chờ lâu, xem log scheduler và trạng thái của các task upstream.

Trong UI, bật DAG `01_hello_world` và chạy thủ công một lần. Mở **Grid** để chọn run, **Graph** để xem dependency, **Log** để hiểu task đã làm gì. Sau đó chạy `03_getting_started_pipeline`; nó lấy dữ liệu từ API, xử lý mẫu bằng Python và truy vấn bằng DuckDB. Khi đến bước chuyển dữ liệu giữa task, đọc [bài TaskFlow chi tiết](airflow-thuc-hanh.md).

### Truyền dữ liệu và cấu hình

- **Params** là tham số của lần chạy, ví dụ `taxi`, `year`, `month`.
- **XCom** truyền kết quả nhỏ giữa task, ví dụ đường dẫn file hoặc object key. Các file CSV lớn được lưu thành file, dữ liệu đối tượng hoặc bảng.
- **Connection** hoặc biến môi trường cung cấp địa chỉ và thông tin xác thực. Không đưa mật khẩu vào Params, XCom hoặc log.
- Khi executor phân tán, hai task có thể chạy trên máy khác nhau. Một đường dẫn file nằm riêng trên worker sẽ không tự xuất hiện ở worker khác. Đường dẫn có thể dùng được nếu có volume chia sẻ; object key hữu ích khi nhiều tiến trình cùng đọc một bucket.

## 3. Chạy một tháng, kiểm chứng và chạy lại

Bật `04_postgres_taxi`, trigger với `{"taxi":"green","year":"2020","month":"01"}`. Luồng gồm tải/giải nén, nạp vào bảng trung gian, hợp nhất rồi dọn file. Trước khi chạy lại, ghi số liệu bằng câu lệnh sau trong PostgreSQL Taxi:

~~~sql
SELECT filename, COUNT(*) AS loaded_rows,
       COUNT(DISTINCT unique_row_id) AS distinct_keys
FROM public.green_tripdata
WHERE filename = 'green_tripdata_2020-01.csv'
GROUP BY filename;
~~~

Mở psql bằng:

~~~bash
docker compose exec ny-taxi-postgres psql -U root -d ny_taxi
~~~

Lần chạy lặp phải giữ số dòng và số khoá riêng nếu nội dung nguồn không đổi. Xem log bước nạp để xác nhận số dòng thêm ở lần lặp. **Idempotent** có nghĩa là lặp cùng đầu vào không làm kết quả thay đổi ngoài mong muốn. Nếu file cùng tên thay nội dung, chính sách INSERT khi khoá mới không tự xoá dòng đã biến mất khỏi nguồn. Lúc đó cần chính sách thay thế theo kỳ hoặc thiết kế khác.

Khoá băm trong lab được tạo từ một số thuộc tính chuyến đi. Kiểm tra độ phù hợp trước khi xem đó là định danh chính thức cho dữ liệu thật. Không mở đồng thời hai quy trình ghi chung bảng trung gian nếu chưa có cơ chế điều phối để tránh ghi đè.

## 4. Lịch, retry, clear và backfill

DAG lịch tháng của Green chạy theo mốc 09:00 UTC ngày 1. Ví dụ khoảng từ **01/01/2019 09:00** đến **01/02/2019 09:00** đại diện cho tháng 01. Run theo lịch có thể được tạo sau mốc cuối. Code dùng `data_interval_start` để dựng tên file; nếu dùng ngày chạy thực tế, chạy bù hôm nay sẽ tải sai tháng. Logical date đại diện cho đầu khoảng với timetable trong repo.

| Tình huống | Cơ chế phù hợp |
| --- | --- |
| Mạng lỗi tạm thời ở lần tải | Retry của cùng Task Instance |
| Run cũ có lỗi đã sửa, giữ đúng input | Clear task lỗi và các task downstream cần chạy lại |
| Run cần thay Params đầu vào | Trigger một run mới |
| Tháng lịch sử chưa có run | Backfill theo mốc của timetable |
| Muốn scheduler tự tạo những run đã bỏ qua | Cấu hình catchup và kiểm tra khoảng thời gian |

DAG tập dùng `catchup=False` và giới hạn lịch lịch sử. Thử nạp bù đúng một tháng trong terminal:

~~~bash
docker compose exec airflow-scheduler airflow dags backfill -s 2019-02-01T09:00:00+00:00 -e 2019-02-01T09:00:00+00:00 05_postgres_taxi_scheduled
~~~

Kiểm tra log tải đúng `green_tripdata_2019-02.csv` rồi đổi tên file trong câu SQL ở phần 3 để đối chiếu. Với một dải dài, làm theo [bài lịch và backfill](08-scheduling-and-backfills.md). `retries=2` cho tối đa ba lần thử tính cả lần đầu. Tăng retry không giúp với sai schema hoặc 404 vì tên tệp không tồn tại.

Nếu file tạm đã dọn, clear riêng task nạp có thể gặp FileNotFoundError. Clear từ bước tải trong lần chạy phù hợp hoặc trigger lại đúng bộ tham số.

## 5. So sánh đường local với đường kho dữ liệu

| Bước | Local | Kho dữ liệu |
| --- | --- | --- |
| Nguồn | CSV nén từ GitHub Releases | Cùng dữ liệu |
| Sau khi tải | File tạm trong môi trường Airflow | File tạm rồi lưu bản nguồn trong RustFS |
| Tải vào đích | COPY và MERGE trong PostgreSQL | PUT vào Internal Stage, COPY và MERGE trong Snowflake |
| Biến đổi phân tích | Truy vấn SQL trực tiếp trong lab | dbt dựng staging và marts |
| Đối chứng | Tên file, số hàng, số khoá | Object key, kết quả COPY, bảng RAW và kiểm thử dbt |

Chỉ khi đường local đã rõ mới mở [RustFS và Snowflake](10-setup-minio-and-snowflake.md). Chạy DAG kiểm tra kết nối trước khi upload file; UI xanh chỉ xác nhận Airflow đi hết các bước theo điều kiện đã định. Dùng SQL hoặc Console RustFS để xác nhận đầu ra thực tế.

### Bài nghiệm thu có đáp án

1. PostgreSQL không đổi số dòng khi chạy lại, nhưng task tải vẫn chạy. Điều này hợp lý. Task vẫn tải và COPY dữ liệu vào trung gian, còn MERGE bỏ qua khoá đã có.
2. Tháng 01 và 03 có dữ liệu, tháng 02 trống. Dùng backfill tháng 02 theo logical date của timetable. Dùng câu SQL đối chứng để xác nhận đúng filename.
3. Webserver mở nhưng mọi task không chạy. Kiểm tra scheduler, trạng thái pause và dependency. Sau đó mới kiểm tra nguồn dữ liệu nếu task thật sự đã chạy và có lỗi.

[Tài liệu Dag Runs của Airflow](https://airflow.apache.org/docs/apache-airflow/2.10.3/core-concepts/dag-run.html) · [Quay lại mục lục](README.md) · [Sang Snowflake](../03-data-warehouse-snowflake/tu-hoc.md)
