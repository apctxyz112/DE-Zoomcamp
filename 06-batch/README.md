# Module 06 · Xử lý theo lô với Apache Spark

**[Bắt đầu với tài liệu tự học](tu-hoc.md).** Đọc theo thứ tự, làm bài thực hành và đối chiếu với phần nghiệm thu. Mục lục bên dưới dùng để tra cứu từng bài.

**Kết quả**

đọc một tháng Taxi từ RustFS bằng Spark, tổng hợp theo ngày và điểm đón, ghi lại Parquet rồi đối chiếu với Snowflake. Các bài đầu dùng dữ liệu mẫu nhỏ để quan sát kế hoạch và shuffle trước khi truy cập kho.

## Danh sách bài học

1. [Xử lý dữ liệu theo lô](01-introduction-to-batch-processing.md)
2. [Apache Spark giải quyết bài toán gì?](02-introduction-to-spark.md)
3. [Cài Spark và chạy phép thử đầu tiên](03-installing-spark.md)
4. [Tạo SparkSession, đọc dữ liệu và xem kế hoạch](04-first-look-at-spark.md)
5. [Chọn cột, lọc và biến đổi DataFrame](05-spark-dataframes.md)
6. [Chuẩn bị dữ liệu Yellow và Green Taxi](06-preparing-taxi-data.md)
7. [Truy vấn Spark SQL](07-sql-with-spark.md)
8. [Driver, executor và các giai đoạn xử lý](08-anatomy-of-a-spark-cluster.md)
9. [Tổng hợp theo nhóm và chi phí shuffle](09-groupby-in-spark.md)
10. [Nối bảng chuyến với bảng khu vực](10-joins-in-spark.md)
11. [Xử lý dữ liệu với RDD](11-operations-on-spark-rdds.md)
12. [Dùng mapPartitions để xử lý nhiều dòng một lần](12-spark-rdd-mappartition.md)
13. [Spark đọc và ghi Parquet trong RustFS](13-spark-rustfs.md)
14. [Chạy thử Spark với master và worker local](14-creating-a-local-spark-cluster.md)
15. [Đưa kết quả Spark vào Snowflake](16-spark-output-snowflake.md)

## Cách học

Bắt đầu bằng [cài Spark](03-installing-spark.md). Chạy Spark local để đọc DataFrame và SQL. Hai bài RDD và bài cụm standalone có thể học sau khi đã chạy được [Spark với RustFS](13-spark-rustfs.md). Bài S3A dùng kho của Module 3.

**Bài thực hành cuối:** So tổng theo ngày của đầu ra Spark với bảng Snowflake. Ghi lại input, phiên bản output và truy vấn kiểm tra để một người khác có thể lặp lại.

[Mã Spark](code/) · [Sang Module 7](../07-streaming/README.md)
