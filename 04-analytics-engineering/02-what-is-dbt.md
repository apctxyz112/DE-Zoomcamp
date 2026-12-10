---
video_url: https://www.youtube.com/watch?v=gsKuETFJr54
video_duration_seconds: 423
prev_url: 01-analytics-engineering-basics.md
next_url: 03-dbt-core-vs-dbt-cloud.md
---
# 02 · dbt thực hiện phần nào của ELT?

dbt dựng các bảng hoặc view từ SQL, chạy kiểm thử và lưu quan hệ phụ thuộc. Snowflake thực thi SQL; dbt tạo câu lệnh, xác định thứ tự và ghi kết quả. Trong lộ trình này, Airflow có thể gọi dbt sau khi dữ liệu RAW đã nạp xong.

Một model tối giản:

~~~sql
select pickup_datetime, service_type, total_amount
from {{ ref('int_trips') }}
~~~

`ref()` giải quyết tên đầy đủ của model đích và tạo quan hệ phụ thuộc. Khi model cần đọc bảng do pipeline nạp, dùng `source()`. Theo dõi hai loại liên kết này trong tài liệu để biết thay một cột RAW sẽ ảnh hưởng model nào.

**Thực hành**

Mở [dự án mẫu](taxi_rides_ny/), tìm một model staging và một model mart. Chỉ ra dòng nào đọc nguồn và dòng nào đọc model khác. Dùng [bài Snowflake và Power BI](snowflake-power-bi.md) để chạy toàn bộ.

[Tiếp theo: Chọn môi trường dbt](03-dbt-core-vs-dbt-cloud.md)
