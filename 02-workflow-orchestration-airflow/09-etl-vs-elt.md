---
prev_url: 08-scheduling-and-backfills.md
next_url: 10-setup-minio-and-snowflake.md
---
# Bài 09 · Chọn cách xử lý ETL hoặc ELT

## 1. Phân biệt ETL và ELT

Trong Bài 07–08, chúng ta đã xây dựng pipeline theo mô hình **ETL** truyền thống trên PostgreSQL:
- **E (Extract)**: Tải dữ liệu CSV từ GitHub.
- **T (Transform)**: Xử lý, làm sạch hoặc sinh cột hash trước/trong quá trình nạp staging.
- **L (Load)**: Lưu vào bảng đích trong PostgreSQL.

Với bài phân tích nhiều tháng, **ELT** phù hợp khi nhóm muốn giữ dữ liệu thô và chạy các truy vấn biến đổi trên kho dữ liệu:
- **E (Extract)**: Trích xuất dữ liệu thô từ nguồn.
- **L (Load)**: Đẩy thẳng dữ liệu thô lên **Data Lake (Object Storage)** để lưu trữ rẻ và bền vững, sau đó nạp nguyên trạng vào vùng **RAW của Cloud Data Warehouse**.
- **T (Transform)**: Tận dụng sức mạnh tính toán phân tán (MPP) của Cloud Data Warehouse để biến đổi dữ liệu bằng SQL/dbt thành các bảng Staging và Mart phục vụ phân tích.

## 2. So sánh chi tiết ETL vs ELT

| Tiêu chí | ETL (PostgreSQL Local) | ELT (S3 cục bộ + Snowflake + dbt) |
| :--- | :--- | :--- |
| **Thứ tự xử lý** | Extract → Transform → Load | Extract → Load (Lake + DW RAW) → Transform |
| **Nơi tính toán Transform** | Máy cục bộ / Python / Staging nhỏ | Cloud Data Warehouse (**Snowflake**) điều phối bởi **dbt** |
| **Lưu trữ dữ liệu thô** | Không giữ lâu (xóa sau khi nạp) | Giữ lại toàn bộ bản gốc trên **Data Lake (S3 cục bộ)** để tái xử lý khi cần |
| **Khả năng mở rộng** | Giới hạn bởi phần cứng máy cá nhân | Tách biệt Compute & Storage trên Snowflake, scale dễ dàng |

## 3. Kiến trúc S3, Snowflake và dbt

- **S3 cục bộ** giữ CSV bằng RustFS trong Docker.
- **Snowflake** giữ file trong Internal Stage rồi nạp vào các bảng RAW.
- **dbt** định nghĩa và kiểm thử các model phân tích chạy trên Snowflake.

Snowflake chạy ngoài mạng Compose, còn hostname `minio` chỉ có nghĩa bên trong mạng đó. Task Airflow có thể kết nối cả S3 nội bộ lẫn Snowflake. Nó tải file từ S3 xuống container, dùng `PUT` để đưa file lên Internal Stage, rồi gửi lệnh `COPY INTO` và `MERGE`. Sau khi nạp, dbt chạy SQL trong Snowflake để tạo staging và marts.

## Theo dõi một chuyến và chọn nơi biến đổi

Ví dụ một dòng Green Taxi có pickup lúc 08:00, `fare_amount=11` và `total_amount=15.38`. Luồng bài 07 dùng Python tải/giải nén, PostgreSQL nạp staging rồi tính khóa và hợp nhất vào bảng đích. Phần chuẩn hóa và công bố dữ liệu diễn ra trong PostgreSQL. Luồng bài 11 giữ thêm bản CSV ở S3, nạp file vào RAW của Snowflake, rồi dbt chuẩn hóa cột và tổng hợp doanh thu trong kho. Cả hai luồng đều có thể thực hiện bước kỹ thuật lúc nạp như parse CSV hoặc chống trùng, dù vị trí xử lý phân tích khác nhau.

**Bài tự làm:** Nếu tài chính đổi cách tính doanh thu, chỉ ra file, bảng hoặc model bạn sẽ dùng để tái tính. Nếu API đầu vào chứa cột thông tin cá nhân không được lưu vào kho, đặt bước kiểm tra và loại cột ở ranh giới nào? Nếu job phải chạy lại hai lần, nêu câu SQL để xác nhận tổng doanh thu không bị nhân đôi.

<!-- nav:start -->
[← Lập lịch, thử lại và nạp bù PostgreSQL](08-scheduling-and-backfills.md) · [Cấu hình S3 cục bộ và Snowflake →](10-setup-minio-and-snowflake.md)
<!-- nav:end -->
