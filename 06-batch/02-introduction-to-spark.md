---
video_url: https://www.youtube.com/watch?v=FhaqbEOuQ8U
video_duration_seconds: 407
prev_url: 01-introduction-to-batch-processing.md
next_url: 03-installing-spark.md
---
# 02 · Apache Spark giải quyết bài toán gì?

Spark tổ chức xử lý theo partition và phân phối task cho các tiến trình thực thi. PySpark là API Python cho Spark. Trong lab, chạy local để nhìn rõ cách đọc, biến đổi và ghi; cùng mô hình lập trình có thể áp dụng khi chạy trên nhiều executor.

Ví dụ: bạn có Parquet nhiều tháng trong RustFS và muốn tính tổng doanh thu theo ngày, điểm đón. Spark chỉ cần những cột phục vụ phép tính, có thể xử lý từng phần rồi hợp nhất kết quả. Trong Snowflake, nếu dữ liệu đã nằm sẵn trong bảng phân tích thì SQL trên kho cũng phù hợp. Hãy chọn nơi thực thi dựa trên vị trí dữ liệu và công việc cần làm.

**Bài tập**

Đánh dấu bước đọc, lọc, nhóm và ghi trong một pipeline. Chỉ ra bước nào có thể làm phát sinh di chuyển dữ liệu giữa các partition.

[Tiếp theo: Cài Spark](03-installing-spark.md)

<details>
<summary>Sơ đồ minh họa</summary>

![Ví dụ về quy trình xử lý dữ liệu với Spark](images/02-introduction-to-spark-02-data-processing-engine-whiteboard-redraw.png)

![Ví dụ về quy trình xử lý dữ liệu với Spark](images/02-introduction-to-spark-03-when-to-use-spark-whiteboard-redraw.png)

![Ví dụ về quy trình xử lý dữ liệu với Spark](images/02-introduction-to-spark-04-typical-workflow-whiteboard.png)

</details>
