---
video_url: https://www.youtube.com/watch?v=bvZ-rJm7uMU
video_duration_seconds: 509
prev_url: 08-documentation.md
next_url: 10-dbt-packages.md
---
# 09 · Kiểm thử chất lượng dữ liệu với dbt

Một test dữ liệu là truy vấn tìm bản ghi vi phạm. Ví dụ, `not_null` tìm giá trị thiếu, `unique` tìm giá trị lặp, `relationships` kiểm tra tham chiếu và `accepted_values` kiểm tra tập giá trị cho phép.

Chọn test theo grain. `trip_id` cần duy nhất ở bảng fact chuyến. Ở mart theo tháng, khu vực và loại xe, uniqueness cần kiểm tra trên cả ba cột. Test từng khóa riêng có thể báo sai vì một tháng hợp lệ chứa nhiều điểm đón.

~~~bash
dbt build --select +fct_monthly_zone_revenue --profiles-dir .
~~~

Nếu test lỗi, tìm tên test và số bản ghi vi phạm. So sánh khóa ở nguồn, bước hợp nhất và phép nối. Có thể viết test riêng bằng SQL trong thư mục `tests/`. Ví dụ, trả về các nhóm mà `total_monthly_trips` âm.

[Tiếp theo: Quản lý gói dbt](10-dbt-packages.md)

## Sai khác giữa kiểm thử giao diện và kiểm thử nghiệp vụ

Kiểm tra `not_null` cho `trip_id` chỉ biết trường đó có giá trị. Nó chưa chứng minh một chuyến xuất hiện đúng một lần. Thêm `unique`, sau đó đối chiếu số chuyến từ bảng fact và mart theo cùng một tháng. Nếu chỉ một nhóm lệch, so khóa ở bảng lookup và các dòng bị lọc trong staging. Nếu tất cả nhóm lệch cùng tỷ lệ, kiểm tra phép nối làm nhân bản hàng hoặc chỉ số bị cộng nhiều lần.

Ví dụ kiểm tra tính hợp lệ của một bảng tổng hợp:

~~~sql
select revenue_month, pickup_zone, service_type
from {{ ref('fct_monthly_zone_revenue') }}
where total_monthly_trips < 0
~~~

Đặt truy vấn vào một tệp `.sql` trong `tests/`. Test đạt khi truy vấn không trả dòng vi phạm.
