---
prev_url: 08-the-pass-through-flink-job.md
next_url: 10-aggregation-with-tumbling-windows.md
---
# 09 · Hiểu offset và lựa chọn điểm bắt đầu

Kafka gắn offset theo từng partition. Khi job mới chưa có state khôi phục, chế độ startup xác định vị trí đọc. `earliest-offset` đọc từ đầu phạm vi broker còn giữ. `latest-offset` bắt đầu gần điểm cuối khi job khởi động, nên phù hợp khi muốn theo dõi sự kiện mới.

1. Gửi một lô sự kiện và ghi lại số bản ghi.
2. Dùng job với `earliest-offset`, quan sát dữ liệu cũ được đọc.
3. Khi thử `latest-offset`, mở một job thử nghiệm riêng, gửi thêm lô sau khi job chạy và so số bản ghi nhận được.
4. Khi khôi phục từ checkpoint hoặc savepoint thích hợp, tiến độ đã lưu có thể được dùng thay vì startup mode của một job mới.

Nếu ghi theo kiểu thêm dòng, đọc lại từ đầu có thể tạo bản sao. Dùng bảng lab riêng, khóa sự kiện hoặc prefix phiên bản để phân biệt hai lần thử.

[Tiếp theo: Tổng hợp theo cửa sổ](10-aggregation-with-tumbling-windows.md)
