---
video_url: https://www.youtube.com/watch?v=ti3aC1m3rE8
video_duration_seconds: 850
prev_url: 04-first-look-at-spark.md
next_url: 06-preparing-taxi-data.md
---
# 05 · Chọn cột, lọc và biến đổi DataFrame

Dùng hàm có sẵn của Spark để bộ tối ưu dễ phân tích kế hoạch. Ví dụ từ một DataFrame taxi:

~~~python
from pyspark.sql import functions as F

valid = (
    trips.select("PULocationID", "tpep_pickup_datetime", "total_amount")
    .filter(F.col("PULocationID").isNotNull())
    .withColumn("pickup_date", F.to_date("tpep_pickup_datetime"))
)
valid.printSchema()
valid.explain()
valid.show(5)
~~~

`select()` giảm số cột, `filter()` loại bản ghi theo điều kiện và `withColumn()` tạo hoặc thay cột. `count()`, `show()` và `write` thực thi công việc. UDF Python phù hợp khi không có hàm dựng sẵn, nhưng cần kiểm tra chi phí và kiểu đầu ra.

**Bài tập**

Thêm điều kiện theo ngày. Trước và sau khi lọc, kiểm tra số dòng và một giá trị bị loại.

[Tiếp theo: Chuẩn bị dữ liệu taxi](06-preparing-taxi-data.md)
