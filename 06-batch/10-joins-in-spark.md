---
video_url: https://www.youtube.com/watch?v=lu7TrqAWuH4
video_duration_seconds: 1025
prev_url: 09-groupby-in-spark.md
next_url: 11-operations-on-spark-rdds.md
---
# 10 · Nối bảng chuyến với bảng khu vực

Khi bổ sung tên khu vực vào bảng chuyến, khóa nối phải có kiểu và ý nghĩa tương thích. Nếu bảng tra cứu lặp ID, một chuyến có thể thành nhiều dòng.

~~~python
from pyspark.sql import functions as F

lookup = zones.select(F.col("LocationID").alias("PULocationID"), "Zone")
enriched = trips.join(F.broadcast(lookup), on="PULocationID", how="left")
enriched.explain()
~~~

`LEFT` giữ chuyến thiếu khu vực. Broadcast giúp executor nhận một bản của bảng nhỏ và có thể tránh shuffle bảng lớn. Dùng gợi ý broadcast sau khi xác nhận kích thước dữ liệu hợp lý. Với hai bảng lớn, xem kế hoạch để hiểu các stage sắp xếp và trao đổi dữ liệu.

**Tự kiểm tra**

Đếm dòng trước/sau phép nối, tìm ID lặp trong lookup, và đếm số chuyến không có tên khu vực.

[Tiếp theo: RDD](11-operations-on-spark-rdds.md)
