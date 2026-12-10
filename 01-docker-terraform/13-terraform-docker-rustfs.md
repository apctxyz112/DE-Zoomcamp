# Dùng Terraform tạo RustFS trên Docker

Docker Compose khởi động pipeline các bài trước. Bài này dùng Terraform để quan sát cách một file HCL tạo **image reference, network, volume và container** trên Docker Engine. Kho thực hành của bài này dùng port 29001 và volume riêng. Kho dữ liệu dùng xuyên suốt các module sau được mở từ Compose của [Module 3](../03-data-warehouse-snowflake/README.md).

Trong terminal Linux của Codespaces hoặc WSL2 có Docker và Terraform:

```bash
cd 01-docker-terraform/terraform/local_rustfs
docker version
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
terraform state list
docker ps
```

Đọc plan trước khi xác nhận `apply`. Terraform lưu ánh xạ từ resource HCL sang tài nguyên thực trong state. Network và volume là dependency của container. Mở Console ở port **29001** bằng tab **Ports** nếu dùng Codespaces. Đăng nhập bằng user `zoomcamp` và mật khẩu `zoomcamp-lab-only`, tạo bucket thử và upload một file nhỏ. Port **29000** dành cho S3 API. Cả hai cổng chỉ được bind trên loopback của Docker host trong bài này.

Chạy `terraform plan` một lần nữa để thấy cấu hình ổn định. `terraform destroy` gỡ container, network và volume do bài này tạo. Kết quả file trong volume sẽ mất nếu bạn xác nhận. Giữ state trong máy học và loại khỏi Git.

**Tự kiểm tra:** Khi xóa riêng container bằng Docker mà volume vẫn tồn tại, hãy đoán `terraform plan` đề xuất thao tác gì và tại sao dữ liệu upload có thể còn khi tạo lại container. Đối chiếu với bài [Docker thực hành](../02-workflow-orchestration-airflow/docker-thuc-hanh.md).

[Terraform Docker provider](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs) · [RustFS với Docker](https://docs.rustfs.com/en/installation/container/docker)
