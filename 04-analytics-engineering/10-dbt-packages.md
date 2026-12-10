---
video_url: https://www.youtube.com/watch?v=KfhUA9Kfp8Y
video_duration_seconds: 582
prev_url: 09-dbt-tests.md
next_url: 11-dbt-commands.md
---
# 10 · Cài và dùng gói dbt

Các gói dbt cung cấp macro và test có thể tái sử dụng. [packages.yml](taxi_rides_ny/packages.yml) nêu gói dự án dùng; lockfile giúp người khác cài lại cùng phiên bản.

~~~bash
dbt deps --profiles-dir .
~~~

Trong dự án Taxi, `dbt_utils.generate_surrogate_key` tạo khóa từ các thuộc tính đã chọn. Kiểm tra bộ cột có đúng định nghĩa một chuyến trước khi băm. `dbt_utils.unique_combination_of_columns` giúp kiểm tra grain của bảng tổng hợp nhiều cột.

**Bài tập**

Tìm chỗ dự án gọi hai macro trên, ghi lại các cột tham gia rồi giải thích vì sao khóa dùng cho fact khác khóa dùng cho mart. Nếu dbt không nhận macro, kiểm tra đã chạy `dbt deps` trong đúng thư mục dự án chưa.

[Tiếp theo: Các lệnh dbt](11-dbt-commands.md)
