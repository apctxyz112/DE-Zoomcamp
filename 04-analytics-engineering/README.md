# Module 04 · Biến đổi và kiểm thử dữ liệu với dbt

**[Bắt đầu với tài liệu tự học](tu-hoc.md).** Đọc theo thứ tự, làm bài thực hành và đối chiếu với phần nghiệm thu. Mục lục bên dưới dùng để tra cứu từng bài.

**Kết quả**

dựng mô hình staging, fact và mart trên Snowflake, chạy test với dbt Core, rồi tạo biểu đồ doanh thu trong Power BI. Hai bảng Green và Yellow lấy từ vùng RAW của Module 2.

## Danh sách bài học

1. [Nền tảng kỹ thuật phân tích dữ liệu](01-analytics-engineering-basics.md)
2. [dbt thực hiện phần nào của ELT?](02-what-is-dbt.md)
3. [Chạy dbt Core trong VS Code](03-dbt-core-vs-dbt-cloud.md)
4. [Đọc cấu trúc dự án dbt](04-dbt-project-structure.md)
5. [Khai báo bảng nguồn trên Snowflake](05-dbt-sources.md)
6. [Viết model staging, intermediate và mart](06-dbt-models.md)
7. [Nạp bảng tra cứu và tái sử dụng SQL](07-dbt-seeds-and-macros.md)
8. [Viết tài liệu và đọc lineage trong dbt](08-documentation.md)
9. [Kiểm thử chất lượng dữ liệu với dbt](09-dbt-tests.md)
10. [Cài và dùng gói dbt](10-dbt-packages.md)
11. [Chọn đúng lệnh dbt](11-dbt-commands.md)
12. [dbt trên Snowflake và báo cáo Power BI](snowflake-power-bi.md)

## Lộ trình thực hành

Đọc mục tiêu của từng tầng model, sau đó dùng [hướng dẫn Snowflake và Power BI](snowflake-power-bi.md) để thiết lập profile và chạy project. Nếu cần ôn `JOIN`, `GROUP BY` và hàm cửa sổ, xem [bài ôn SQL](refreshers/SQL.md).

**Tự kiểm tra**

Chọn một tháng và một loại xe. So số chuyến và doanh thu trong Snowflake với Power BI. Nếu khác, kiểm tra bộ lọc, thứ nguyên thời gian và lần refresh gần nhất.

[Mã dự án dbt](taxi_rides_ny/) · [Sang Module 5](../05-data-platforms/README.md)
