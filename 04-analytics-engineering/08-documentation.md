---
video_url: https://www.youtube.com/watch?v=UqoWyMjcqrA
video_duration_seconds: 510
prev_url: 07-dbt-seeds-and-macros.md
next_url: 09-dbt-tests.md
---
# 08 · Viết tài liệu và đọc lineage trong dbt

Viết mô tả đủ để người khác hiểu **một dòng là gì**, số liệu lấy từ đâu và điều kiện nào đã lọc dữ liệu. Với mart doanh thu tháng, ghi rõ các khóa nhóm là tháng, khu vực đón và loại xe. Nếu tên cột dùng thuật ngữ nghiệp vụ, giải thích cách tính và đơn vị.

~~~bash
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir . --port 8086
~~~

Lệnh tạo tài liệu sử dụng metadata của dự án và kho. Nếu dùng Codespaces, mở port 8086 từ tab **Ports**. Trong đồ thị lineage, đi ngược từ mart đến model trung gian, rồi về bảng RAW hoặc seed. Một quan hệ nối trong SQL không tự xuất hiện chính xác trong lineage nếu tự ghi tên bảng mà bỏ qua `source()` và `ref()`.

**Bài tập**

Thêm mô tả dùng được cho một cột tiền, rồi giải thích model nào cần xem khi Power BI báo tổng lệch.

[Tiếp theo: Kiểm thử dữ liệu](09-dbt-tests.md)

![Ví dụ quan hệ phụ thuộc của các model dbt](images/dbt-lineage-graph.png)
