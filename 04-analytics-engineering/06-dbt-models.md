---
video_url: https://www.youtube.com/watch?v=JQYz-8sl1aQ
video_duration_seconds: 787
prev_url: 05-dbt-sources.md
next_url: 07-dbt-seeds-and-macros.md
---
# 06 · Viết model staging, intermediate và mart

Một model dbt thường là câu `SELECT`. Tùy materialization, dbt tạo view, table hoặc mô hình cập nhật gia tăng trong kho.

1. **Staging:** chuẩn hóa tên, kiểu, giá trị trống và cột theo loại dịch vụ. Kiểm tra một dòng có đủ mã địa điểm và thời gian cần thiết.
2. **Intermediate:** hợp nhất hai loại xe bằng `UNION ALL`, bổ sung thông tin tra cứu và xác định khóa chuyến.
3. **Mart:** xây fact cấp chuyến, nối dimension khu vực và dựng bảng tổng hợp cấp tháng.

View lưu định nghĩa và đọc nguồn khi truy vấn. Table lưu kết quả lần build. Incremental chỉ hữu ích khi bạn xác định được tập dòng cần cập nhật và khóa dùng để hợp nhất.

**Thử một nhánh nhỏ:** Trong thư mục dự án dbt đã cấu hình, chạy `dbt build --select +stg_yellow_tripdata --profiles-dir .`. Đọc model đích và kiểm tra kiểu cột `pickup_datetime` trước khi chạy tiếp đến mart.

[Tiếp theo: Seed và macro](07-dbt-seeds-and-macros.md)
