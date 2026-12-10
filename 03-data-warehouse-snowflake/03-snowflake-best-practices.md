---
video_url: https://www.youtube.com/watch?v=k81mLJVX08w
video_duration_seconds: 225
prev_url: 02-micro-partitions-vs-clustering.md
next_url: 04-internals-of-snowflake.md
---
# Bài 03 · Thực hành tối ưu Snowflake

Bài học này tổng hợp danh sách các thói quen tốt nhất (Best Practices) khi làm việc với Data Warehouse, tập trung vào 2 mục tiêu song hành: **Giảm chi phí (Cost Reduction)** và **Tăng tốc độ truy vấn (Query Performance)** — được chuyển thể từ BigQuery Best Practices sang Snowflake.

---

## 1. Giảm chi phí (Cost Reduction)

Trong mô hình Cloud Data Warehouse, câu query rẻ hơn gần như luôn là câu query **đọc ít dữ liệu hơn** và **chạy nhanh hơn**:

1. **Tránh `SELECT *`**:
   - Cả BigQuery và Snowflake đều lưu dữ liệu theo **cột (columnar)**. Mỗi cột được lưu trữ tách biệt bên trong từng micro-partition.
   - Nếu bảng có 20 cột nhưng bạn chỉ cần `PULocationID` và `fare_amount`, viết `SELECT "PULocationID", "fare_amount"` chỉ đọc đúng 2 cột đó. Viết `SELECT *` ép hệ thống giải nén và đọc toàn bộ 20 cột — lãng phí I/O, bộ nhớ và thời gian chạy Virtual Warehouse.
2. **Kiểm soát chi phí trước/khi chạy**:
   - Ở BigQuery, bạn xem ước lượng bytes ở góc phải trên trước khi bấm Run.
   - Ở Snowflake, bạn kiểm soát chi phí bằng cách:
     - Đặt `WAREHOUSE_SIZE = 'XSMALL'` cho phát triển/học tập.
     - Bật `AUTO_SUSPEND = 60` và `AUTO_RESUME = TRUE` để Warehouse tự tắt ngay sau 1 phút nhàn rỗi.
     - Đặt **Resource Monitors** để cảnh báo hoặc tự động dừng Warehouse nếu vượt ngưỡng credit tháng.
3. **Sử dụng bảng có Clustering cho bảng lớn**:
   - Như đã chứng minh ở [Bài 02](02-micro-partitions-vs-clustering.md), Clustering giúp bỏ qua phần lớn micro-partitions không liên quan.
4. **Hạn chế nạp dữ liệu kiểu Streaming Insert từng dòng nhỏ lẻ**:
   - Nạp từng dòng đơn lẻ liên tục vừa đắt (BigQuery Streaming Insert tính phí riêng; Snowflake `INSERT` đơn lẻ tạo ra hàng loạt micro-partitions siêu nhỏ gây phân mảnh).
   - Thay vào đó, hãy gom thành file Parquet theo lô (qua RustFS / Airflow / Snowpipe) rồi dùng `COPY INTO`.
5. **Materialize kết quả trung gian**:
   - Nếu bạn có một CTE (`WITH ...`) phức tạp được dùng lặp đi lặp lại trong nhiều bước phân tích tiếp theo, hãy lưu kết quả đó thành một bảng vật lý (ở `CORE` hoặc `DATA_WAREHOUSE`, hoặc dùng `dbt` ở Module 4) thay vì để mỗi query sau phải tính lại từ đầu.
6. **Tận dụng Query Result Cache**:
   - Snowflake tự động giữ kết quả của mọi câu query trong **24 giờ** (miễn là dữ liệu bảng gốc chưa thay đổi và câu SQL giống hệt). Lần chạy thứ 2 trả về kết quả từ Cloud Services Layer với **0 credit compute**.

---

## 2. Tăng tốc độ truy vấn (Query Performance)

1. **Luôn lọc trên cột Clustering Key**:
   - Nếu bảng được `CLUSTER BY (TO_DATE("tpep_pickup_datetime"), "VendorID")` nhưng câu `WHERE` của bạn lại bọc hàm lạ lên cột đó (ví dụ `WHERE YEAR("tpep_pickup_datetime") = 2024` hoặc không lọc theo ngày), bộ tối ưu có thể không tận dụng được micro-partition pruning. Hãy viết `WHERE "tpep_pickup_datetime" >= '2024-01-01' AND "tpep_pickup_datetime" < '2024-02-01'`.
2. **Phi chuẩn hóa (Denormalize) hợp lý cho dữ liệu phân tích**:
   - Trong OLTP ta tách ra nhiều bảng nhỏ để tránh trùng lặp; trong Data Warehouse ta thường gom sẵn các thuộc tính hay dùng vào bảng rộng (Wide Table) hoặc giữ Star Schema gọn nhẹ để tránh phải JOIN quá nhiều bảng lớn cùng lúc.
3. **Sử dụng dữ liệu bán cấu trúc (Semi-structured) đúng cách**:
   - BigQuery có `STRUCT` / `ARRAY` (nested & repeated columns); Snowflake có kiểu `VARIANT`, `OBJECT`, `ARRAY` cho phép lưu JSON/Parquet lồng nhau trong cùng một bảng mà vẫn truy vấn nhanh bằng cú pháp `col:field::TYPE`.
4. **Dùng dữ liệu ngoài (External Stage / External Table) đúng mức**:
   - Đọc trực tiếp từ file trên GCS/S3/Stage luôn chậm hơn (và trên BigQuery tốn chi phí hơn) so với đọc từ bảng đã được tối ưu hóa trong kho dữ liệu. Chỉ dùng Stage để khám phá nhanh hoặc làm bước đệm trước khi `COPY INTO` vào `STAGING`.
5. **Lọc dữ liệu trước khi JOIN (Filter early, Join late)**:
   - Nếu cần JOIN 2 bảng hàng trăm triệu dòng, hãy lọc điều kiện `WHERE` trên từng bảng trước (hoặc trong CTE) rồi mới `JOIN`, giúp giảm mạnh lượng dữ liệu phải shuffle qua mạng giữa các node trong Virtual Warehouse.
6. **Không hiểu nhầm `WITH` (CTE) là Prepared Statement / Cache**:
   - Một `WITH` clause chỉ đặt tên cho một subquery bên trong 1 câu SQL; nếu bạn gọi cùng 1 CTE ở 2 chỗ trong cùng query (hoặc qua nhiều query khác nhau), trừ khi optimizer tái sử dụng được, dữ liệu vẫn có thể bị quét lại.
7. **Tránh Oversharding (chia quá nhiều bảng nhỏ theo ngày)**:
   - Đừng tạo `trips_2024_01_01`, `trips_2024_01_02`, ..., `trips_2024_06_30` (180 bảng riêng lẻ). Hàng trăm bảng nhỏ khiến metadata phình to và `UNION ALL` rất chậm so với 1 bảng thống nhất có Micro-partitions & Clustering.

---

## 3. Các mẹo nâng cao khác

- **Hạn chế UDF viết bằng JavaScript/Python không cần thiết**: UDF chạy chậm hơn nhiều so với hàm SQL native của Snowflake/BigQuery (nhờ vectorized execution trên C++ engine).
- **Dùng hàm tổng hợp xấp xỉ (Approximate Aggregation)** khi làm dashboard khám phá trên tập dữ liệu cực lớn:
  - Trong BigQuery: `APPROX_COUNT_DISTINCT(col)` (HyperLogLog++).
  - Trong Snowflake: `APPROX_COUNT_DISTINCT(col)` hoặc `HLL(col)` — nhanh hơn gấp nhiều lần so với `COUNT(DISTINCT col)` chính xác khi chỉ cần độ chính xác ~98–99%.
- **Đặt `ORDER BY` ở ngoài cùng**: Chỉ sắp xếp kết quả ở câu `SELECT` cuối cùng (hoặc kèm `LIMIT`), không `ORDER BY` trong các subquery/CTE trung gian.
- **Tối ưu thứ tự JOIN (Join Pattern)**:
  - Trong hệ thống phân tán, khi JOIN bảng lớn với bảng nhỏ (ví dụ `yellow_tripdata` JOIN `taxi_zone_lookup` chỉ có 265 dòng), hệ thống sẽ phân tán bảng lớn ra các node và **broadcast** bảng nhỏ tới tất cả các node.
  - Để hiểu rõ tại sao kiến trúc phân tán xử lý cây thực thi như vậy, chúng ta sẽ tìm hiểu ở [Bài 04: Internals of Snowflake](04-internals-of-snowflake.md).

<!-- nav:start -->
[← Phân vùng vi mô và clustering](02-micro-partitions-vs-clustering.md) · [Snowflake lưu và truy vấn dữ liệu thế nào? →](04-internals-of-snowflake.md)
<!-- nav:end -->
