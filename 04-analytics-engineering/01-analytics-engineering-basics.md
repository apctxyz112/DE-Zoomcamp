---
video_url: https://www.youtube.com/watch?v=uF76d5EmdtU
video_duration_seconds: 434
prev_url: ../03-data-warehouse-snowflake/06-deploying-a-machine-learning-model.md
next_url: 02-what-is-dbt.md
---
# 01 · Nền tảng kỹ thuật phân tích dữ liệu

Bạn có hai bảng chuyến đi, một cho Yellow và một cho Green. Người dùng dashboard cần một cột thời gian, một cột loại xe và một cách tính doanh thu nhất quán. Kỹ thuật phân tích dữ liệu biến các nguồn này thành mô hình có thể dùng chung, kiểm thử và giải thích được.

| Tầng | Câu hỏi | Ví dụ trong dự án |
| --- | --- | --- |
| RAW | Dữ liệu nguồn gồm những bảng nào? | Green và Yellow trong Snowflake |
| Staging | Làm thế nào để hai nguồn dùng chung tên và kiểu cột? | Đổi tên thời điểm đón thành `pickup_datetime` |
| Intermediate | Cần hợp nhất, nối và loại trùng ở đâu? | Kết hợp hai loại xe và tạo `trip_id` |
| Mart | Một dòng phục vụ câu hỏi nào? | Một tháng, một điểm đón, một loại xe |

**Bài tập**

Chọn chỉ số số chuyến. Giải thích vì sao nên kiểm tra một chuyến chỉ xuất hiện một lần trước khi cộng theo tháng. Phân biệt bảng fact có một dòng mỗi chuyến với mart tổng hợp có một dòng mỗi nhóm.

[Tiếp theo: dbt là gì?](02-what-is-dbt.md)

![Vị trí của kỹ thuật phân tích trong hệ thống dữ liệu](images/analytics-engineering-toolchain.png)
