---
video_url: https://www.youtube.com/watch?v=lT4fmTDEqVk
video_duration_seconds: 726
prev_url: 06-dbt-models.md
next_url: 08-documentation.md
---
# 07 · Nạp bảng tra cứu và tái sử dụng SQL

Seed là tệp CSV nhỏ, thay đổi ít, được quản lý cùng mã nguồn. Dự án dùng seed để ánh xạ loại thanh toán và khu vực taxi. Kiểm tra khóa của bảng tra cứu là duy nhất trước khi nối để tránh nhân dòng.

Macro là đoạn Jinja tạo SQL. Ví dụ, [macro tính thời lượng](taxi_rides_ny/macros/get_trip_duration_minutes.sql) nhận cột đón và trả khách. dbt mở rộng biểu thức lúc biên dịch; Snowflake tính kết quả khi chạy SQL.

~~~bash
dbt seed --profiles-dir .
dbt build --select +int_trips --profiles-dir .
~~~

Xem SQL đã biên dịch trong `target/compiled/` nếu kết quả macro khác mong đợi. Dùng seed cho danh mục gọn. Khi bảng tra cứu lớn hoặc thay đổi thường xuyên, nên nạp từ một nguồn dữ liệu có quy trình cập nhật riêng.

[Tiếp theo: Viết tài liệu cho model](08-documentation.md)
