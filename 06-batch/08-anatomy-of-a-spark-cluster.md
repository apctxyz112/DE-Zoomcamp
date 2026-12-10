---
video_url: https://www.youtube.com/watch?v=68CipcZt7ZA
video_duration_seconds: 449
prev_url: 07-sql-with-spark.md
next_url: 09-groupby-in-spark.md
---
# 08 · Driver, executor và các giai đoạn xử lý

**Driver** xây kế hoạch và điều phối. **Executor** chạy task và xử lý partition. Spark chia một job thành các stage; tại điểm shuffle, dữ liệu phải được đổi nhóm trước khi stage sau chạy tiếp. Trong chế độ local, các vai trò vẫn có thể quan sát qua UI dù dùng cùng máy.

| Khi xem UI | Câu hỏi cần trả lời |
| --- | --- |
| Jobs | Action nào tạo job? |
| Stages | Stage nào đọc, stage nào shuffle? |
| Tasks | Có partition nào chậm vượt trội không? |
| SQL | Physical plan có Exchange, Sort hoặc Join nào? |

Thử `groupBy()` trên mẫu taxi rồi so kế hoạch với phép `select()` thuần. Nếu cần thử điểm khác nhau giữa driver và worker, sang [bài chạy cụm Spark local](14-creating-a-local-spark-cluster.md).

[Tiếp theo: Nhóm dữ liệu](09-groupby-in-spark.md)

<details>
<summary>Sơ đồ minh họa</summary>

![Cách Spark chia công việc giữa driver và executor](images/08-anatomy-of-a-spark-cluster-01-spark-submit-master.png)

![Cách Spark chia công việc giữa driver và executor](images/08-anatomy-of-a-spark-cluster-02-executors-failure.png)

![Cách Spark chia công việc giữa driver và executor](images/08-anatomy-of-a-spark-cluster-03-executors-pull-partitions.png)

![Cách Spark chia công việc giữa driver và executor](images/08-anatomy-of-a-spark-cluster-04-s3-gcs-instead-of-hdfs.png)

</details>
