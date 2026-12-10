# Spark đọc và ghi Parquet trong RustFS

**Đầu ra:** dùng Spark SQL/DataFrame để tính lượt chuyến và tổng tiền theo ngày, điểm đón. Đọc và ghi trên cùng kho S3 của [Module 3](../03-data-warehouse-snowflake/README.md).

1. Chạy DAG `01_ingest_yellow_2024_minio` với `TAXI_MONTHS=01` và kiểm tra file `parquet/yellow_2024/yellow_tripdata_2024-01.parquet` trong bucket `nyc-taxi-lake`. Bạn cũng có thể dùng CLI ingestion của Module 3. Cổng RustFS host mặc định là 19000.
2. Mở terminal Linux/Codespaces có Java 17, hoặc terminal WSL2 của máy Windows trỏ tới đúng Docker host. Từ thư mục `06-batch`, cài riêng PySpark 3.5.3 cho bài thực hành:

```bash
uv venv --python 3.11
uv pip install pyspark==3.5.3
source .venv/bin/activate
java -version
```

3. Đặt credentials S3 của Module 3 cho S3A và chạy Spark. `hadoop-aws` cần khớp với Hadoop client 3.3.4 của distribution PySpark này.

```bash
export AWS_ACCESS_KEY_ID=minioadmin
export AWS_SECRET_ACCESS_KEY=minioadmin
export S3_ENDPOINT_URL=http://localhost:19000
spark-submit --master 'local[2]' --packages org.apache.hadoop:hadoop-aws:3.3.4 code/spark_rustfs.py \
  --input s3a://nyc-taxi-lake/parquet/yellow_2024/yellow_tripdata_2024-01.parquet \
  --output s3a://nyc-taxi-lake/parquet/batch/zone-daily/2024-01-v1
```

Credentials trong ví dụ là mặc định của lab riêng. Nếu bạn tùy chỉnh port hoặc credentials của Module 3, dùng giá trị tương ứng. `s3a://` là scheme của Hadoop client, còn endpoint HTTP là nơi server RustFS nghe request. Trong container cùng network với RustFS, endpoint là `http://rustfs:9000`. Từ terminal cùng host Docker, dùng port host.

Kiểm tra console RustFS thấy `part-*.parquet` và `_SUCCESS` trong prefix kết quả. So số lượt ở một ngày với một phép đếm độc lập. Mỗi lần thử dùng prefix version mới. Job báo lỗi nếu output đã tồn tại, để người học nhìn thấy lần ghi trùng.

Nếu đọc dữ liệu Flink từ [Module 7](../07-streaming/kafka-flink-rustfs.md), truyền `--source-format json` và `--input s3a://nyc-taxi-lake/raw/stream/rides/lab-01/`. Spark đọc raw JSON và ghi Parquet tổng hợp xuống prefix riêng.

[Spark và S3A trong RustFS](https://docs.rustfs.com/en/developer/integration/big-data/spark)

## Khi Spark không đọc được RustFS

- **Không có lớp S3A:** Kiểm tra `--packages org.apache.hadoop:hadoop-aws:3.3.4` và log tải thư viện.
- **Kết nối bị từ chối:** Kiểm tra RustFS Module 3, cổng 19000 và terminal hiện ở host nào.
- **AccessDenied:** Xác minh credential, bucket, endpoint và chế độ path-style. Chỉ ghi log tên bucket/đường dẫn, tránh ghi secret.
- **Đường dẫn đầu ra đã có:** Chọn một prefix phiên bản mới cho bài thử. Chỉ thay kết quả cũ khi bạn đã xác định kỳ cần ghi đè.

Để đối chiếu kết quả, chọn một điểm đón và một ngày, lọc tệp đầu vào bằng cùng điều kiện và đếm trực tiếp. Nếu số dòng khác nhau, kiểm tra các hàng không có ngày hoặc mã điểm đón vì script loại chúng trước khi nhóm.
