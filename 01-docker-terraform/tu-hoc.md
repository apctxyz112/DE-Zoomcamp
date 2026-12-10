# Tự học Module 01 · Docker, PostgreSQL và Terraform

Sau module này, bạn có thể mở PostgreSQL, nạp một tệp Taxi từ Python, kiểm tra dữ liệu bằng SQL và giải thích tài nguyên nào tồn tại sau khi dừng container. Phần Terraform tạo một kho RustFS riêng để thực hành quản lý hạ tầng dưới dạng mã.

## 1. Phân biệt Docker chạy ở đâu

Terminal là nơi bạn gõ lệnh. Docker Engine là nơi thật sự tạo container, network và volume. Khi VS Code kết nối Codespaces, Docker Engine thường nằm trong môi trường từ xa và Windows chỉ mở trình duyệt. Lệnh `docker version` cần hiện cả **Client** và **Server**. Trang cục bộ trên Windows và cổng được chuyển tiếp từ Codespace có thể trùng số nhưng đi tới hai tiến trình khác nhau.

| Thành phần | Vai trò | Ví dụ trong repo |
| --- | --- | --- |
| Dockerfile | Công thức tạo image | Cài Python và thư viện rồi chép script nạp |
| Image | Ảnh hệ thống tệp và cấu hình chạy | `postgres:18` |
| Container | Một lần chạy từ image | Dịch vụ `pgdatabase` |
| Network | Kết nối và phân giải tên dịch vụ | pgAdmin gọi `pgdatabase:5432` |
| Named volume | Dữ liệu có vòng đời tách khỏi container | Tệp dữ liệu PostgreSQL |
| Bind mount | Ánh xạ thư mục có thật trên máy Docker | Sửa tệp DAG từ VS Code và để Airflow đọc tệp mới |

Sau khi container chạy, đổi lệnh trong Dockerfile không làm tiến trình hiện tại đổi theo. Build image rồi tạo lại container để áp dụng. Nếu sửa mã trong thư mục được bind mount, ứng dụng có thể thấy ngay tệp mới nhưng có thể vẫn cần nạp lại mã.

## 2. Khởi động và kiểm tra PostgreSQL

Tất cả lệnh của phần này chạy trong `01-docker-terraform/pipeline`. Kiểm tra Compose rồi đợi DB sẵn sàng:

~~~bash
docker compose config --quiet
docker compose up -d pgdatabase pgadmin
docker compose ps
docker compose exec pgdatabase pg_isready -U root -d ny_taxi
docker compose exec pgdatabase psql -U root -d ny_taxi -c 'SELECT current_database(), current_user;'
~~~

- `localhost:5432` dành cho Python chạy ngoài container, trên máy có Docker publish port.
- `pgdatabase:5432` dành cho pgAdmin hoặc container nạp cùng mạng Compose.
- pgAdmin nghe cổng host 8085. Từ Codespaces, mở cổng qua **Ports**. Khi đăng ký máy chủ trong pgAdmin, dùng hostname `pgdatabase`.
- Nếu cổng host 5432 đang bận, đổi phần bên trái trong Compose, ví dụ `15432:5432`. Python bên ngoài dùng `--pg-port 15432`; pgAdmin vẫn dùng 5432 ở mạng nội bộ.

**Thử trước khi nạp.** Trong lệnh cuối, đổi tên database thành một tên không có thật và quan sát lỗi. Lỗi này khác với connection refused: Docker DNS và cổng đã hoạt động, nhưng tên DB chưa đúng.

## 3. Đọc dữ liệu và nạp theo lô

Đơn vị thực hành là **một chuyến taxi trên mỗi dòng**. Xác định cột ngày giờ, mã khu vực và số tiền trước khi nạp. CSV có tên cột, nhưng kiểu dữ liệu và cách biểu diễn trường trống phải do chương trình quyết định. Ví dụ, pandas dùng `Int64` có thể giữ giá trị thiếu trong cột số nguyên. Nén gzip giảm dung lượng truyền và cần giải nén khi đọc.

~~~bash
uv sync --locked
uv run python ingest_data.py --help
uv run python ingest_data.py --year 2021 --month 1 --chunksize 100000 --target-table yellow_taxi_data
docker compose exec pgdatabase psql -U root -d ny_taxi -c 'SELECT COUNT(*) FROM yellow_taxi_data;'
~~~

Trong [script](pipeline/ingest_data.py), `pd.read_csv(..., chunksize=...)` cho phép xử lý theo lô. `to_sql` ở lô đầu tạo bảng đích, rồi những lô sau ghi nối tiếp. Bộ nhớ cần cho một lô phụ thuộc độ rộng bảng và kiểu cột. Nếu máy hết RAM, giảm `--chunksize` và chạy lại vào bảng lab.

Script dùng chính sách thay bảng ở đầu lần chạy. Nếu tiến trình rơi giữa chừng, bảng đích có thể chứa dữ liệu chưa đầy đủ. Ở môi trường nghiệp vụ, hãy nạp vào bảng trung gian, kiểm tra rồi công bố bằng cách phù hợp với transaction của cơ sở dữ liệu. Module 2 sẽ minh họa chính sách khác dùng `COPY` và `MERGE`.

Nếu muốn thử đúng image mình build, xem [bài chạy script trong container](08-dockerizing-ingestion.md). Hãy dùng đúng Compose project, vì đổi tên project có thể tạo cả network lẫn volume khác.

## 4. Đọc số liệu đúng đơn vị và đúng kỳ

Mở `docker compose exec pgdatabase psql -U root -d ny_taxi` và chạy:

~~~sql
SELECT
    COUNT(*) AS all_rows,
    COUNT("PULocationID") AS rows_with_pickup_zone,
    MIN(tpep_pickup_datetime) AS first_pickup,
    MAX(tpep_pickup_datetime) AS last_pickup
FROM yellow_taxi_data;

SELECT COUNT(*) AS january_rows,
       COUNT(*) FILTER (WHERE total_amount IS NULL) AS missing_amounts,
       SUM(total_amount) AS total_in_source
FROM yellow_taxi_data
WHERE tpep_pickup_datetime >= TIMESTAMP '2021-01-01'
  AND tpep_pickup_datetime < TIMESTAMP '2021-02-01';
~~~

`COUNT(*)` đếm cả các dòng có giá trị thiếu. `COUNT(tên_cột)` đếm dòng có giá trị ở cột đó. `SUM` bỏ qua NULL, nên nên xem số dòng thiếu trước khi dùng tổng tiền. Khoảng ngày dạng **đóng ở đầu, mở ở cuối** giúp ghép hai tháng liền nhau mà hàng đúng 00:00 ngày đầu tháng sau chỉ thuộc một tháng. Tệp gắn nhãn tháng có thể chứa giờ đón ngoài tháng đó, vì vậy hai phép đếm có thể khác nhau.

### Bài tập có đáp án

Giả sử bảng tạm gồm ba dòng theo điểm A, A, B với số tiền lần lượt là 12, NULL và 5:

~~~sql
WITH sample(zone, amount) AS (
    VALUES ('A', 12), ('A', NULL), ('B', 5)
)
SELECT zone, COUNT(*) AS rows_seen, COUNT(amount) AS known_amounts, SUM(amount) AS total
FROM sample
GROUP BY zone
ORDER BY zone;
~~~

Khu A có 2 dòng, 1 số tiền đã biết và tổng 12. Khu B có 1 dòng và tổng 5. Nếu một bảng tra cứu có hai hàng mang cùng mã A, phép nối sẽ nhân đôi các chuyến A. Vì vậy luôn kiểm tra tính duy nhất của khoá bên bảng tra cứu trước khi nối.

## 5. Trạng thái, Terraform và bài tổng kết

`docker compose down` gỡ container và mạng dự án. Named volume vẫn giữ bảng. Muốn kiểm chứng, đếm dòng, dừng stack, mở lại **cùng project** và đếm lần nữa. Chỉ dùng `down -v` khi thực sự muốn xoá dữ liệu của lab.

Terraform bổ sung việc giữ state và so sánh cấu hình mong muốn với tài nguyên thực. Mở [lab Terraform/RustFS](13-terraform-docker-rustfs.md) và đọc [main.tf](terraform/local_rustfs/main.tf). Dự đoán `plan` sẽ liệt kê image, network, volume và container. Sau khi áp dụng, tạo một bucket thử, tải lên tệp nhỏ và kiểm tra lại cổng. Terraform lab dùng volume và cổng riêng với RustFS Module 3. Khi chạy `terraform destroy`, volume mà Terraform quản lý cũng bị gỡ.

**Hoàn thành khi:** Bạn chạy được một tháng taxi, biết giải thích vì sao pgAdmin dùng tên dịch vụ, và đối chứng được số dòng/tháng thay vì chỉ nhìn tiến độ Python. Ghi lại lệnh chạy, kết quả SQL và nguyên nhân của một lỗi bạn đã xử lý.

[Quay lại mục lục](README.md) · [Sang Airflow](../02-workflow-orchestration-airflow/tu-hoc.md)
