---
video_url: https://www.youtube.com/watch?v=9qrDsY_2COo
video_duration_seconds: 908
prev_url: 08-anatomy-of-a-spark-cluster.md
next_url: 10-joins-in-spark.md
---
# 09 · Tổng hợp theo nhóm và chi phí shuffle

Khi tổng hợp theo điểm đón, Spark có thể tính kết quả từng phần trong mỗi partition, trao đổi dữ liệu theo khóa và hợp nhất kết quả. Khóa có tần suất rất cao có thể làm một task nặng hơn phần còn lại.

~~~python
from pyspark.sql import functions as F

report = trips.groupBy("PULocationID").agg(
    F.count("*").alias("trip_count"),
    F.sum("total_amount").alias("total_amount"),
)
report.explain()
report.orderBy(F.desc("trip_count")).show(10)
~~~

Tra `Exchange` trong kế hoạch và xem shuffle read/write ở Spark UI. `repartition()` có chi phí trao đổi dữ liệu, nên chỉ tăng hoặc đổi partition khi có bằng chứng cần làm.

**Bài tập**

Tạo một mẫu với nhiều chuyến ở cùng một điểm rồi xem số dòng theo khóa. Đối chiếu hiện tượng lệch dữ liệu với thời lượng task trong UI.

[Notebook nhóm và nối](code/07_groupby_join.ipynb) · [Tiếp theo: Nối dữ liệu](10-joins-in-spark.md)

![Cách nhóm dữ liệu làm phát sinh shuffle](images/09-groupby-in-spark-03-reshuffling-whiteboard.png)
