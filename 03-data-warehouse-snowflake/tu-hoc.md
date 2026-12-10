# Tự học Module 03 · RustFS và kho dữ liệu Snowflake

Bài chính là tải một tháng Yellow Taxi năm 2024, xác nhận bản Parquet trên RustFS, nạp vào Snowflake và giải thích Query Profile. Phần học máy ở cuối là một nhánh độc lập sau khi đã hiểu đường đi của dữ liệu.

## 1. Ba nơi lưu trữ có vai trò riêng

| Thành phần | Bạn lưu gì? | Cách kiểm tra |
| --- | --- | --- |
| RustFS | File Parquet và metadata đối tượng | Console port 19001, tên bucket, object key và dung lượng |
| Snowflake Internal Stage | Bản file chờ nạp vào bảng | `LIST @stage/prefix/` |
| Bảng Snowflake | Hàng đã nạp, có kiểu dữ liệu và truy vấn được bằng SQL | `COUNT(*)`, phạm vi ngày, Query Profile |

**Warehouse** trong Snowflake là tài nguyên tính toán. **Database** chứa **schema**; schema tổ chức bảng, view, stage và file format. **Role** quyết định có quyền sử dụng các đối tượng và warehouse hay không. Vì vậy, tài khoản xác thực được vẫn có thể không truy vấn được bảng hoặc không chạy SQL do thiếu quyền.

Ví dụ, `s3://nyc-taxi-lake/parquet/yellow_2024/yellow_tripdata_2024-01.parquet` chỉ ra một object. `@NYC_TAXI_DB.STAGING.TAXI_STAGE/yellow_2024/` chỉ ra một nơi giữ file trong Snowflake. `NYC_TAXI_DB.CORE.YELLOW_TRIPDATA_2024_NON_CLUSTERED` là một bảng SQL. Ba đường dẫn mô tả ba bản ở ba đoạn khác nhau của pipeline.

## 2. Đọc Parquet và xác nhận bản nguồn

CSV tổ chức theo dòng, cần parse dấu phân tách và kiểu. Parquet tổ chức dữ liệu theo cột trong các row group và có lưu schema. Một phép tính dùng ngày đón và tiền có thể đọc các cột đó thay vì toàn bộ bảng. Định dạng Parquet là định dạng tệp; nó vẫn cần một engine như DuckDB, Spark hoặc Snowflake để chạy phép tính.

[Mã ingest](scripts/ingest_dlt_minio.py) giữ ba đường dẫn:

- `raw/yellow_2024/` lưu bản nguồn.
- `bronze/yellow_2024/ingest_date=.../` lưu bản thêm thông tin file nguồn và thời điểm nạp.
- `parquet/yellow_2024/` phục vụ luồng nạp kho và Spark. Trong repo, prefix này chứa bản Parquet nguồn.
- dlt ghi manifest kiểm toán vào DuckDB cục bộ. Tên file, số dòng và dung lượng giúp xem lần nạp đã xử lý gì. Manifest ghi nối tiếp nên nhiều dòng cùng tên file có thể đại diện cho nhiều lần nạp.

Trong thư mục Module 3, làm [bài chạy lần đầu](README.md#chạy-lần-đầu). Chọn `TAXI_MONTHS=01`, xác nhận có đúng file tháng 01 trước khi chạy DAG nạp Snowflake. Nếu bucket đã có các tháng khác, DAG nạp theo prefix năm có thể lấy cả các file đó. Kiểm tra prefix đang có gì trước khi so số dòng. Giữ lại tên file và log từ DAG ingest.

### Thử lọc một tệp trước khi dùng warehouse

Nếu đã tải file về local và có DuckDB ở môi trường Python của Module 3, có thể kiểm tra số dòng bằng:

~~~bash
python -c "import duckdb; print(duckdb.sql(\"SELECT count(*) FROM read_parquet('yellow_tripdata_2024-01.parquet')\").fetchall())"
~~~

Chạy từ nơi có tệp hoặc thay đường dẫn. Đối chiếu với `row_count` trong log manifest. Khi số dòng khác, trước tiên kiểm tra tệp có đúng tên/kỳ hay không và có đang đọc nhiều file bằng mẫu wildcard hay không.

## 3. Theo đường tải RustFS → Snowflake

Airflow truy cập RustFS nội bộ bằng `rustfs:9000`. Hàm nạp tải object xuống file tạm, dùng Snowflake connector để `PUT` file lên Internal Stage, rồi chạy `COPY INTO`. Snowflake Cloud không thể tự phân giải hostname Compose cục bộ đó. Trong lab, connector đứng giữa hai hệ thống.

Trong Snowsight, dùng đúng tài khoản, role và cấu hình mặc định nếu bạn chưa đổi tên tài nguyên:

~~~sql
SELECT CURRENT_ROLE(), CURRENT_WAREHOUSE();

LIST @NYC_TAXI_DB.STAGING.TAXI_STAGE/yellow_2024/;

SELECT 'staging' AS layer, COUNT(*) AS loaded_rows
FROM NYC_TAXI_DB.STAGING.YELLOW_TRIPDATA_2024
UNION ALL
SELECT 'core', COUNT(*)
FROM NYC_TAXI_DB.CORE.YELLOW_TRIPDATA_2024_NON_CLUSTERED
UNION ALL
SELECT 'warehouse', COUNT(*)
FROM NYC_TAXI_DB.DATA_WAREHOUSE.YELLOW_TRIPDATA_2024_CLUSTERED;
~~~

Trong luồng hiện tại, CORE và bảng clustered lấy toàn bộ STAGING. Các số đếm kỳ vọng bằng nhau sau một lần thành công. Code Module 3 tạo lại bảng trên prefix năm và COPY lại; nó minh hoạ nạp lại toàn bộ trong lab. Đừng chạy vào tên bảng nghiệp vụ đang được dashboard sử dụng nếu chưa có quy trình công bố phù hợp. Đường ELT của Module 2 dùng một quy trình MERGE riêng để nạp theo kỳ.

| Dấu hiệu | Kiểm tra tiếp |
| --- | --- |
| Không có file trên stage | Object key, đường dẫn file tạm, log PUT và quyền stage |
| Có file trên stage, chưa có bảng | Kết quả COPY, tên file format, tên schema, quyền tạo bảng |
| Số dòng cao hơn kỳ vọng | Số file trong prefix năm và phạm vi ngày lọc |
| Lỗi tenant hoặc xác thực | Account identifier, role, phương thức xác thực được cho phép và vị trí tệp khoá trong container |

## 4. Đo truy vấn có kiểm soát

Micro-partition là đơn vị lưu trữ Snowflake tự quản lý. Metadata của chúng giúp bộ tối ưu bỏ qua phần dữ liệu không phù hợp điều kiện lọc. Clustering key có thể cải thiện việc bỏ qua phân vùng cho một số bộ lọc lặp lại, nhưng hiệu quả phải đo trên dữ liệu, và duy trì clustering có chi phí.

So cùng truy vấn trên hai bảng CORE và DATA_WAREHOUSE. Chỉ đổi tên bảng trong `FROM`:

~~~sql
SELECT COUNT(*) AS trips,
       SUM("total_amount") AS amount
FROM NYC_TAXI_DB.CORE.YELLOW_TRIPDATA_2024_NON_CLUSTERED
WHERE "tpep_pickup_datetime" >= '2024-01-10'::TIMESTAMP_NTZ
  AND "tpep_pickup_datetime" < '2024-01-11'::TIMESTAMP_NTZ;
~~~

Dùng cùng warehouse, vai trò, bộ lọc và tập dữ liệu. Trong Query Profile ghi **partitions scanned**, **partitions total**, **bytes scanned** và thời gian thực thi. Nếu muốn quan sát lần thực thi mà không dùng lại kết quả truy vấn đã lưu, có thể dùng `ALTER SESSION SET USE_CACHED_RESULT = FALSE;` trong phiên thử và đặt lại sau. Các loại cache và tải đồng thời vẫn có thể ảnh hưởng thời gian.

**Bài tập có đáp án.** Cả hai bảng trả số chuyến bằng nhau nhưng số partition quét chênh lệch. Đây là kết quả hợp lý nếu phân bố dữ liệu khác nhau. Ngược lại, số chuyến khác nhau thì trước tiên kiểm tra chúng có chứa cùng các hàng hay không, chưa thể dùng thời gian truy vấn để đánh giá clustering. Một bộ dữ liệu thử quá nhỏ có thể không cho khác biệt đáng kể.

## 5. Phần ứng dụng học máy

Đọc [bài huấn luyện](05-machine-learning-with-snowflake.md) khi đã xác minh bảng đầu vào. **Feature** là biến có sẵn tại thời điểm dự đoán; **target** là giá trị cần học. Với dự đoán tiền tip, kiểm tra mọi feature có thực sự biết trước khi dự đoán. Nếu chia tập huấn luyện và đánh giá, giữ dữ liệu đánh giá độc lập. Với ứng dụng theo thời gian, cân nhắc dùng dữ liệu kỳ sau để đánh giá và ghi rõ cách chia.

So mô hình với đường cơ sở, ví dụ dự đoán mọi chuyến bằng tiền tip trung vị của tập train. **MAE** có cùng đơn vị với target nên dễ diễn giải. **RMSE** phạt mạnh sai số lớn. Xem sai số theo loại chuyến hoặc nhóm giá trị thiếu, thay vì chỉ giữ một số tổng. [Bài FastAPI](06-deploying-a-machine-learning-model.md) hướng dẫn kiểm tra schema input và kết quả HTTP sau khi lưu mô hình.

**Hoàn thành khi:** Có object key, danh sách file trên stage, số dòng ba tầng và một ảnh Query Profile. Giải thích vì sao một truy vấn lọc ngày có thể quét ít phân vùng hơn, và khi nào nên giữ thiết kế đơn giản.

[Micro-partition trong Snowflake](https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions) · [Quay lại mục lục](README.md) · [Sang dbt](../04-analytics-engineering/tu-hoc.md)
