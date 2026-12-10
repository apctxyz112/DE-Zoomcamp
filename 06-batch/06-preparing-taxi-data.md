---
video_url: https://www.youtube.com/watch?v=CI3P4tAtru4
video_duration_seconds: 1529
prev_url: 05-spark-dataframes.md
next_url: 07-sql-with-spark.md
---
# 06 · Chuẩn bị dữ liệu Yellow và Green Taxi

Tên cột thời gian của Yellow bắt đầu bằng `tpep_`, Green dùng `lpep_`. Đưa các cột tương đương về cùng tên và kiểu trước khi ghép. Chuẩn hóa tháng theo thời điểm nghiệp vụ thay vì chỉ dựa vào tên tệp.

Bạn có thể dùng tệp mẫu của Module 3 trong RustFS, hoặc thử CSV cục bộ bằng [script tải dữ liệu](code/download_data.sh) và [notebook schema taxi](code/05_taxi_schema.ipynb). Chọn một tháng trước, đối chiếu header và xem khoảng thời gian thực tế.

~~~python
yellow = yellow.withColumnRenamed("tpep_pickup_datetime", "pickup_datetime")
green = green.withColumnRenamed("lpep_pickup_datetime", "pickup_datetime")
~~~

Sau khi chọn cùng tập cột, dùng `unionByName()` để ghép theo tên. Thêm loại dịch vụ trước khi ghép. Ghi Parquet để giữ schema và tạo dữ liệu đầu vào cho bài SQL.

**Tự kiểm tra**

Đếm số dòng theo loại trước và sau khi ghép. Kiểm tra schema ở đầu vào và đầu ra.

[Tiếp theo: Spark SQL](07-sql-with-spark.md)
