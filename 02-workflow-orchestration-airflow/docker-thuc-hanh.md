# Docker từ đầu qua Airflow, PostgreSQL và Codespaces

Học phần này cùng [bài 03](03-installing-airflow.md). Các ví dụ dùng đúng stack trong repo. Mỗi lệnh quan sát trả lời một câu hỏi cụ thể để bạn có thể tự truy vết khi pipeline hỏng.

## 1. Image, container, service và project

| Khái niệm | Bạn nhìn thấy ở đâu | Ý nghĩa trong bài |
| --- | --- | --- |
| Docker Client | `docker version` | Chương trình chạy câu lệnh trong terminal và gửi yêu cầu tới Engine |
| Docker Engine/daemon | Phần `Server` của `docker version` | Tiến trình kéo image, khởi động container, quản lý mạng và lưu trữ |
| Registry | Tên image như `postgres:16` | Kho image, với Docker Hub là nguồn mặc định khi không ghi registry |
| Image | `Dockerfile`, `image:`, `docker compose images` | Môi trường đóng gói, gồm filesystem và metadata. Một image có thể sinh nhiều container |
| Tag | `:16`, `:2.10.3-python3.11`, `:latest` | Tên tham chiếu image. `latest` có thể đổi khi pull và tag thông thường cũng có thể được cập nhật |
| Container | `docker compose ps -a` | Phiên bản chạy được của image với process, môi trường, mount và network riêng |
| Service | `services.airflow-scheduler` | Khai báo cách chạy một vai trò, gồm image/build, command, env, volume và dependency |
| Project | `docker compose ls` | Nhóm tài nguyên Compose. Tên project thường đến từ thư mục, hoặc cờ `-p`. Đổi project có thể tạo network và volume mới |

Docker Desktop trên Windows thường chạy Docker Engine Linux qua WSL 2. Codespaces chạy Docker trong môi trường từ xa. Đường dẫn bên trong image như `/opt/airflow/dags` là đường dẫn Linux ở cả hai cách học.

**Thử xem một image, hai vai trò.**

```bash
docker compose images
docker compose ps -a
docker compose exec airflow-scheduler python --version
docker compose exec airflow-webserver python --version
```

Scheduler và webserver dùng cùng bộ thư viện. Scheduler lên lịch và với `LocalExecutor` chạy task trong các process trên môi trường scheduler. Webserver phục vụ UI. Vì vậy, có UI vẫn có thể gặp task nằm ở `queued` khi scheduler gặp lỗi.

## 2. Đọc Dockerfile từ trên xuống

| Dòng | Việc Docker làm |
| --- | --- |
| `FROM apache/airflow:2.10.3-python3.11` | Dùng image Airflow có sẵn Python, người dùng và cấu hình nền |
| `USER root` + `RUN apt-get ...` | Cài thư viện cấp hệ điều hành khi build. `apt-get` cần quyền phù hợp |
| `USER airflow` | Quay lại user của image cho bước cài Python và lúc chạy service |
| `COPY requirements.txt /requirements.txt` | Đưa danh sách dependency từ build context vào image |
| `RUN pip install ...` | Cài package lúc build. Pin Airflow cùng phiên bản với `FROM` để pip báo xung đột nếu một package buộc đổi Airflow |

Mỗi bước build có thể dùng cache khi đầu vào không đổi. `.dockerignore` giới hạn build context vào file thực sự cần. DAG và script được mount lúc chạy nên không cần đóng gói lại mỗi lần sửa. `pip install` vào một container đang chạy chỉ sửa lớp ghi của container đó. Khi recreate hoặc chạy service Airflow khác, package cài thủ công có thể biến mất.

## 3. Đọc Compose theo thứ tự lúc khởi động

- `x-airflow-common: &airflow-common` định nghĩa cấu hình dùng lại. `<<: *airflow-common` chèn mapping đó vào từng service. Nếu service tự khai báo `depends_on` thì mapping mới thay thế khóa đó. Scheduler và webserver vì vậy phụ thuộc trực tiếp vào `airflow-init`, còn init phụ thuộc vào metadata Postgres.
- `healthcheck` chạy lệnh kiểm tra trong container. `service_healthy` đợi DB nhận kết nối. `service_completed_successfully` đợi init thoát mã 0. Một container `Up` vẫn có thể chưa sẵn sàng.
- `entrypoint` chọn chương trình mở đầu, `command` cấp lệnh hoặc đối số. Airflow init chạy Bash với script migrate và tạo user. Webserver và scheduler dùng entrypoint của image với lệnh tương ứng.
- `restart: unless-stopped` giúp service dài hạn quay lại khi dừng bất thường. Init có `restart: "no"` vì là job khởi tạo.
- `profiles: ["ai"]` giữ Ollama ngoài nhóm khởi động mặc định. Bài 16 mở riêng Ollama để kiểm soát RAM và dung lượng model.

### Ba lớp cổng khi dùng Codespaces

```mermaid
flowchart TD
    W["Windows hoặc trình duyệt"]
    V{"Cách mở"}
    T["VS Code tunnel · ví dụ local 18080"]
    U["URL HTTPS riêng của Codespaces"]
    H["Host Codespaces · ví dụ 8080"]
    C["Container airflow-webserver · 8080"]
    W --> V
    V --> T --> H
    V --> U --> H
    H --> C
```

`ports: ["8080:8080"]` đọc là **host:container**. Cổng là nơi một process lắng nghe. Host ở đây là nơi Docker publish cổng. Trong bài, đó có thể là môi trường Docker bên trong Codespace. Cổng 8080 trên Windows thuộc một máy khác. Bên trong mạng Compose, Docker DNS tra tên service, nên scheduler dùng `ny-taxi-postgres:5432` kể cả khi bên ngoài Docker dùng `5433`.

| Tôi đang ở đâu? | Địa chỉ dùng cho mục đích này |
| --- | --- |
| Healthcheck trong container Airflow webserver | `localhost:8080` |
| Terminal Codespaces để thử cổng host | `curl -i http://localhost:8080/health` hoặc cổng host đã đổi |
| VS Code desktop trên Windows | Địa chỉ trong **Ports → Forwarded Address**, có thể là `127.0.0.1:18080` |
| VS Code web | URL HTTPS riêng từ **Ports** |
| DBeaver ngoài Docker, chạy trên chính host Docker | `localhost:5433` |
| pgAdmin hoặc scheduler trong Compose | `ny-taxi-postgres:5432` |
| Scheduler gọi metadata DB hoặc S3 | `airflow-postgres:5432` hoặc `minio:9000` |

**Thử quan sát hai lớp.** `docker compose port airflow-webserver 8080` in cổng host mà Docker đã publish. Tab **Ports** in địa chỉ người dùng kết nối. Trên Windows local, `Get-NetTCPConnection -LocalPort 8080 -State Listen` kiểm tra cổng Windows. Câu lệnh Windows này chỉ hữu ích khi Windows là host Docker hoặc khi có xung đột cổng local của tunnel.

## 4. Filesystem, bind mount và named volume

| Cấu hình | Dữ liệu nằm ở đâu | Khi nào dùng |
| --- | --- | --- |
| `./dags:/opt/airflow/dags` | File repo trên filesystem mà Docker host nhìn thấy | Sửa DAG bằng VS Code rồi scheduler đọc bản mới |
| `./scripts`, `./dbt_project` | Bind mount từ repo | Chia sẻ Python helper và model dbt vào các container Airflow |
| `airflow_data:/opt/airflow/data` | Named volume dùng chung trong project | File JSON bài 06, CSV tạm bài 07, DuckDB của RAG |
| `airflow_logs:/opt/airflow/logs` | Named volume của log | Webserver đọc log từ nơi scheduler ghi |
| `airflow_postgres_data`, `ny_taxi_postgres_data` | Hai volume dữ liệu PostgreSQL khác nhau | Metadata Airflow tách khỏi các chuyến taxi |
| `minio_data`, `ollama_data` | Volume của S3 và model | Giữ object hoặc model khi recreate |
| File trong container ngoài mount | Lớp ghi của container | File tạm mất khi container bị xóa |

Bind mount che nội dung image ở đường dẫn được mount. Nếu mount nhầm thư mục rỗng vào `/opt/airflow/dags`, Airflow có thể chạy tốt nhưng danh sách DAG trống. Quan sát bằng:

```bash
docker compose exec airflow-scheduler ls -l /opt/airflow/dags
docker compose exec airflow-webserver ls -ld /opt/airflow/dags /opt/airflow/logs
docker volume ls
```

Named volume phải có nguồn trùng tên với khai báo `volumes:` **ở cấp gốc**. Ví dụ `minio_data:/data` ở service `minio` cần khóa `minio_data:` ở mục gốc. Nếu báo `service "minio" refers to undefined volume minio_data`, kiểm tra file đang dùng và thụt lề:

```bash
docker compose -f docker-compose.yml config --quiet
git diff -- docker-compose.yml
```

Nếu lệnh chỉ định file qua được còn lệnh thường lỗi, kiểm tra bạn đang ở đúng thư mục và có override/biến `COMPOSE_FILE` nào tham gia không. Khai báo volume khôi phục tham chiếu. Xóa volume sẽ xóa dữ liệu chứa bên trong.

## 5. Ba lớp biến môi trường

1. **Compose nội suy YAML.** `.env` và biến của shell dùng cho biểu thức như `${AIRFLOW_WEB_PORT:-8080}`. Giá trị shell có thể ưu tiên hơn file. `:-` cho giá trị mặc định khi biến trống hoặc chưa đặt.
2. **Container nhận biến.** `env_file: .env` đưa các biến vào môi trường Airflow. `environment:` có thể ghi đè. Chỉ khai báo một biến trong `.env` để nội suy không tự động đưa nó vào mọi container.
3. **Chương trình đọc biến.** Airflow dùng `AIRFLOW__CORE__EXECUTOR`, Python dùng `os.getenv("MINIO_ENDPOINT")`, dbt dùng `env_var(...)`. Trong lệnh init, `$$` giữ lại dấu `$` để Bash bên trong container đọc biến thay vì Compose nội suy sớm.

Sau khi đổi `.env`, `up -d` áp lại cấu hình. Mật khẩu DB của container Postgres được dùng để khởi tạo khi volume trống. Đổi `.env` với DB đã có dữ liệu cần đồng bộ mật khẩu thật trong PostgreSQL. Đừng đưa output của `docker compose config` hoặc `env` lên GitHub vì có thể chứa secrets.

## 6. Chọn lệnh theo thứ bạn đã sửa

| Thay đổi hoặc mục đích | Lệnh / thao tác |
| --- | --- |
| Kiểm tra cấu hình | `docker compose config --quiet` |
| Sửa DAG hoặc helper đã mount | Đợi Airflow đọc lại, chạy `docker compose exec airflow-scheduler airflow dags list-import-errors` |
| Đổi Dockerfile hay requirements | `docker compose up -d --build airflow-webserver airflow-scheduler` |
| Sửa port, mount, env | `docker compose up -d <service>` |
| Quan sát trạng thái và log | `docker compose ps -a`, `docker compose logs --tail=100 <service>` |
| Chạy lệnh trong container đang chạy | `docker compose exec <service> <command>` |
| Chạy job một lần trong container mới | `docker compose run --rm <service> <command>` |
| Tạm dừng | `docker compose stop` rồi `docker compose start` |
| Gỡ stack, giữ named volume | `docker compose down`, mở lại bằng `docker compose up -d …` |
| Xóa named volumes của project | `docker compose down -v` chỉ khi chủ động reset lab và đã xác định dữ liệu có thể bỏ |

**Bài tự làm:** Chạy `docker compose exec airflow-scheduler ls /opt/airflow/dags`, sau đó đối chiếu cùng thư mục ở VS Code. Xem `docker compose port ny-taxi-postgres 5432` và giải thích vì sao pgAdmin vẫn phải nhập `5432`. Sau bài 07, ghi lại số dòng, dừng bằng `stop`, mở lại và đối chiếu số dòng. Cuối cùng, giải thích vì sao upload S3 thành công nhưng Snowflake vẫn có thể thất bại dù các container đều đang chạy.

[Networking trong Compose](https://docs.docker.com/compose/how-tos/networking/) · [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [Nội suy biến](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/) · [Thứ tự khởi động](https://docs.docker.com/compose/how-tos/startup-order/) · [Codespaces port forwarding](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace)

[← Cài Airflow](03-installing-airflow.md) · [Về lộ trình](README.md)
