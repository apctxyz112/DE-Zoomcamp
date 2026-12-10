---
video_url: https://www.youtube.com/watch?v=k3uB2K99roI
video_duration_seconds: 1004
prev_url: 11-operations-on-spark-rdds.md
next_url: 13-spark-rustfs.md
---
# 12 · Dùng mapPartitions để xử lý nhiều dòng một lần

`mapPartitions()` truyền bộ lặp của cả partition vào hàm. Bạn có thể chuẩn bị một tài nguyên dùng chung cho nhiều dòng, ví dụ hàm chuyển đổi hoặc mô hình dự đoán nhẹ.

~~~python
def normalize_partition(rows):
    for zone, amount in rows:
        yield zone, float(amount)

normalized = pairs.mapPartitions(normalize_partition)
print(normalized.take(5))
~~~

Hàm cần trả về một bộ lặp. Tránh biến cả partition thành một danh sách lớn nếu có thể xử lý tuần tự. Spark có thể thử lại task khi lỗi, vì vậy thao tác có tác dụng bên ngoài cần được thiết kế để chạy lại an toàn. Nếu logic là lọc, chuẩn hóa cột hoặc SQL, ưu tiên DataFrame để kế hoạch có thể được tối ưu.

**Bài tập**

Đặt một giá trị kiểm tra trong dữ liệu giả và xem `take()` đọc thử bao nhiêu kết quả. Thử giải thích tại sao số lần khởi tạo tài nguyên gắn với partition.

[Tiếp theo: Đọc và ghi RustFS](13-spark-rustfs.md)

![Một lần gọi hàm trên mỗi partition](images/12-spark-rdd-mappartition-01-map-partitions-diagram.png)
