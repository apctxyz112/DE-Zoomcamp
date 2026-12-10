---
prev_url: 09-etl-vs-elt.md
next_url: 11-load-taxi-data-to-snowflake.md
---
# Bài 10 · Cấu hình S3 cục bộ và Snowflake

**Đầu ra:** Airflow kết nối được hai hệ thống, tạo bucket `nyc-taxi-raw` và Internal Stage. Bạn có thể dùng tài khoản Snowflake đang có. Xong bài 09 là đủ điều kiện tiếp tục nếu hôm nay bạn chỉ học với Docker và PostgreSQL.

## 1. Khởi động RustFS và phân biệt ba tên

```bash
docker compose up -d --remove-orphans rustfs
docker compose ps rustfs
docker compose logs --tail=50 rustfs
```

| Tên | Vai trò |
| --- | --- |
| `rustfs/rustfs` | Image của server lưu trữ S3-compatible |
| `rustfs` / `minio` | Tên service và alias nội bộ tương thích với cấu hình hiện có |
| `minio` Python package | Client ký và gửi yêu cầu S3 tới server |

Mở console qua host port `9001` của Docker. Trong Codespaces mở URL riêng từ tab **Ports**. Dùng `MINIO_ROOT_USER` và `MINIO_ROOT_PASSWORD` trong `.env`. Airflow gọi S3 API ở `minio:9000`. Console 9001 dùng cho trình duyệt. Bucket giống vùng chứa object, key `green/2020/file.csv` là tên object, với dấu `/` làm tiền tố hiển thị như thư mục. Dữ liệu nằm trong volume `minio_data`.

## 2. Điền tài khoản Snowflake

Trong Snowsight, lấy account identifier từ thông tin tài khoản, thường có dạng `tổ_chức-tài_khoản`. Dùng giá trị thật trong `.env`, ví dụ:

```dotenv
SNOWFLAKE_ACCOUNT=orgname-accountname
SNOWFLAKE_USER=your_login_name
SNOWFLAKE_ROLE=your_lab_role
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=NYC_TAXI_DB
SNOWFLAKE_SCHEMA=RAW
SNOWFLAKE_DBT_SCHEMA=ANALYTICS
SNOWFLAKE_STAGE=NYC_TAXI_INTERNAL_STAGE
```

Warehouse là tài nguyên xử lý SQL. Database và schema tổ chức dữ liệu. Role quy định quyền. DAG setup cần quyền tạo database mới, hoặc quyền dùng database đã cấp và tạo schema, stage, table cần thiết. Với tài khoản dùng chung, nhờ quản trị viên cấp riêng role lab hoặc tạo trước các tài nguyên. Chọn warehouse nhỏ và kiểm tra auto-suspend/credits trước khi backfill. Các lựa chọn và điều khoản dùng thử được hiển thị khi [đăng ký Snowflake](https://signup.snowflake.com/).

### Xác thực cho scheduler

Nếu tài khoản yêu cầu xác thực phi tương tác, cấu hình key pair theo tài liệu Snowflake. Trong terminal Bash có OpenSSL, bạn có thể tạo key được mã hóa bên trong thư mục `secrets/` đã nằm trong `.gitignore`:

```bash
mkdir -p secrets
openssl genrsa 2048 | openssl pkcs8 -topk8 -v2 aes256 -out secrets/snowflake_key.p8
openssl pkey -in secrets/snowflake_key.p8 -pubout -out secrets/snowflake_key.pub
```

Quản trị viên gán nội dung public key, bỏ các dòng `BEGIN/END PUBLIC KEY` và ghép thành một dòng, vào `RSA_PUBLIC_KEY` cho user phù hợp. Đưa đường dẫn **trong container** và passphrase vào `.env`:

```dotenv
SNOWFLAKE_PRIVATE_KEY_PATH=/opt/airflow/secrets/snowflake_key.p8
SNOWFLAKE_PRIVATE_KEY_PASSPHRASE='your_local_passphrase'
SNOWFLAKE_PASSWORD=
```

Nếu dùng Docker Desktop, chạy OpenSSL trong môi trường bạn dùng để quản lý khóa rồi đặt key trong `secrets/` của chính bản checkout đang được mount. Nếu task báo **Permission denied**, kiểm tra user của container bằng `docker compose exec airflow-scheduler id` và kiểm tra file có đọc được với user đó. Giữ quyền đọc giới hạn ở user lab cần chạy. Nếu chính sách tài khoản cho phép mật khẩu hoặc Programmatic Access Token dùng làm mật khẩu, có thể điền `SNOWFLAKE_PASSWORD` và để trống đường dẫn key. Với tài khoản yêu cầu MFA, dùng phương thức đã được quản trị viên cho phép cho job tự động.

[Snowflake key-pair authentication](https://docs.snowflake.com/en/user-guide/key-pair-auth) · [Python Connector](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector-connect) · [Programmatic Access Tokens](https://docs.snowflake.com/en/user-guide/programmatic-access-tokens)

## 3. Nạp lại biến và chạy hai DAG

```bash
docker compose up -d airflow-webserver airflow-scheduler rustfs
```

1. Trigger `06_env_and_connections_check`. `check_env_vars` hiển thị cấu hình thường. Sau đó `test_minio_connection` liệt kê bucket còn `test_snowflake_connection` kiểm tra user, role và warehouse. Preflight kết nối trước khi chọn schema RAW vì schema đó có thể chưa tồn tại.
2. Trigger `07_minio_snowflake_setup`. Hai nhánh tạo bucket và chạy DDL Snowflake. Bảng rỗng cho Green/Yellow giúp dbt nhận diện cả hai nguồn. Bài 11 sẽ nạp dữ liệu thật.
3. Mở console RustFS để thấy bucket, và kiểm tra Snowflake trong worksheet dưới đúng role:

```sql
SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_WAREHOUSE();
SHOW SCHEMAS IN DATABASE NYC_TAXI_DB;
SHOW STAGES IN SCHEMA NYC_TAXI_DB.RAW;
SHOW TABLES IN SCHEMA NYC_TAXI_DB.RAW;
```

Thay tên trong SQL nếu bạn đã tùy chỉnh cấu hình. Nếu S3 xanh còn Snowflake đỏ, xem riêng lỗi xác thực, quyền warehouse hoặc network policy trong log task. Khi cả hai nhánh setup xanh, bạn đã sẵn sàng cho bài 11.

<!-- nav:start -->
[← Chọn cách xử lý ETL hoặc ELT](09-etl-vs-elt.md) · [Luồng ELT nạp taxi vào Snowflake →](11-load-taxi-data-to-snowflake.md)
<!-- nav:end -->
