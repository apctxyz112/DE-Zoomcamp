---
video_url: https://www.youtube.com/watch?v=-CqXf7vhhDs
video_duration_seconds: 463
prev_url: 01-data-warehouse-and-snowflake.md
next_url: 03-snowflake-best-practices.md
---
# Bài 02: Micro-partitions vs Clustering

Ở [Bài 01](01-data-warehouse-and-snowflake.md), chúng ta đã thấy bảng có `CLUSTER BY` giúp giảm mạnh lượng dữ liệu phải quét. Bài này đi sâu vào cơ chế lưu trữ vật lý, so sánh cách **BigQuery (Partitioning + Clustering)** hoạt động với cách **Snowflake (Automatic Micro-partitions + Clustering Keys)** giải quyết cùng bài toán, và bộ tiêu chí quyết định khi nào nên dùng.

---

## 1. Các tùy chọn Partitioning trong lý thuyết gốc (BigQuery)

Trong BigQuery, khi tạo bảng phân vùng (`PARTITION BY`), bạn có 3 lựa chọn:
1. **Time-unit column**: Phân vùng theo cột `DATE` hoặc `TIMESTAMP` (ví dụ `tpep_pickup_datetime`).
2. **Ingestion time**: BigQuery tự phân vùng theo thời điểm dòng dữ liệu được chèn vào qua pseudo-column `_PARTITIONTIME`.
3. **Integer range**: Chia một cột số nguyên thành các khoảng đều nhau (ví dụ `0–9999`, `10000–19999`).

Về độ chi tiết (Granularity) theo thời gian:
- **Daily (theo ngày — mặc định)**: Phù hợp khi dữ liệu phân bố đều và dung lượng trung bình mỗi ngày đủ lớn.
- **Hourly (theo giờ)**: Dùng cho dữ liệu khổng lồ cần xử lý theo từng giờ. Tuy nhiên BigQuery giới hạn **tối đa 4,000 partitions/bảng**, nên phân vùng theo giờ dễ chạm giới hạn (chỉ chứa được ~166 ngày nếu không đặt partition expiration).
- **Monthly / Yearly**: Dùng khi dữ liệu ít nhưng trải dài qua nhiều năm (tránh tạo quá nhiều partition rỗng hoặc quá nhỏ `< 1 GB`).

---

## 2. Cách Snowflake giải quyết: Automatic Micro-partitions

Snowflake tiếp cận bài toán này theo hướng **tự động hóa hoàn toàn lớp phân vùng vật lý**:
- Bạn **không cần** (và không có cú pháp) khai báo `PARTITION BY` khi tạo bảng chuẩn trong Snowflake.
- Mọi bảng Snowflake tự động được chia thành các khối bất biến gọi là **Micro-partitions**, mỗi khối chứa từ **50 MB đến 500 MB dữ liệu chưa nén** (sau khi nén columnar chỉ còn vài chục MB).
- Với mỗi micro-partition, Cloud Services Layer của Snowflake tự động ghi nhận metadata:
  - Giá trị **Min / Max** của từng cột trong micro-partition đó.
  - Số lượng giá trị `NULL` và số lượng giá trị `DISTINCT`.
- Khi bạn chạy query có `WHERE TO_DATE("tpep_pickup_datetime") = '2024-06-15'`, Query Optimizer kiểm tra Min/Max của từng micro-partition và **loại bỏ ngay các micro-partition không chứa ngày `2024-06-15`** (gọi là **Static & Dynamic Partition Pruning**).
- **Ưu điểm lớn so với BigQuery**: Không có giới hạn 4,000 partitions! Một bảng Snowflake có thể chứa hàng triệu micro-partitions một cách mượt mà.

---

## 3. Clustering Keys (`CLUSTER BY`) hoạt động như thế nào?

Nếu dữ liệu nạp vào bảng theo đúng thứ tự thời gian (ví dụ nạp từng tháng 01 → 02 → 03), bản thân các micro-partitions đã tự nhiên được sắp xếp tốt theo ngày. Nhưng nếu:
- Dữ liệu nạp lộn xộn nhiều ngày/nhiều nguồn cùng lúc, hoặc
- Bạn thường xuyên lọc theo **nhiều cột** (ví dụ vừa lọc theo `DATE(tpep_pickup_datetime)` vừa lọc theo `VendorID` hoặc `PULocationID`),

thì một ngày cụ thể hoặc một `VendorID` cụ thể có thể bị rải rác ở hầu hết mọi micro-partition → Snowflake không thể prune hiệu quả.

Lúc này ta định nghĩa **Clustering Key**:
```sql
CREATE OR REPLACE TABLE NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered
CLUSTER BY (TO_DATE("tpep_pickup_datetime"), "VendorID")
AS
SELECT * FROM NYC_TAXI_DB.STAGING.yellow_tripdata_2024;
```

### Quy tắc quan trọng của `CLUSTER BY`
1. **Thứ tự cột rất quan trọng**: Snowflake co-locate (gom các dòng có giá trị gần nhau vào cùng micro-partition) theo thứ tự từ trái sang phải. Nếu viết `CLUSTER BY (a, b)`, bảng được sắp theo `a` trước, rồi trong cùng giá trị `a` mới sắp theo `b`.
2. **Độ chọn lọc & Cardinality**:
   - Đặt cột thường xuyên dùng trong `WHERE` / `BETWEEN` và có cardinality vừa phải (như `TO_DATE(tpep_pickup_datetime)`) lên trước.
   - Có thể đặt biểu thức trong `CLUSTER BY` (ví dụ `TO_DATE("tpep_pickup_datetime")` thay vì giữ nguyên timestamp từng giây — vì timestamp từng giây có cardinality quá cao, làm giảm hiệu quả gom nhóm cho các cột đứng sau như `"VendorID"`).
3. **Giới hạn số cột**: BigQuery cho tối đa 4 cột clustering; Snowflake khuyến nghị tối đa 3–4 cột (hoặc biểu thức) là đủ để đạt hiệu quả tối ưu.

---

## 4. So sánh tiêu chí chọn Partitioning vs Clustering (Áp dụng cho thiết kế bảng)

Trong bài giảng gốc, giảng viên đưa ra 5 tiêu chí để chọn giữa Partitioning và Clustering:

| Tiêu chí | Partitioning (BigQuery) | Clustering (BigQuery / Snowflake `CLUSTER BY`) |
|---|---|---|
| **Chi phí ước lượng trước** | Biết trước chi phí trước khi chạy (Estimate chính xác theo partition) | BigQuery không ước lượng trước được phần clustering; Snowflake không tính tiền theo bytes quét mà tính theo thời gian Virtual Warehouse |
| **Độ mịn (Granularity)** | Thô hơn (theo ngày/giờ/tháng) | Mịn hơn, gom nhóm sâu bên trong dữ liệu |
| **Quản trị vòng đời** | Xóa/di chuyển từng partition dễ dàng | Không quản lý xóa ở mức cluster key |
| **Số lượng cột** | Chỉ phân vùng được theo **1 cột** | Hỗ trợ **nhiều cột** (`CLUSTER BY (col1, col2, ...)`) |
| **Cardinality cao** | Gây vỡ giới hạn 4,000 partitions (BigQuery) | Xử lý tốt cột có nhiều giá trị phân biệt |

### Khi nào Clustering vượt trội (và khi nào KHÔNG nên dùng)?
- **Nên dùng Clustering khi**:
  - Bảng lớn (thường từ **vài trăm GB đến nhiều TB**).
  - Bảng có nhiều cột lọc đồng thời (`date` + `VendorID` + `PULocationID`).
  - Partition theo cột đó sẽ tạo ra quá nhiều phần nhỏ `< 1 GB`.
- **KHÔNG nên dùng Clustering khi**:
  - Bảng nhỏ (`< 1 GB` hoặc chỉ có vài chục micro-partitions): Lúc này cả bảng chỉ nằm gọn trong vài micro-partition, việc duy trì metadata và **Automatic Reclustering** sẽ tốn thêm chi phí mà tốc độ gần như không đổi.

---

## 5. Automatic Reclustering (Tái sắp xếp tự động)

Khi có dữ liệu mới được `INSERT` / `COPY INTO` / `MERGE` vào một bảng đã khai báo `CLUSTER BY`, các micro-partition mới có thể có dải giá trị chồng lấn (overlap) với các micro-partition cũ, làm giảm hiệu quả pruning theo thời gian.

Cả BigQuery và Snowflake đều có cơ chế **Automatic Reclustering** chạy ngầm:
- **BigQuery**: Miễn phí, tự động sắp xếp lại trong từng partition.
- **Snowflake**: Tự động chạy dịch vụ nền để gom lại các micro-partition bị chồng lấn (lưu ý trên Snowflake, Automatic Reclustering tiêu tốn một lượng nhỏ background credits, nên chỉ bật `CLUSTER BY` cho những bảng lớn thực sự cần thiết).

### Cách kiểm tra độ "gọn" của Clustering trên Snowflake
Bạn có thể kiểm tra chất lượng clustering của bảng bất kỳ lúc nào bằng hàm hệ thống (miễn phí, chỉ đọc metadata):

```sql
SELECT SYSTEM$CLUSTERING_INFORMATION(
    'NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered',
    '(TO_DATE("tpep_pickup_datetime"), "VendorID")'
);
```
Kết quả JSON trả về cho biết:
- `total_partition_count`: Tổng số micro-partitions của bảng.
- `average_overlaps`: Trung bình số micro-partitions bị chồng lấn dải giá trị (càng gần `0` càng tốt).
- `average_depth`: Độ sâu chồng lấn trung bình (càng gần `1` thì pruning càng hoàn hảo).

---

## 6. Bài tập tư duy
Với tập dữ liệu **FHV 2019** (`fhv_tripdata_2019-*.csv`) trong Homework:
- Nếu truy vấn luôn lọc theo `DATE(dropOff_datetime) BETWEEN '2019-01-01' AND '2019-03-31'` và `dispatching_base_num IN ('B00987', 'B02279', 'B02060')`, bạn sẽ viết mệnh đề `CLUSTER BY` như thế nào trong Snowflake?
- Đáp án: `CLUSTER BY (TO_DATE("dropOff_datetime"), "dispatching_base_num")` — đặt cột ngày lọc theo khoảng (`BETWEEN`) lên trước, cột mã hãng xe (`IN`) theo sau!

<!-- nav:start -->
[← Trước: Data Warehouse and Snowflake](01-data-warehouse-and-snowflake.md) · [Tiếp theo: Snowflake Best Practices →](03-snowflake-best-practices.md)
<!-- nav:end -->
