# Đưa kết quả Spark vào Snowflake

Bài này nhận prefix kết quả từ [Spark đọc và ghi Parquet trong RustFS](13-spark-rustfs.md). Spark làm nhiệm vụ xử lý file và nhóm dữ liệu. Snowflake cung cấp bảng SQL phục vụ phân tích và BI.

1. Trong Console RustFS của Module 3, mở `nyc-taxi-lake/parquet/batch/zone-daily/2024-01-v1/` và tải các file `part-*.parquet` về thư mục riêng. Với bài nhỏ bạn có thể thao tác qua Console. Xác định cột `PICKUP_DATE`, `PICKUP_LOCATION_ID`, `TRIP_COUNT` và `TOTAL_AMOUNT` trong Spark.
2. Trong Snowsight, tạo stage riêng cho bài Spark. Dùng database, role và warehouse được cấp:

```sql
CREATE STAGE IF NOT EXISTS NYC_TAXI_DB.STAGING.SPARK_ZONE_STAGE;
CREATE TABLE IF NOT EXISTS NYC_TAXI_DB.STAGING.SPARK_ZONE_DAILY (
    PICKUP_DATE DATE,
    PICKUP_LOCATION_ID INTEGER,
    TRIP_COUNT NUMBER,
    TOTAL_AMOUNT NUMBER(18, 2)
);
```

3. Trong Snowsight dùng tính năng upload local files của Internal Stage, chọn các file `part-*.parquet`. Nếu dùng terminal với Snowflake CLI/Connector hỗ trợ `PUT`, bạn có thể tải lên qua `PUT file:///.../part-*.parquet @NYC_TAXI_DB.STAGING.SPARK_ZONE_STAGE AUTO_COMPRESS=FALSE;`.
4. Nạp vào Snowflake và kiểm tra:

```sql
COPY INTO NYC_TAXI_DB.STAGING.SPARK_ZONE_DAILY
FROM @NYC_TAXI_DB.STAGING.SPARK_ZONE_STAGE
FILE_FORMAT = (TYPE = PARQUET)
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
PATTERN = '.*[.]parquet';

SELECT pickup_date, SUM(trip_count), SUM(total_amount)
FROM NYC_TAXI_DB.STAGING.SPARK_ZONE_DAILY
GROUP BY pickup_date
ORDER BY pickup_date;
```

So tổng theo ngày với kết quả Spark. Cùng tên file và cùng target dùng lịch sử COPY của Snowflake. Hai bản Spark xuất riêng có thể sinh tên file mới dù cùng tháng, vì vậy chỉ nạp một bản của mỗi kỳ vào bảng này. Nếu cần chạy lặp theo nghiệp vụ, dùng bảng staging theo kỳ và merge theo `pickup_date, pickup_location_id` trước khi công bố dữ liệu.

[Snowflake PUT](https://docs.snowflake.com/en/sql-reference/sql/put) · [COPY INTO table](https://docs.snowflake.com/en/sql-reference/sql/copy-into-table)
