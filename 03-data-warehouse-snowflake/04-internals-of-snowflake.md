---
video_url: https://www.youtube.com/watch?v=eduHi1inM4s
video_duration_seconds: 366
prev_url: 03-snowflake-best-practices.md
next_url: 05-machine-learning-with-snowflake.md
---
# Bài 04: Internals of Snowflake (và đối chiếu với BigQuery)

Trong [Bài 03](03-snowflake-best-practices.md), bạn đã nắm các nguyên tắc tối ưu chi phí và tốc độ. Để hiểu *tại sao* những nguyên tắc đó lại hiệu quả (ví dụ: tại sao `SELECT *` tốn kém, tại sao các node có thể đọc dữ liệu song song mà không nghẽn cổ chai), bài này mở "nắp capo" để xem kiến trúc bên trong của **Snowflake** và đối chiếu 1-1 với **BigQuery (`Colossus` – `Jupiter` – `Dremel`)** trong bài giảng gốc.

---

## 1. Bức tranh kiến trúc tổng thể

### Kiến trúc BigQuery (Gốc)
BigQuery gồm 3 trụ cột:
1. **Colossus**: Hệ thống lưu trữ phân tán lưu dữ liệu dạng cột (columnar).
2. **Jupiter**: Mạng nội bộ trong trung tâm dữ liệu Google đạt băng thông ~1 Terabit/giây, kết nối Storage và Compute mà không bị trễ.
3. **Dremel**: Bộ máy thực thi truy vấn phân tán theo cấu trúc cây (Serving Tree: Root → Mixers → Leaf Nodes).

### Kiến trúc 3 lớp của Snowflake (Tương đương)
Snowflake là hệ thống **Hybrid Shared-Disk + Shared-Nothing** gồm 3 lớp hoàn toàn độc lập:

1. **Database Storage Layer (Tương đương Colossus)**
   - Dữ liệu khi nạp vào Snowflake được tổ chức lại thành các **Micro-partitions** nén, bất biến (immutable), lưu theo cột (columnar) trên Cloud Object Storage (AWS S3 / GCS / Azure Blob).
   - Vì Storage tách biệt khỏi Compute, nếu dữ liệu tăng gấp 10 lần vào ngày mai, bạn chỉ trả thêm tiền lưu trữ object storage giá rẻ — không phải nâng cấp CPU/RAM của server tính toán.

2. **Query Processing / Compute Layer — Virtual Warehouses (Tương đương Dremel)**
   - Gồm một hoặc nhiều **Virtual Warehouse** độc lập (`XSMALL` = 1 node, `SMALL` = 2 nodes, `MEDIUM` = 4 nodes, `LARGE` = 8 nodes...).
   - Mỗi Virtual Warehouse là một cụm máy chủ **MPP (Massively Parallel Processing)** có CPU, RAM và ổ đĩa **SSD Local Cache** riêng.
   - Khi nhiều team dùng chung một bảng (ví dụ: team Data Engineering chạy Airflow ETL trên `ETL_WH`, team BI chạy Power BI trên `BI_WH`), hai Virtual Warehouse **không tranh chấp CPU/RAM của nhau** nhưng vẫn đọc cùng một nguồn dữ liệu duy nhất trên Storage Layer.

3. **Cloud Services Layer (Bộ não điều phối)**
   - Chạy liên tục trên cloud để xử lý: xác thực & phân quyền (RBAC), quản lý transaction (ACID), tối ưu hóa truy vấn (Query Optimizer), **Metadata của toàn bộ Micro-partitions** (min/max/null count), và **Query Result Cache (24 giờ)**.
   - Nhờ Cloud Services giữ metadata của từng micro-partition, nhiều câu lệnh như `SELECT COUNT(*) FROM table` hoặc `SELECT MIN(date), MAX(date) FROM table` có thể trả về kết quả **ngay lập tức từ metadata** mà thậm chí không cần bật Virtual Warehouse!

---

## 2. Lưu trữ hướng hàng (Record-oriented) vs Lưu trữ hướng cột (Column-oriented)

Đây là khái niệm quan trọng nhất giải thích sức mạnh của Data Warehouse hiện đại:

- **Record-oriented (Hướng hàng — như CSV, PostgreSQL)**:
  Mỗi dòng (`r1`, `r2`, ...) được lưu liên tiếp thành một khối: `[r1_col1, r1_col2, r1_col3, ...], [r2_col1, r2_col2, ...]`. Cách này rất tốt khi bạn cần đọc/ghi **trọn vẹn 1 dòng** (như lấy thông tin 1 đơn hàng trong OLTP). Nhưng nếu bạn chỉ muốn tính `AVG(fare_amount)` trên 20 triệu dòng, hệ thống vẫn phải đọc toàn bộ 20 cột của cả 20 triệu dòng từ đĩa lên!

- **Column-oriented (Hướng cột — BigQuery, Snowflake, Parquet)**:
  Tất cả giá trị của cùng một cột được lưu liền kề nhau: `[col1_r1, col1_r2, ...], [col2_r1, col2_r2, ...]`.
  Lợi ích vượt trội:
  1. **Chỉ đọc cột cần thiết (Column Pruning)**: Khi chạy `SELECT "PULocationID" FROM yellow_tripdata`, các cột còn lại (`trip_distance`, `fare_amount`, `store_and_fwd_flag`...) hoàn toàn không bị đụng tới.
  2. **Nén cực tốt (High Compression)**: Các giá trị trong cùng 1 cột có cùng kiểu dữ liệu và thường lặp lại nhiều (ví dụ `VendorID` chỉ có `1` hoặc `2`, `payment_type` chỉ có `1..5`), nên thuật toán nén (Dictionary / Run-Length Encoding) nén nhỏ hơn gấp 5–10 lần so với CSV.
  3. **Tính toán Vectorized**: CPU xử lý hàng loạt giá trị cùng kiểu trong cache L1/L2 cực nhanh.

---

## 3. Cách truy vấn được thực thi phân tán (Dremel Tree vs Snowflake MPP)

Giả sử bạn chạy câu truy vấn:
```sql
SELECT A, COUNT(B)
FROM T
GROUP BY A;
```

### Trong BigQuery (Dremel Serving Tree)
1. **Root Server**: Nhận câu SQL, viết lại thành kế hoạch phân tán: thay vì đếm trực tiếp ở một chỗ, nó biến `COUNT(B)` thành `SUM(C)` (cộng các kết quả đếm cục bộ từ tầng dưới), chia nhỏ phạm vi dữ liệu thành các lát `R1 .. Rn`.
2. **Mixers (Tầng trung gian)**: Nhận các lát từ Root, tiếp tục chia nhỏ hơn và gửi xuống các Leaf Nodes.
3. **Leaf Nodes**: Đọc trực tiếp từng cột từ Colossus, thực hiện lọc và đếm cục bộ trên lát dữ liệu của mình rồi trả về Mixers.
4. **Tổng hợp**: Mixers gom kết quả trung gian trả lên Root Server để cộng gộp thành kết quả cuối cùng.

### Trong Snowflake (Virtual Warehouse MPP + Cloud Services)
1. **Cloud Services (Optimizer)**: Phân tích SQL, kiểm tra Metadata để **prune** các micro-partitions không thỏa mãn điều kiện `WHERE`, sau đó lập Execution Plan chia đều các micro-partitions còn lại cho các worker nodes trong Virtual Warehouse.
2. **Worker Nodes (Parallel Scan & Local Aggregation)**: Mỗi node đọc song song các micro-partitions được giao từ Storage Layer (hoặc từ Local SSD Cache nếu trước đó đã từng đọc), thực hiện lọc cột, lọc dòng và `COUNT(B)` cục bộ.
3. **Exchange / Shuffle & Final Aggregation**: Các kết quả trung gian theo nhóm `A` được trao đổi (hash-partitioned) giữa các worker nodes để tính `SUM` cuối cùng và trả về cho client.

Nếu toàn bộ dữ liệu phải xử lý trên 1 máy đơn lẻ, thời gian chạy sẽ tăng tuyến tính hoặc sập vì hết RAM khi dữ liệu lên tới hàng chục TB. Nhờ kiến trúc chia nhỏ và đẩy tính toán xuống nhiều node song song, cả BigQuery và Snowflake đều scale mượt mà.

---

## 4. Kiểm chứng thực tế trong Snowflake

Trong bài Homework ([sql/03_snowflake_hw.sql](sql/03_snowflake_hw.sql)), bạn sẽ thực hành kiểm chứng chính cơ chế Columnar + Micro-partition Pruning này bằng cách:
- Chạy `SELECT "PULocationID"` vs `SELECT "PULocationID", "DOLocationID"` và quan sát `BYTES_SCANNED` tăng tương ứng do phải đọc thêm 1 cột nữa.
- Chạy query lọc ngày trên bảng `CORE` (non-clustered) vs `DATA_WAREHOUSE` (clustered) và xem **Query Profile** trong Snowsight để thấy số `Partitions scanned` giảm rõ rệt.

---

## 5. Tài liệu tham khảo thêm
- [Snowflake Architecture Overview](https://docs.snowflake.com/en/user-guide/intro-key-concepts)
- [Understanding Micro-partitions & Data Clustering](https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions)
- [Dremel Paper (Google Research)](https://research.google/pubs/pub36632/)

<!-- nav:start -->
[← Trước: Snowflake Best Practices](03-snowflake-best-practices.md) · [Tiếp theo: Machine Learning with Snowflake & Python →](05-machine-learning-with-snowflake.md)
<!-- nav:end -->
