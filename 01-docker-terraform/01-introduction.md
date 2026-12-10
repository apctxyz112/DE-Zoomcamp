---
next_url: 02-virtual-environment.md
---
# 01 · Làm quen với Docker

**Mục tiêu**

Phân biệt image, container, volume và biết vì sao cùng một chương trình có thể chạy nhất quán trên Windows, Codespaces và máy của người khác.

- **Image** là môi trường đã đóng gói gồm hệ điều hành nền, thư viện và lệnh mặc định.
- **Container** là một lần chạy được tạo từ image. Các thay đổi trong lớp ghi của container mất khi xóa container.
- **Bind mount** đưa thư mục trên máy chủ Docker vào container. **Named volume** do Docker quản lý và dùng để lưu dữ liệu lâu hơn vòng đời container.

~~~bash
docker version
docker run --rm python:3.13-slim python --version
docker run --rm -it python:3.13-slim bash
~~~

`--rm` xóa container khi lệnh kết thúc. `-it` mở terminal tương tác. Trong Codespaces, image và container nằm ở môi trường từ xa; cửa sổ VS Code trên Windows là giao diện làm việc.

**Tự kiểm tra**

Chạy lại lệnh đầu tiên và xem Docker có cần tải lại image không. Nếu chỉ thấy phần Client trong `docker version`, kiểm tra Docker Desktop hoặc Docker Engine của Codespace trước khi học tiếp.

[Tiếp theo: Tạo môi trường Python](02-virtual-environment.md)

![Ánh xạ dữ liệu giữa máy chủ và container](images/docker-volume-mapping.png)
