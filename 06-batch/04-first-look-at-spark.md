---
video_url: https://www.youtube.com/watch?v=r_Sf6fCB40c
video_duration_seconds: 1094
prev_url: 03-installing-spark.md
next_url: 05-spark-dataframes.md
---
# 04 · Tạo SparkSession, đọc dữ liệu và xem kế hoạch

~~~python
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[2]").appName("taxi-lab").getOrCreate()
trips = spark.createDataFrame([(1, 12.5), (2, 8.0), (1, 3.5)], ["pickup_zone", "fare"])
report = trips.groupBy("pickup_zone").sum("fare")
report.explain()
report.show()
spark.stop()
~~~

`groupBy()` mô tả biến đổi; `show()` kích hoạt xử lý. Kết quả là điểm 1 có tổng `16.0`, điểm 2 có tổng `8.0`. Khi SparkSession còn mở, Spark UI local thường ở cổng 4040. Trong Codespaces, mở qua tab **Ports**.

Khi đọc CSV thật, truyền schema rõ ràng. Nếu để kiểu mặc định rồi cộng trường tiền, phép tính có thể ép kiểu ngầm. Với tệp lớn, thử trên vài dòng trước, rồi ghi Parquet để giữ schema ở đầu ra.

[Notebook kết nối](code/03_test.ipynb) · [Notebook PySpark đầu tiên](code/04_pyspark.ipynb) · [Tiếp theo: Biến đổi DataFrame](05-spark-dataframes.md)

![Các phần dữ liệu được giao cho Spark xử lý](images/04-first-look-at-spark-04-partitions-slides.png)
