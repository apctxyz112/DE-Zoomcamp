# Tự học Module 06 · Xử lý theo lô với Apache Spark

Bạn sẽ đọc schema và kế hoạch Spark, đo tác động của shuffle, xử lý một tháng Taxi, ghi Parquet vào RustFS và đối chiếu kết quả sau khi nạp Snowflake. Học với tập mẫu nhỏ trước, sau đó mới dùng dữ liệu nhiều tháng.

## 1. Từ câu lệnh Python đến công việc phân tán

PySpark là API Python; Spark SQL và DataFrame biểu diễn kế hoạch truy vấn. **Driver** lập kế hoạch và điều phối. **Executor** chạy task. **Partition** là đơn vị dữ liệu mà task xử lý. Chế độ `local[2]` thuận tiện để học bằng một máy; nó vẫn minh họa partition và kế hoạch nhưng chưa phản ánh đầy đủ tải trên mạng của cụm thật.

Một **transformation** như `select`, `filter` hoặc `groupBy` mô tả bước biến đổi. **Action** như `show`, `count` hoặc `write` yêu cầu Spark thực hiện. Vì vậy lỗi file hoặc kiểu cột có thể chỉ xuất hiện ở action. `explain()` giúp xem kế hoạch dự kiến, còn Spark UI cho biết stage và task đã thực thi ra sao.

## 2. Ví dụ nhỏ có kết quả để đối chiếu

Cài môi trường theo [bài cài Spark](03-installing-spark.md). Trong Python của môi trường đó:

~~~python
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.master("local[2]").appName("taxi-self-study").getOrCreate()
rides = spark.createDataFrame(
    [("A", 12.5), ("B", 8.0), ("A", 3.5), ("B", None)],
    ["zone", "amount"],
)
out = rides.groupBy("zone").agg(
    F.count("*").alias("trips"),
    F.count("amount").alias("known_amount"),
    F.sum("amount").alias("revenue"),
)
out.explain()
out.orderBy("zone").show()
spark.stop()
~~~

| zone | trips | known_amount | revenue |
| --- | --- | --- | --- |
| A | 2 | 2 | 16.0 |
| B | 2 | 1 | 8.0 |

Trong tiền tệ nghiệp vụ, chọn số thập phân có precision và scale phù hợp. Ví dụ trên dùng kiểu đơn giản để đọc kết quả. Khi kéo code đến hàng triệu bản ghi, hạn chế `collect()` vì nó đưa mọi hàng về driver. Dùng `show(10)`, thống kê theo khoá hoặc ghi ra storage.

## 3. Shuffle, join và kích thước file

| Thao tác | Tác động thường gặp | Đo bằng gì? |
| --- | --- | --- |
| Chọn cột hoặc lọc đơn giản | Giảm dữ liệu cần đọc/gửi | `explain()`, số hàng sau lọc |
| `groupBy` | Gộp theo khoá qua shuffle | `Exchange`, shuffle read/write |
| Join hai bảng lớn | Có thể cần shuffle/sắp xếp | Kế hoạch vật lý và stage |
| Broadcast bảng nhỏ | Gửi lookup nhỏ tới executor | `BroadcastHashJoin`, kích thước lookup |
| `repartition` | Đổi số partition, thường phát sinh shuffle | Số task và lượng dữ liệu chuyển |
| `coalesce` khi giảm partition | Gộp partition, có thể giảm trao đổi | Số file và độ lệch kích thước |

Thử nhóm theo `PULocationID`. Nếu một khu vực có lượng chuyến lớn vượt trội, một nhóm task có thể lâu hơn các task còn lại. Đo độ lệch trước khi tối ưu. Khi ghi kho tệp, quá nhiều file nhỏ làm tăng metadata và số kết nối đọc; quá ít file lớn làm giảm tính song song. Không chọn `coalesce(1)` cho toàn bộ kho chỉ để dễ nhìn kết quả.

### Bài tập join có đáp án

Nếu lookup có hai dòng cùng `LocationID=2`, nối LEFT sẽ tạo hai bản sao của mọi chuyến có điểm đón 2. Đếm `groupBy("LocationID").count()` của lookup và giải quyết trùng khoá trước khi nối. So số dòng fact trước/sau. Nếu cần giữ chuyến chưa ánh xạ thì LEFT JOIN phù hợp, và hãy đếm nhóm chưa có tên khu vực.

## 4. Đọc và ghi RustFS qua S3A

Bắt đầu từ file Parquet của Module 3, đường dẫn đối tượng theo dạng `parquet/yellow_2024/yellow_tripdata_2024-01.parquet`. Chuẩn bị endpoint RustFS, biến S3 và thư viện Hadoop theo [bài S3A](13-spark-rustfs.md), rồi chạy job có sẵn. Đây là lệnh từ máy chạy Docker, sau khi đã đặt biến xác thực:

~~~bash
spark-submit --master 'local[2]' --packages org.apache.hadoop:hadoop-aws:3.3.4 code/spark_rustfs.py   --input s3a://nyc-taxi-lake/parquet/yellow_2024/yellow_tripdata_2024-01.parquet   --output s3a://nyc-taxi-lake/parquet/batch/zone-daily/2024-01-study
~~~

Chạy từ thư mục `06-batch`. S3A config tách URI đối tượng khỏi endpoint HTTP; đổi cổng host không đòi đổi tên bucket trong URI. Container cùng mạng có thể dùng hostname dịch vụ, còn Spark trên terminal host dùng endpoint được publish. Đặt dependency `hadoop-aws` cùng phiên bản Hadoop của bản PySpark. Không ghi credential vào notebook hoặc câu lệnh khi chụp ảnh log.

Kiểm tra prefix output có part file và đọc lại Parquet bằng Spark. Job tổng hợp theo ngày đón và mã khu vực. Kiểm tra các lượt không có giá trị ở những cột khoá bị bỏ theo logic của [script](code/spark_rustfs.py). Ghi một đường dẫn phiên bản mới cho mỗi thử nghiệm sau để tránh lẫn hai bản kết quả.

## 5. Kiểm chứng kết quả và bàn giao sang kho

Chọn một ngày và một khu, đếm độc lập trên dữ liệu đầu vào bằng cùng điều kiện hợp lệ. So với `trip_count`. Sau đó đưa kết quả Parquet vào Snowflake theo [bài nạp kết quả](16-spark-output-snowflake.md) và chạy truy vấn đối chiếu trong Snowflake.

| Lỗi | Kiểm tra trước |
| --- | --- |
| Thiếu Java gateway | JDK 17, đường dẫn Java và môi trường Python |
| Lớp S3A không tồn tại | Package Hadoop đúng phiên bản, log tải JAR |
| S3 trả AccessDenied | Credential/endpoint, tên bucket và path-style |
| DataFrame rỗng | Phạm vi ngày, timezone, kiểu cột và path nguồn |
| Tổng SQL lệch Spark | Cùng phiên bản output, cùng tập file và cách xử lý NULL |

**Hoàn thành khi:** Có một kế hoạch thể hiện shuffle, một prefix Parquet, và phép đối chứng một ngày/khu vực từ nguồn đến Snowflake. Nếu làm thêm Module 7, đọc đúng prefix JSON của một run Flink bằng chế độ `--source-format json` và ghi kết quả vào một prefix khác.

[Tối ưu Spark SQL](https://spark.apache.org/docs/3.5.3/sql-performance-tuning.html) · [Quay lại mục lục](README.md) · [Sang Kafka và Flink](../07-streaming/tu-hoc.md)
