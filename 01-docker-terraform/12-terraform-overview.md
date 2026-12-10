---
video_url: https://www.youtube.com/watch?v=18jIzE41fJ4
video_duration_seconds: 190
prev_url: 11-cleanup.md
next_url: 13-terraform-docker-rustfs.md
---
# 12 · Terraform và hạ tầng dưới dạng mã

Terraform đọc cấu hình HCL, đối chiếu với các tài nguyên đã ghi trong state rồi báo những thao tác cần làm. Provider đại diện cho hệ thống có thể quản lý; lab này dùng Docker provider để tạo network, volume và container.

| Lệnh | Câu hỏi lệnh giúp trả lời |
| --- | --- |
| `terraform init` | Provider và module đã được tải chưa? |
| `terraform validate` | Cấu hình có hợp lệ theo schema không? |
| `terraform plan` | Terraform sẽ tạo, sửa hoặc gỡ tài nguyên nào? |
| `terraform apply` | Áp kế hoạch đã kiểm tra vào môi trường |
| `terraform state list` | Tài nguyên nào đang được state theo dõi? |

State có thể chứa thông tin nhạy cảm, nên giữ ngoài Git. Đọc kỹ plan, nhất là các dòng làm thay thế tài nguyên hoặc xóa volume.

**Tự kiểm tra**

Mở [main.tf](terraform/local_rustfs/main.tf), tìm resource container và hai tài nguyên mà container phụ thuộc. Sau đó thử lần lượt init, validate và plan theo bài kế tiếp.

[Tiếp theo: Tạo RustFS bằng Terraform](13-terraform-docker-rustfs.md)

![Terraform dùng provider để quản lý tài nguyên](images/terraform-provider-flow.png)
