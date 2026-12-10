---
video_url: https://www.youtube.com/watch?v=2dYDS4OQbT0
video_duration_seconds: 1222
prev_url: 03-dbt-core-vs-dbt-cloud.md
next_url: 05-dbt-sources.md
---
# 04 · Đọc cấu trúc dự án dbt

Mở [taxi_rides_ny](taxi_rides_ny/). Dùng bảng dưới đây để tìm đúng tệp khi thay đổi một chỉ số hoặc sửa lỗi.

| Thành phần | Dùng để làm gì? |
| --- | --- |
| `dbt_project.yml` | Chọn profile, thư mục model và cấu hình mặc định |
| `profiles.yml` | Chọn account, warehouse, role, database và schema đích |
| `models/staging/` | Chuẩn hóa cột từ bảng Green và Yellow |
| `models/intermediate/` | Kết hợp, làm giàu và loại trùng |
| `models/marts/` | Dựng fact, dimension và bảng báo cáo |
| `seeds/`, `macros/`, `packages.yml` | Bảng tra cứu, SQL tái sử dụng và thư viện |

Profile mẫu đọc biến môi trường. File cấu hình thực không nên chứa mật khẩu đưa lên Git. Sau khi build, xem các artifact như `target/manifest.json` và `target/run_results.json` để biết model nào được lựa chọn và test nào thất bại.

**Bài tập**

Nếu thay tên một cột nguồn và model staging báo lỗi, xác định tệp khai báo nguồn, tệp sửa tên cột và mart có thể bị ảnh hưởng.

[Tiếp theo: Khai báo nguồn](05-dbt-sources.md)

![Từ nguồn trong kho đến model dbt](images/dbt-model-warehouse-flow.png)
