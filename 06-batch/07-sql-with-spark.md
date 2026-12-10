---
video_url: https://www.youtube.com/watch?v=uAlp2VuZZPY
video_duration_seconds: 933
prev_url: 06-preparing-taxi-data.md
next_url: 08-anatomy-of-a-spark-cluster.md
---
# 07 · Truy vấn Spark SQL

Đăng ký DataFrame thành view tạm rồi dùng SQL để tổng hợp. View tạm thuộc SparkSession đang chạy.

~~~python
trips.createOrReplaceTempView("trips")
report = spark.sql("""
    SELECT service_type, DATE(pickup_datetime) AS pickup_date,
           COUNT(*) AS trip_count, SUM(total_amount) AS revenue
    FROM trips
    GROUP BY service_type, DATE(pickup_datetime)
""")
report.orderBy("pickup_date", "service_type").show(10)
~~~

Ví dụ giả định đã có DataFrame `trips` được chuẩn hóa ở bài 06. Kiểm tra dữ liệu âm và giá trị thiếu trước khi đặt định nghĩa doanh thu. `COUNT(*)` đếm dòng, `SUM` bỏ qua giá trị null.

**Thực hành**

Xem [notebook Spark SQL](code/06_spark_sql.ipynb) và [script có tham số](code/06_spark_sql.py). Thử thêm điểm đón vào grain rồi so tổng số chuyến với phiên bản theo ngày.

[Tiếp theo: Kiến trúc Spark](08-anatomy-of-a-spark-cluster.md)
