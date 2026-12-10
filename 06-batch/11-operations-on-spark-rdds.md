---
video_url: https://www.youtube.com/watch?v=Bdu-xIrF3OM
video_duration_seconds: 1453
prev_url: 10-joins-in-spark.md
next_url: 12-spark-rdd-mappartition.md
---
# 11 · Xử lý dữ liệu với RDD

RDD là tập dữ liệu phân tán cấp thấp. DataFrame thường phù hợp hơn khi dữ liệu có schema, còn RDD giúp quan sát rõ biến đổi từng phần tử và kiểu giao tiếp giữa partition.

~~~python
pairs = spark.sparkContext.parallelize([(1, 5.0), (1, 2.0), (2, 4.0)], 2)
result = pairs.reduceByKey(lambda left, right: left + right).collect()
print(sorted(result))
~~~

Kết quả là `[(1, 7.0), (2, 4.0)]`. `map()` thay đổi từng phần tử, `filter()` giữ phần tử thỏa điều kiện, `reduceByKey()` cộng kết quả theo khóa. `collect()` đưa dữ liệu về driver nên dùng trên tập nhỏ.

**Bài tập**

Viết phép tính giống nhau bằng DataFrame và RDD. So kết quả và chỉ ra phiên bản nào mô tả được schema.

[Notebook RDD](code/08_rdds.ipynb) · [Tiếp theo: Xử lý theo partition](12-spark-rdd-mappartition.md)

![Ví dụ biến đổi cặp khóa và giá trị của RDD](images/11-operations-on-spark-rdds-02-map-key-value-whiteboard.png)
