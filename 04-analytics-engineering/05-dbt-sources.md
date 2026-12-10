---
video_url: https://www.youtube.com/watch?v=7CrrXazV_8k
video_duration_seconds: 1095
prev_url: 04-dbt-project-structure.md
next_url: 06-dbt-models.md
---
# 05 · Khai báo bảng nguồn trên Snowflake

Bảng RAW được tạo bởi pipeline Airflow. dbt cần biết tên database, schema và bảng để truy cập. [sources.yml](taxi_rides_ny/models/staging/sources.yml) khai báo nguồn logic `raw`.

~~~sql
select tpep_pickup_datetime, total_amount
from {{ source('raw', 'yellow_tripdata') }}
~~~

Với cấu hình lab, nguồn được trỏ đến `NYC_TAXI_DB.RAW.YELLOW_TRIPDATA`. Thay database hoặc schema bằng biến môi trường khi tài khoản của bạn dùng tên khác. Trong Snowsight, dùng cùng role với dbt và chạy `SELECT COUNT(*)` trên cả hai bảng Green và Yellow để kiểm tra quyền và dữ liệu.

Freshness đo độ cũ của cột thời gian đã cấu hình. Với dữ liệu taxi lịch sử, thời điểm chuyến đi có thể luôn cũ dù lần nạp vừa thành công. Khi vận hành thật, chọn trường phản ánh thời điểm phát hành hoặc nạp dữ liệu.

**Bài tập**

Tra cứu một bảng nguồn và một model phụ thuộc trong manifest hoặc giao diện tài liệu dbt.

[Tiếp theo: Viết model](06-dbt-models.md)
