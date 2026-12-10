---
prev_url: 16-retrieval-augmented-generation.md
next_url: 18-additional-resources.md
---
# Bài 17: Bonus — Deploy to the Cloud (Optional)

> [!NOTE]
> Phần này mang tính định hướng kiến trúc khi đưa hệ thống từ máy cá nhân lên Cloud (không bắt buộc chạy để tránh phát sinh chi phí Cloud).

## 1. Khi nào cần đưa Airflow lên Cloud?
Chạy Airflow trên Docker Desktop tại máy cá nhân rất tuyệt để học tập và phát triển (development), nhưng máy cá nhân có thể tắt, hết pin hoặc mất mạng. Để các DAG chạy tự động đúng lịch 24/7, ta triển khai Airflow lên Cloud.

## 2. Các lựa chọn triển khai phổ biến

| Phương án | Mô tả | Ưu / Nhược điểm |
| :--- | :--- | :--- |
| **VM + Docker Compose** (EC2, GCE VM) | Copy nguyên cấu trúc `docker-compose.yml` lên 1 máy ảo Linux. | Rẻ, dễ kiểm soát, phù hợp team nhỏ; phải tự lo backup & scale. |
| **Kubernetes + Helm Chart** | Dùng Helm Chart chính thức của Apache Airflow với `KubernetesExecutor` (mỗi Task chạy trên 1 Pod riêng). | Scale cực tốt, cô lập tài nguyên từng task; cần kiến thức K8s. |
| **Managed Airflow** (AWS MWAA, GCP Composer, Astronomer) | Nhà cung cấp Cloud quản lý sẵn hạ tầng Webserver/Scheduler/Metadata DB. | Nhàn nhất cho vận hành; chi phí hàng tháng cao hơn VM. |

## 3. Đồng bộ Code tự động với Git-Sync & CI/CD

Trên môi trường production, **không bao giờ** chỉnh sửa file DAG trực tiếp trên server. Quy trình chuẩn là:
1. Lập trình viên viết DAG + dbt model trên máy cá nhân → chạy `pytest` / `airflow dags list-import-errors` / `dbt test`.
2. Push code lên **GitHub**.
3. **Git-Sync** (một sidecar container trong Airflow) tự động `git pull` nhánh `main` về thư mục `dags/` sau mỗi 30–60 giây.

## 4. Quản lý Secrets an toàn trên Production
- Tuyệt đối không commit file `.env` lên Git (luôn thêm `.env` vào `.gitignore`).
- Trên Airflow production, mật khẩu Snowflake/Database được lưu trong:
  - **Airflow Connections & Variables** (mã hóa trong Metadata DB bằng `AIRFLOW__CORE__FERNET_KEY`).
  - Hoặc tích hợp **Secrets Backend** chuyên dụng như AWS Secrets Manager, GCP Secret Manager, HashiCorp Vault.

<!-- nav:start -->
[← Trước: Bonus: Retrieval Augmented Generation (RAG)](16-retrieval-augmented-generation.md) · [Tiếp theo: Additional Resources →](18-additional-resources.md)
<!-- nav:end -->
