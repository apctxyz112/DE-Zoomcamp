---
prev_url: 02-what-is-airflow.md
next_url: 04-airflow-concepts.md
---
# Bài 03 · Cài Airflow bằng Docker Compose

**Đầu ra của bài:** Mở được Airflow UI, thấy scheduler hoạt động, biết lệnh chạy ở đâu và biết dữ liệu nào còn sau khi tắt container. Học song song với [Docker từ đầu qua module này](docker-thuc-hanh.md).

## 1. Chọn nơi chạy Docker

| Cách làm | Terminal dùng để chạy Docker | Nơi Docker tạo container | Nơi mở UI |
| --- | --- | --- | --- |
| VS Code desktop kết nối GitHub Codespaces | Terminal có prompt Linux trong Codespace | Docker Engine của môi trường từ xa | Tab **Ports** trong VS Code → địa chỉ local được forward hoặc URL Codespaces |
| VS Code trên trình duyệt | Terminal Linux trong Codespace | Docker Engine của môi trường từ xa | Tab **Ports** → **Open in Browser** |
| Windows chạy Docker Desktop | PowerShell local | Docker Engine Linux do Docker Desktop quản lý | `http://localhost:<cổng-host>` |

Nếu VS Code desktop đang kết nối Codespaces, dùng terminal **từ xa** cho toàn bộ lệnh Docker trong bài. Máy Windows chỉ chạy VS Code và trình duyệt. Nếu học hoàn toàn trên Windows, chạy Docker Desktop ở chế độ Linux containers, ưu tiên backend WSL 2.

Mở terminal ở **thư mục gốc repo**, rồi chạy:

```bash
cd 02-workflow-orchestration-airflow
docker version
docker compose version
```

`docker version` phải có cả **Client** và **Server**. Có Client mà thiếu Server thì xử lý Docker daemon trước. Ở Codespaces, kiểm tra lại rằng terminal thuộc Codespace và cấu hình dev container hỗ trợ Docker. Ở Windows local, mở Docker Desktop và chờ engine sẵn sàng.

## 2. Tạo cấu hình cho lần chạy đầu tiên

Trong terminal bash của Codespaces:

```bash
cp -n .env.example .env
```

Trong PowerShell local:

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Giữ mặc định khi bạn học bài 03–09. Snowflake dùng từ bài 10. `AIRFLOW_WEB_PORT` điều khiển cổng host, còn webserver trong container luôn nghe `8080`. Các thông tin đăng nhập mặc định dành cho lab riêng. Giữ port Codespaces **Private**.

## 3. Build, khởi động và đọc trạng thái

Các lệnh sau dùng được ở cả hai shell:

```bash
docker compose config --quiet
docker compose build
docker compose up -d airflow-webserver airflow-scheduler pgadmin
docker compose ps -a
```

1. `config --quiet` kiểm tra cú pháp và cấu hình đã nội suy. Nếu lỗi, sửa trước khi build.
2. `build` dùng [Dockerfile](Dockerfile) để tạo image trên nền Airflow **2.10.3 / Python 3.11** và cài [requirements.txt](requirements.txt). Ba service Airflow chạy ba lệnh khác nhau từ cùng cấu hình build.
3. `up -d` khởi động ba service nêu trên cùng các dependency. `airflow-postgres` khỏe → `airflow-init` migrate metadata DB và tạo user nếu thiếu → webserver và scheduler bắt đầu. `pgadmin` kéo theo `ny-taxi-postgres`. S3 được mở ở bài 10 và Ollama ở bài 16.
4. Trong `ps -a`, `airflow-init` ở `Exited (0)` là hoàn thành. `healthy` của scheduler và webserver có thể cần vài chu kỳ healthcheck.

```bash
docker compose logs --tail=80 airflow-init
docker compose logs --tail=80 airflow-scheduler
docker compose exec airflow-scheduler airflow version
docker compose exec airflow-scheduler airflow config get-value core executor
docker compose exec airflow-scheduler airflow dags list-import-errors
docker compose exec airflow-scheduler airflow dags list
```

Kỳ vọng thấy Airflow `2.10.3`, `LocalExecutor`, không có lỗi import và có DAG `01_hello_world`. Nếu DAG chưa hiện ngay, chờ scheduler quét rồi kiểm tra lại. Airflow UI mặc định dùng `airflow` / `airflow` và pgAdmin dùng `admin@admin.com` / `root`.

## 4. Mở đúng Airflow khi Windows đã chiếm 8080

**VS Code desktop + Codespaces.** Tab **Ports** phát hiện cổng mở ở **môi trường từ xa**. Forward port `8080` của Codespace (hoặc cổng host bạn đặt trong `.env`). Mở địa chỉ hiện trong **Forwarded Address**. Nếu địa chỉ Windows bị đụng với dự án cũ, đổi cổng local nếu VS Code cung cấp **Change Local Address Port**, hoặc mở URL HTTPS của Codespace. Ví dụ Windows có thể dùng `127.0.0.1:18080` để forward vào `8080` trên Codespace. Bạn vẫn có thể giữ cổng host và container từ xa là `8080`.

**VS Code trên trình duyệt.** Mở URL HTTPS từ tab **Ports**. Cổng `localhost:8080` của Windows không nằm trên đường đi này.

**Nếu cổng trên host Docker thực sự bị chiếm.** Ví dụ `docker compose up` báo `address already in use` tại `8080`, đổi `AIRFLOW_WEB_PORT=18080` trong `.env` rồi chạy:

```bash
docker compose up -d airflow-webserver
docker compose port airflow-webserver 8080
```

Lúc này phải mở hoặc forward **18080 của host Docker**. Healthcheck trong container vẫn dùng `localhost:8080`. Nếu chỉ Windows bị đụng cổng local của tunnel, hãy xử lý trong tab **Ports** trước. Chi tiết và sơ đồ ở [bài thực hành Docker](docker-thuc-hanh.md#ba-lớp-cổng-khi-dùng-codespaces).

## 5. Thử sửa, đọc log và dừng

- Xem tiếp log bằng `docker compose logs -f airflow-scheduler`. Bấm Ctrl+C để thoát trình xem log.
- Sửa Python trong `dags/` hoặc `scripts/`, chờ parser đọc lại qua bind mount. Sửa thư viện trong `requirements.txt`, chạy `docker compose up -d --build airflow-webserver airflow-scheduler`.
- Sửa `.env`, chạy lại `up -d` với các service cần cập nhật. `restart` tái dùng container cũ và môi trường cũ.
- `docker compose stop` dừng dịch vụ để tiếp tục sau. `docker compose down` gỡ container và network của project, giữ named volumes. Xem [bài 18](18-additional-resources.md) trước khi xử lý lỗi bằng cách can thiệp vào volume.

**Tự kiểm tra:** Từ PowerShell Windows local, trình duyệt và scheduler, từ nào trong `localhost` đang chỉ đến ba môi trường khác nhau? Tại sao `airflow-init` thoát lại là kết quả tốt? Khi đổi thư viện Python, vì sao chỉ sửa file trong VS Code chưa đủ?

[Docker Compose quickstart của Airflow 2.10.3](https://airflow.apache.org/docs/apache-airflow/2.10.3/howto/docker-compose/index.html) · [GitHub Codespaces port forwarding](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace)

<!-- nav:start -->
[← Apache Airflow chạy pipeline như thế nào?](02-what-is-airflow.md) · [Docker từ đầu qua Airflow, PostgreSQL và Codespaces](docker-thuc-hanh.md) · [Các khái niệm cốt lõi của Airflow →](04-airflow-concepts.md)
<!-- nav:end -->
