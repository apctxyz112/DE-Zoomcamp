---
video_url: https://www.youtube.com/watch?v=dcHe5Fl3MF8
video_duration_seconds: 571
prev_url: ../05-data-platforms/README.md
next_url: 02-introduction-to-spark.md
---
# 01 · Xử lý dữ liệu theo lô

Xử lý theo lô nhận một tập dữ liệu có phạm vi hữu hạn. Ví dụ mỗi sáng tính số chuyến của ngày trước, hoặc mỗi tháng xây lại báo cáo doanh thu. Bài toán cần ba thông tin: dữ liệu của kỳ nào, bao giờ nguồn có đủ, và phải làm gì khi chạy lại.

| Ví dụ | Phạm vi dữ liệu | Dấu hiệu hoàn tất |
| --- | --- | --- |
| Báo cáo ngày | Một ngày theo giờ nghiệp vụ | Số dòng và tổng doanh thu khớp nguồn |
| Nạp bù lịch sử | Từng tháng bị thiếu | Mỗi tháng có đầu ra và run riêng |
| Ghi tổng hợp Spark | Một phân vùng Parquet | Có tệp đầu ra và kiểm tra được bằng SQL |

Airflow quản lý lịch và dependency. Spark xử lý DataFrame và Spark SQL. RustFS giữ dữ liệu theo đường dẫn và kỳ. Đến Module 7, dữ liệu Kafka đi liên tục và cần thêm event time, offset, checkpoint.

**Tự kiểm tra**

Chọn một bảng báo cáo của bạn, viết phạm vi đầu vào và khóa của đầu ra. Giải thích cách phát hiện một kỳ bị xử lý hai lần.

[Tiếp theo: Apache Spark](02-introduction-to-spark.md)

<details>
<summary>Sơ đồ minh họa</summary>

![Ví dụ về dữ liệu theo lô và theo luồng](images/01-introduction-to-batch-processing-01-batch-vs-streaming.png)

![Ví dụ về dữ liệu theo lô và theo luồng](images/01-introduction-to-batch-processing-02-streaming-example.png)

![Ví dụ về dữ liệu theo lô và theo luồng](images/01-introduction-to-batch-processing-07-batch-vs-streaming-share.png)

</details>
