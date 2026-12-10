---
prev_url: 07-load-taxi-data-to-postgres.md
next_url: 09-etl-vs-elt.md
---
# Bài 08 · Lập lịch, thử lại và nạp bù PostgreSQL

**Đầu ra:** Nạp hai tháng Green Taxi, xác định tháng còn thiếu bằng SQL rồi tạo run cho chính tháng đó. Chuẩn bị PostgreSQL và chạy thành công bài 07 trước.

## Một DAG Run xử lý khoảng nào?

Trong [DAG lên lịch](dags/dag_05_postgres_taxi_scheduled.py), `CronDataIntervalTimetable("0 9 1 * *", timezone="UTC")` tạo mốc **09:00 UTC ngày 1 mỗi tháng**. Năm trường cron lần lượt là phút, giờ, ngày trong tháng, tháng và thứ. Giờ Việt Nam là **16:00**. Lịch Yellow dùng 10:00 UTC, tức 17:00 giờ Việt Nam.

| Thông tin của một run Green | Ví dụ |
| --- | --- |
| `data_interval_start` và logical date của run theo lịch | 2019-01-01 09:00 UTC |
| `data_interval_end` | 2019-02-01 09:00 UTC |
| Scheduler có thể lên lịch run từ | 2019-02-01 09:00 UTC |
| Tháng dùng để dựng tên file | 2019-01 |
| Wall-clock start khi backfill hôm nay | Ngày và giờ bạn chạy backfill |

`context["data_interval_start"].strftime("%Y-%m")` cho tháng logic. Vì nguồn là file tháng, pipeline chọn file theo nhãn này, kể cả khi CSV chứa một số chuyến có timestamp lệch kỳ. Không dùng `datetime.now()` để chọn file, vì run cho tháng 01 được xử lý hôm nay vẫn cần file tháng 01.

Hai lịch dùng chung mã nguồn và có hai DAG ID riêng. `05_postgres_taxi_scheduled` mặc định Green, `05_postgres_taxi_scheduled_yellow` mặc định Yellow. Bài lab dùng lịch **theo tháng**, phù hợp chu kỳ file. Khoảng dữ liệu lịch sử trong DAG là 2019–2020. `catchup=False` giới hạn việc tự tạo lịch sử khi bật DAG, còn `end_date` chặn lịch ở phạm vi lab. `max_active_runs=1` giữ một run hoạt động cho mỗi DAG khi scheduler chạy bình thường.

## Phân biệt bốn cách chạy lại

| Tình huống | Thao tác |
| --- | --- |
| Mạng đứt tạm thời ở lần tải | Retry tự động trong chính Task Instance, hai retry sau lần đầu theo mặc định DAG |
| Run đã có, một task failed và dependency trước còn dữ liệu | Grid → chọn task → **Clear** sau khi sửa nguyên nhân |
| Cần chạy thêm run cho tháng lịch sử còn thiếu | `airflow dags backfill` với mốc tháng |
| Muốn scheduler tự bù những interval theo lịch đã bỏ qua | Cấu hình `catchup=True`, xem kỹ khoảng thời gian trước khi áp dụng |

Nếu file tạm đã được cleanup, clear riêng task nạp sẽ đi tìm đường dẫn không còn tồn tại. Clear cả chuỗi liên quan bắt đầu từ extract, hoặc chạy DAG manual bài 07 với cùng tham số. `--reset-dagruns` tác động vào trạng thái run/task sẵn có. Bài tập dưới đây tạo các run còn thiếu với lệnh mặc định.

## Thực hành một tháng, rồi tìm chỗ thiếu

Dùng các mốc ISO có đúng giờ cron để biên bắt đầu và kết thúc rơi đúng vào logical date của run. Các lệnh dùng được trong bash và PowerShell.

```bash
docker compose exec airflow-scheduler airflow dags backfill -s 2019-01-01T09:00:00+00:00 -e 2019-01-01T09:00:00+00:00 05_postgres_taxi_scheduled
docker compose exec airflow-scheduler airflow dags backfill -s 2019-03-01T09:00:00+00:00 -e 2019-03-01T09:00:00+00:00 05_postgres_taxi_scheduled
```

Mở **Grid** và kiểm tra các lần chạy của tháng 01 và 03. Trong pgAdmin hoặc `psql`, chạy:

```sql
WITH expected(filename) AS (
    VALUES ('green_tripdata_2019-01.csv'),
           ('green_tripdata_2019-02.csv'),
           ('green_tripdata_2019-03.csv')
)
SELECT e.filename, COUNT(t.unique_row_id) AS loaded_rows
FROM expected e
LEFT JOIN public.green_tripdata t ON e.filename = t.filename
GROUP BY e.filename
ORDER BY e.filename;
```

Nếu tháng 02 có 0 dòng, chạy đúng interval đó:

```bash
docker compose exec airflow-scheduler airflow dags backfill -s 2019-02-01T09:00:00+00:00 -e 2019-02-01T09:00:00+00:00 05_postgres_taxi_scheduled
```

Chạy lại SQL và kiểm tra cả ba tháng đều có dòng. Để mở rộng một năm, dùng cùng lệnh với `-s 2019-01-01T09:00:00+00:00 -e 2019-12-01T09:00:00+00:00`. Chạy một loại taxi mỗi lượt để dễ quan sát I/O. Với DAG Yellow, dùng giờ `10:00:00` và hậu tố DAG `_yellow`.

**Tự giải thích:** Vì sao bạn dùng tên file từ XCom thay vì giờ hệ thống để tìm tháng? Nếu Airflow báo thành công nhưng SQL báo 0 dòng, bạn sẽ đọc log extract, kiểm tra DB đích và đối chiếu bảng nào?

[Tài liệu DAG Runs Airflow 2.10.3](https://airflow.apache.org/docs/apache-airflow/2.10.3/authoring-and-scheduling/dag-run.html) · [CLI backfill](https://airflow.apache.org/docs/apache-airflow/2.10.3/cli-and-env-variables-ref.html#backfill)

<!-- nav:start -->
[← Nạp dữ liệu taxi vào PostgreSQL](07-load-taxi-data-to-postgres.md) · [Chọn cách xử lý ETL hoặc ELT →](09-etl-vs-elt.md)
<!-- nav:end -->
