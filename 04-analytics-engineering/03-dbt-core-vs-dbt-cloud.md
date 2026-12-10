---
prev_url: 02-what-is-dbt.md
next_url: 04-dbt-project-structure.md
---
# 03 · Chạy dbt Core trong VS Code

dbt Core chạy bằng CLI trong terminal. Bạn quản lý phiên bản, profile kết nối và cách lập lịch. dbt Cloud cung cấp môi trường quản lý tập trung với giao diện phát triển và lịch chạy. Các khái niệm source, model, test và lineage vẫn áp dụng trong cả hai.

Lộ trình dùng **dbt Core + adapter Snowflake**. Trong Codespaces, cài adapter vào môi trường dự án, cấu hình profile qua biến môi trường và dùng `dbt debug` để phân biệt lỗi xác thực với lỗi SQL. Chọn warehouse thấp phù hợp để học và kiểm tra phạm vi dữ liệu trước khi chạy nhiều tháng.

**Tự kiểm tra**

`dbt debug` qua chỉ chứng minh kết nối và profile dùng được. Sau đó chạy `dbt build` để biết model, seeds và tests có chạy đúng không.

[Thiết lập Snowflake](snowflake-power-bi.md) · [Tiếp theo: Cấu trúc dự án](04-dbt-project-structure.md)
