---
prev_url: 04-postgres-docker.md
next_url: 06-ingestion-script.md
---
# 05 · Đọc dữ liệu NYC Taxi trước khi nạp

Một dòng biểu diễn một chuyến taxi. Bài này dùng Yellow Taxi, trong đó `tpep_pickup_datetime` và `tpep_dropoff_datetime` là thời điểm đón/trả khách. Một tệp tải về theo tháng có thể chứa một số dòng lệch kỳ, nên phân biệt tháng đặt tên tệp với tháng suy ra từ thời điểm chuyến đi.

~~~python
import pandas as pd

url = (
    "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/"
    "yellow/yellow_tripdata_2021-01.csv.gz"
)
sample = pd.read_csv(url, nrows=100, parse_dates=["tpep_pickup_datetime"])
print(sample.dtypes)
print(sample[["tpep_pickup_datetime", "PULocationID", "total_amount"]].head())
~~~

CSV tự mang tên cột nhưng không mô tả rõ kiểu dữ liệu. Dữ liệu số nguyên có thể có giá trị thiếu; pandas hỗ trợ kiểu `Int64` để biểu diễn trường hợp này. Khi đọc tệp lớn, dùng `chunksize` để giữ từng phần trong bộ nhớ.

**Bài tập**

Tìm cột mã địa điểm, cột số tiền và cột thời gian. Kiểm tra `sample.isna().sum()` rồi ghi nhận một cột có giá trị thiếu.

[Tiếp theo: Chạy script nạp](06-ingestion-script.md)
