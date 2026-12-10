---
prev_url: 07-load-taxi-data-to-postgres.md
next_url: 09-etl-vs-elt.md
---
# Bài 08: Local DB — Learn Scheduling and Backfills

## 1. Từ chạy thủ công sang Lập lịch tự động (Scheduling)

Ở Bài 07, mỗi lần chạy ta phải nhập tay `year` và `month`. Trong thực tế, pipeline cần tự động chạy định kỳ và tự biết mình đang xử lý dữ liệu của tháng nào.

Trong Airflow, khái niệm quan trọng nhất khi lập lịch là **`logical_date`** (trước đây gọi là `execution_date`):
- Khi DAG có `schedule="0 9 1 * *"` (chạy lúc 09:00 UTC ngày mùng 1 hàng tháng), mỗi lần chạy tương ứng với một khoảng dữ liệu (`data_interval`).
- Trong [`dags/dag_05_postgres_taxi_scheduled.py`](dags/dag_05_postgres_taxi_scheduled.py), task `extract` lấy năm và tháng trực tiếp từ `logical_date`:
  ```python
  logical_date = context["logical_date"]
  year = logical_date.strftime("%Y")
  month = logical_date.strftime("%m")
  ```
- Nhờ vậy, **cùng một đoạn code** có thể chạy cho lịch hiện tại lẫn chạy bù quá khứ mà không cần sửa code!

## 2. Cấu hình quan trọng trong `05_postgres_taxi_scheduled`
- `start_date=datetime(2019, 1, 1)` và `end_date=datetime(2020, 12, 31)`: Giới hạn phạm vi thời gian hợp lệ của bộ dữ liệu khóa học.
- `catchup=False`: Rất quan trọng! Nếu để `catchup=True`, ngay khi bạn bật Unpause trên UI, Airflow sẽ đồng loạt tạo và chạy tất cả các tháng từ `2019-01` đến hiện tại. Để `False` giúp ta chủ động kiểm soát việc chạy bù bằng lệnh `backfill`.
- `max_active_runs=1`: Chạy tuần tự từng tháng một để PostgreSQL cục bộ không bị quá tải I/O.

## 3. Backfill là gì và cách chạy trong Airflow?

**Backfill** là quá trình chạy lại pipeline cho một khoảng thời gian trong quá khứ (ví dụ: nạp toàn bộ 12 tháng năm 2019 của Green Taxi).

> [!NOTE]
> Vì chạy trên máy cá nhân với PostgreSQL cục bộ, bài thực hành này chỉ backfill **Green Taxi năm 2019** (dung lượng nhẹ hơn Yellow Taxi rất nhiều).

Chạy lệnh sau trên PowerShell tại thư mục `02-workflow-orchestration-airflow`:

```powershell
docker compose exec airflow-scheduler airflow dags backfill `
  --start-date 2019-01-01 `
  --end-date 2019-12-01 `
  --reset-dagruns `
  05_postgres_taxi_scheduled
```

**Giải thích tham số:**
- `--start-date 2019-01-01` & `--end-date 2019-12-01`: Tạo 12 DAG Run ứng với 12 tháng của năm 2019 (`2019-01` đến `2019-12`).
- `--reset-dagruns`: Nếu một tháng nào đó đã từng chạy trước đây, reset lại trạng thái để chạy lại sạch sẽ.

## 4. Kiểm tra kết quả

1. Mở **Airflow UI → DAG `05_postgres_taxi_scheduled` → tab Grid**: Bạn sẽ thấy 12 cột tương ứng 12 tháng năm 2019 đang lần lượt chuyển sang màu xanh.
2. Mở **pgAdmin / DBeaver** và chạy truy vấn:
   ```sql
   SELECT filename, COUNT(*) AS row_count
   FROM public.green_tripdata
   WHERE filename LIKE 'green_tripdata_2019%'
   GROUP BY filename
   ORDER BY filename;
   ```
   **Kết quả mong đợi:** Đủ 12 dòng từ `green_tripdata_2019-01.csv` đến `green_tripdata_2019-12.csv`.

<!-- nav:start -->
[← Trước: Local DB: Load Taxi Data to Postgres](07-load-taxi-data-to-postgres.md) · [Tiếp theo: ETL vs ELT →](09-etl-vs-elt.md)
<!-- nav:end -->
