# Module 01 · Docker, PostgreSQL và Terraform

**[Bắt đầu với tài liệu tự học](tu-hoc.md).** Đọc theo thứ tự, làm bài thực hành và đối chiếu với phần nghiệm thu. Mục lục bên dưới dùng để tra cứu từng bài.

**Kết quả**

chạy được PostgreSQL, nạp một tháng dữ liệu Taxi và kiểm tra bằng SQL. Bạn sẽ lần lượt chạy Python trên máy chủ Docker, đóng gói vào image rồi thử kết nối từ mạng Compose. Phần cuối giới thiệu cách tạo kho RustFS thử nghiệm bằng Terraform.

## Danh sách bài học

1. [Làm quen với Docker](01-introduction.md)
2. [Tạo môi trường Python và pipeline đầu tiên](02-virtual-environment.md)
3. [Đóng gói pipeline vào Docker image](03-dockerizing-pipeline.md)
4. [Chạy PostgreSQL bằng Docker](04-postgres-docker.md)
5. [Đọc dữ liệu NYC Taxi trước khi nạp](05-data-ingestion.md)
6. [Tạo và chạy script nạp dữ liệu](06-ingestion-script.md)
7. [Quản lý PostgreSQL với pgAdmin](07-pgadmin.md)
8. [Chạy script nạp bên trong container](08-dockerizing-ingestion.md)
9. [Quản lý nhiều dịch vụ bằng Docker Compose](09-docker-compose.md)
10. [Ôn SQL với dữ liệu taxi](10-sql-refresher.md)
11. [Dừng lab và kiểm tra dữ liệu còn lại](11-cleanup.md)
12. [Terraform và hạ tầng dưới dạng mã](12-terraform-overview.md)
13. [Dùng Terraform tạo RustFS trên Docker](13-terraform-docker-rustfs.md)

## Cách học

Bắt đầu với Docker và `uv`. Nếu dùng VS Code kết nối Codespaces, chạy lệnh Docker trong terminal từ xa. Hoàn thành bài 04 trước khi nạp dữ liệu, và kiểm tra số dòng ở bài 10 trước khi tắt lab.

[Mã pipeline và cách chạy nhanh](pipeline/README.md) · [Docker trên Windows và Codespaces](../02-workflow-orchestration-airflow/docker-thuc-hanh.md) · [Sang Module 2](../02-workflow-orchestration-airflow/README.md)
