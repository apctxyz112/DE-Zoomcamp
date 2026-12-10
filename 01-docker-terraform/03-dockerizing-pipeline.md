---
prev_url: 02-virtual-environment.md
next_url: 04-postgres-docker.md
---
# 03 · Đóng gói pipeline vào Docker image

Image giúp bạn tái tạo chương trình ở môi trường khác. [Dockerfile của pipeline](pipeline/Dockerfile) chọn Python nền, chép `pyproject.toml` và lockfile, cài thư viện rồi chép script. Xếp bước chép mã sau bước cài thư viện để Docker có thể dùng lại lớp cache khi chỉ đổi logic Python.

Từ thư mục `01-docker-terraform/pipeline`:

~~~bash
docker build -t zoomcamp-taxi:local .
docker run --rm zoomcamp-taxi:local --help
~~~

`docker build` dùng dấu chấm làm thư mục gửi đến Docker Engine. `docker run` tạo container từ image. Trong Dockerfile, `ENTRYPOINT` gọi script Python; `--help` ở cuối được truyền làm đối số.

**Tự kiểm tra**

Lệnh thứ hai phải in được `--year`, `--month` và các tham số PostgreSQL. Nếu build báo thiếu `uv.lock`, kiểm tra bạn đang đứng đúng thư mục dự án và tệp có trong bản checkout.

[Tiếp theo: Chạy PostgreSQL](04-postgres-docker.md)
