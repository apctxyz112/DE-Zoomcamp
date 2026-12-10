# Dự án cuối khóa · Từ nguồn dữ liệu đến dashboard

**Mục tiêu ví dụ:** theo dõi số chuyến và doanh thu taxi theo tháng, khu vực đón và loại xe. Viết câu hỏi KPI trước khi chọn công cụ.

| Đường đi | Đầu ra |
| --- | --- |
| Batch: NYC Taxi → Python/dlt → Airflow hoặc Spark → RustFS | Prefix raw và Parquet với tháng, file nguồn và số dòng |
| Streaming: producer → Kafka → Flink → RustFS; Spark xử lý raw khi cần | Topic, offset/checkpoint và prefix của một run |
| RustFS → Snowflake Internal Stage → bảng RAW hoặc STAGING | File được nạp và số dòng đúng theo kỳ |
| Snowflake → dbt → Power BI | Model truy vết được, data test và dashboard có số liệu khớp |

## Các bước và tiêu chí hoàn thành

1. Chọn một nguồn có schema tài liệu và bắt đầu với một tháng hoặc một capture ngắn. Nêu grain của dữ liệu, ví dụ mỗi bản ghi là một chuyến.
2. Tái tạo pipeline bằng lệnh trong README dự án. Ghi Docker host, cổng UI, tên bucket, prefix và vùng schema Snowflake. Với batch, chạy [DAG báo cáo tháng](../05-data-platforms/README.md) làm mẫu. Với streaming, lưu [sự kiện qua Flink](../07-streaming/kafka-flink-rustfs.md) rồi đọc prefix bằng Spark.
3. Kiểm tra chất lượng: đếm dòng theo tháng, quy định null, xác định khóa, thử chạy lại có chủ đích. Mô tả cách xử lý bản ghi trễ hoặc lần nạp lại. Nộp SQL và output kiểm tra.
4. Tạo ít nhất hai model dbt, một staging và một mart phục vụ câu hỏi đã đặt. Dùng test `not_null` và test uniqueness đúng grain. Nếu build riêng từ output Spark, khai báo bảng kết quả Snowflake làm dbt source.
5. Tạo trang báo cáo Power BI có xu hướng theo thời gian, bộ lọc nghiệp vụ và ít nhất hai KPI. Đối chiếu một giá trị trên báo cáo với query SQL. Nộp ảnh dashboard hoặc file Power BI cùng hướng dẫn refresh.
6. Ghi lại một tình huống lỗi đã mô phỏng, bằng chứng trong log và cách phục hồi. Ghi chi phí hoặc tài nguyên cần thiết cho môi trường học, ví dụ Snowflake warehouse và RAM của Flink.

| Bằng chứng | Câu hỏi cần trả lời |
| --- | --- |
| Sơ đồ và README | Giai đoạn nào chạy từ đâu, dùng thành phần nào? |
| Airflow Grid hoặc Flink UI | Một run hoặc checkpoint nào chứng minh dữ liệu đã chạy? |
| Object key và SQL kiểm chứng | Dữ liệu nằm ở đâu, có mấy dòng và khóa nào giữ tính đúng? |
| dbt tests và Power BI | Chỉ số cuối có khớp SQL, chạy lại có thay đổi ngoài dự kiến không? |

[Sổ tay Power BI](../04-analytics-engineering/snowflake-power-bi.md) · [Bài Spark vào Snowflake](../06-batch/16-spark-output-snowflake.md)

## Minh chứng tối thiểu cho một dự án chạy lại được

| Cần ghi trong README dự án | Ví dụ |
| --- | --- |
| Cách chạy từ một bản clone mới | Lệnh, biến cần đặt, thư mục chạy và file đầu vào mẫu |
| Phạm vi và grain | Green tháng 01/2020, một chuyến trên mỗi dòng RAW |
| Dấu hiệu hoàn tất | Object key, mã run, số hàng và truy vấn đối chứng |
| Cách nạp lại | Chạy hai lần cùng bộ tham số rồi so số dòng và khoá |
| Một lỗi đã thử | Nguồn không tồn tại, sai cổng hoặc test dbt thất bại, kèm cách khoanh vùng |
| Ảnh báo cáo và truy vấn kiểm chứng | Cùng tháng, cùng loại xe và cùng khu vực |

Làm theo một nhánh end-to-end trước khi mở rộng. Với nhánh theo lô, dùng [Airflow local](../02-workflow-orchestration-airflow/tu-hoc.md), [Snowflake](../03-data-warehouse-snowflake/tu-hoc.md) rồi [dbt và Power BI](../04-analytics-engineering/tu-hoc.md). Với nhánh luồng, dùng [Kafka/Flink](../07-streaming/tu-hoc.md) và [Spark](../06-batch/tu-hoc.md) để chuyển raw JSON thành Parquet trước khi đưa vào kho.
