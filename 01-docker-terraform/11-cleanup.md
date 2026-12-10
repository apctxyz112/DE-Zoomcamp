---
prev_url: 10-sql-refresher.md
next_url: 12-terraform-overview.md
---
# 11 · Dừng lab và kiểm tra dữ liệu còn lại

Trong thư mục pipeline, chạy `docker compose ps` trước khi dừng. Nếu đã dùng `-p zoomcamp-m1`, các lệnh dưới đây cũng cần cùng tên project.

~~~bash
docker compose stop
docker compose start
docker compose down
docker volume ls
~~~

`stop` dừng container nhưng giữ container. `down` gỡ container và mạng của project. Named volume vẫn còn sau `down`, vì vậy khi mở lại stack, bảng taxi có thể vẫn xuất hiện. Tùy chọn `down -v` xóa dữ liệu trong các volume của project, chỉ dùng khi bạn muốn làm lại lab từ đầu.

**Tự kiểm tra**

Đếm số dòng trước khi dừng, mở stack lại và so kết quả. Dùng `docker system df` để xem dung lượng chiếm bởi image, container và volume nếu máy thiếu chỗ.

[Tiếp theo: Tổng quan Terraform](12-terraform-overview.md)
