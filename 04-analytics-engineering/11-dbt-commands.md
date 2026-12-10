---
video_url: https://www.youtube.com/watch?v=t4OeWHW3SsA
video_duration_seconds: 1004
prev_url: 10-dbt-packages.md
next_url: snowflake-power-bi.md
---
# 11 · Chọn đúng lệnh dbt

| Lệnh | Khi nào dùng? |
| --- | --- |
| `dbt debug` | Xác minh profile và kết nối |
| `dbt deps` | Cài gói được khai báo |
| `dbt parse` | Đọc cấu hình, model và test |
| `dbt run` | Tạo hoặc cập nhật model |
| `dbt test` | Chạy kiểm thử dữ liệu |
| `dbt build` | Chạy seeds, models và tests theo đồ thị |

~~~bash
dbt ls --select +fct_monthly_zone_revenue --profiles-dir .
dbt build --select +fct_monthly_zone_revenue --profiles-dir .
~~~

Dấu `+` trước model chọn các nút upstream. Dấu `+` sau model chọn downstream. Xem danh sách trước khi chạy nếu muốn giới hạn chi phí. Dùng cùng profile và target khi so kết quả giữa CLI và Snowflake.

[Tiếp theo: Thực hành Snowflake và Power BI](snowflake-power-bi.md)
