# Airflow từ DAG đầu tiên đến vận hành

Bài thực hành mở rộng cho [Bài 04](04-airflow-concepts.md) và [Bài 08](08-scheduling-and-backfills.md). Dùng Airflow **2.10.3**, `LocalExecutor` và stack Compose của module. Học xong bạn có thể tự viết DAG, chạy thử từ CLI, quan sát trạng thái và giải thích kết quả khi chạy lại.

## 1. File Python và thời điểm code thực thi

Mỗi lần Airflow đọc file DAG, phần cấp module và thân hàm được trang trí bằng `@dag` chạy để **xây đồ thị**. Phần thân của hàm `@task` chạy khi executor thực thi task. Đặt đọc API, đọc bí mật và truy vấn DB trong task để parser có thể dựng đồ thị nhanh và lặp lại được. Gọi hàm đã trang trí tại dòng `file_lab()` để tạo DAG ở cấp module.

Tạo file `dags/lab_airflow_basics.py` bên cạnh các DAG của repo:

```python
from datetime import timedelta
import logging

import pendulum
from airflow.decorators import dag, task
from airflow.models.param import Param
from airflow.operators.python import get_current_context

logger = logging.getLogger(__name__)


@dag(
    dag_id="lab_airflow_basics",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    params={"month": Param("2020-01", type="string", pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$")},
    default_args={"retries": 1, "retry_delay": timedelta(seconds=10)},
    tags=["lab"],
)
def file_lab():
    @task
    def choose_file() -> str:
        month = get_current_context()["params"]["month"]
        return f"green_tripdata_{month}.csv"

    @task
    def inspect_file(filename: str) -> dict:
        logger.info("Input file: %s", filename)
        return {"filename": filename, "taxi": "green"}

    @task(execution_timeout=timedelta(seconds=30))
    def report(info: dict) -> None:
        logger.info("Ready to process %s", info["filename"])

    report(inspect_file(choose_file()))


file_lab()
```

Ở đây task chọn tên file bằng Params. Làm vậy phù hợp cho một lần chạy thủ công. Bài 08 có ví dụ chọn tháng của một lần chạy theo lịch bằng `data_interval_start`.

```bash
docker compose exec airflow-scheduler airflow dags list-import-errors
docker compose exec airflow-scheduler airflow dags list
docker compose exec airflow-scheduler airflow tasks list lab_airflow_basics --tree
docker compose exec airflow-scheduler airflow dags test lab_airflow_basics 2024-01-01
```

`dags test` thực thi code task thật. Nếu DAG nạp warehouse, lệnh test cũng có thể ghi dữ liệu. Lab trên chỉ tạo tên file và in log nên có thể chạy trực tiếp. Bạn cũng có thể unpause DAG rồi trigger trên UI với `month=2020-02`. Graph có ba task, `choose_file` tạo XCom là `green_tripdata_2020-02.csv` và `report` in tên tương ứng. Giá trị `2020-13` bị form/schema từ chối.

## 2. DAG, run, task, task instance và attempt

| Thuật ngữ | Ví dụ của lab |
| --- | --- |
| DAG | `lab_airflow_basics`, gồm định nghĩa ba bước và cấu hình |
| DAG Run | Lần bạn trigger với tháng 02, có run ID riêng |
| Task | Định nghĩa bước `inspect_file` |
| Task Instance | `inspect_file` trong run tháng 02 |
| Attempt | Lần thử thứ nhất hoặc lần thử lại của task instance |
| XCom | Giá trị task ghi cho run tương ứng, ví dụ tên file |
| Log | Kết quả ghi của một attempt, truy xuất từ Grid hoặc Graph |

Các trạng thái hay gặp ở task instance:

| Trạng thái | Nghĩa |
| --- | --- |
| `scheduled` → `queued` → `running` | Airflow đã lập lịch, đã giao hàng đợi và đang thực thi |
| `up_for_retry` | Attempt lỗi và Airflow đang chờ retry |
| `success` | Task hoàn thành. Kiểm tra thêm dữ liệu nếu cần xác nhận chất lượng |
| `failed` | Hết retry hoặc task gặp lỗi không thể thử lại |
| `upstream_failed` | Dependency trước thất bại nên task không được chạy theo quy tắc mặc định |
| `skipped` | Task được bỏ qua, ví dụ nhánh không được chọn |
| `deferred` | Task nhường slot và chờ triggerer, nếu hệ thống có hỗ trợ |

**Thử lỗi có thể nhìn thấy.** Trong lab, thêm `raise ValueError("Lỗi thử nghiệm")` ở đầu `inspect_file`, đợi parser đọc lại và trigger lần mới. Theo dõi attempt đầu, `up_for_retry`, rồi `failed`. `report` có thể hiện `upstream_failed`. Xóa dòng lỗi, đợi parser, rồi clear task lỗi và task downstream tương ứng trong Grid. Giữ nguyên run để quan sát lịch sử attempt.

## 3. Dependency và điều kiện chạy

`a >> b` mô tả thứ tự. `b(a())` trong TaskFlow mô tả cả dependency và truyền đầu ra. Với mặc định `all_success`, một task chỉ chạy khi các upstream bắt buộc thành công. Khi phân nhánh, task hội tụ có thể dùng `none_failed_min_one_success` nếu yêu cầu ít nhất một nhánh thành công. Dùng `all_done` cho việc cần chạy sau khi upstream kết thúc, ví dụ thu dọn tài nguyên có kiểm tra tồn tại. Nếu cleanup là task lá duy nhất và chạy thành công, trạng thái DAG Run có thể xanh dù một task ở giữa đã lỗi. Thiết kế trạng thái cuối phản ánh công việc nghiệp vụ.

Chọn cơ chế phù hợp với công việc:

- **TaskFlow `@task`** cho logic Python và giá trị nhỏ dùng như biến đầu vào ở task sau.
- **Operator** cho hành động có sẵn, ví dụ `BashOperator` gọi dbt ở bài 12.
- **Hook** cho việc mở kết nối tới dịch vụ và dùng lại giữa các task. Module dùng các SDK Python trực tiếp để dễ lần theo logic.
- **Sensor** chờ điều kiện như file đến hoặc bảng sẵn sàng, có timeout và nhịp kiểm tra. Chế độ `reschedule` hoặc deferrable giảm thời gian giữ slot so với chờ trong process.
- **`@task.branch`** chọn task ID hoặc nhóm nhánh để chạy. **Dynamic Task Mapping** tạo nhiều task instance lúc chạy từ danh sách tham số, ví dụ một task cho mỗi object của cùng batch. Backfill vẫn hữu ích khi mỗi tháng cần lịch sử DAG Run riêng.

## 4. Chọn nơi lưu cấu hình và dữ liệu

| Thứ cần truyền | Nơi lưu |
| --- | --- |
| Giá trị do người chạy chọn, ví dụ taxi và tháng | Params có schema |
| Giá trị của lần chạy như khoảng thời gian và run ID | Context hoặc Jinja template khi field hỗ trợ templating |
| Tên file, URI và số dòng | XCom nhỏ, gắn với lần chạy |
| CSV, Parquet, kết quả hàng triệu dòng | File trên volume hoặc object storage, truyền URI giữa task |
| Endpoint/secret dùng lại | Airflow Connections, secrets backend, hoặc biến môi trường của lab |
| Cấu hình dùng chung cần cập nhật | Airflow Variables hoặc cấu hình môi trường, đọc ở runtime |

Dùng `return` để chuyển dữ liệu JSON nhỏ qua XCom. Worker khác máy chỉ truy cập được một đường dẫn nếu cả hai cùng mount filesystem hoặc sử dụng object storage. Bài 06 dùng volume cho file và XCom cho đường dẫn. Bài 11 dùng object key nên task Snowflake có thể tự tải lại file.

## 5. Lịch, giới hạn tài nguyên và retry

- `schedule=None` dùng cho run thủ công/API. Cron/timetable xác định các mốc và data interval. `catchup` ảnh hưởng việc scheduler tạo lịch sử. Backfill tạo run cho khoảng quá khứ do bạn chỉ định.
- `retries=2` là tối đa ba attempt tính cả lần đầu. Retry hữu ích khi nguồn mạng chập chờn. Cấu hình sai có thể lặp lại nguyên lỗi. `execution_timeout` giới hạn từng lần thực thi.
- `max_active_runs` giới hạn số run cùng một DAG. `max_active_tasks` giới hạn task đang chạy trên các run của DAG. Pool có thể giới hạn cả nhiều DAG truy cập chung một DB. Global `parallelism` giới hạn lượng task chạy trên mỗi scheduler. Số slot thực tế còn phụ thuộc môi trường executor và tài nguyên.
- **Idempotency của task nạp** là trách nhiệm của logic ghi dữ liệu. Dùng khóa ổn định và ranh giới transaction, rồi kiểm tra SQL sau một lần chạy lặp lại. Bài 07 cho ví dụ có thể đo được.
- Trong Grid, dùng **Clear** để chạy lại task instance khi input vẫn phù hợp. Trigger run mới khi cần bộ Params khác. Dùng backfill khi cần interval lịch sử chưa có. Nếu outputs đã bị dọn, clear từ task tạo output.

**Bài tự làm:** Dùng lab để thêm task ghi log độc lập chạy sau `choose_file`; dùng Graph giải thích hai task nào có thể được scheduler chạy song song. Viết ra expected state nếu một nhánh bị lỗi. Sửa lệnh test và kích hoạt UI cho hai tháng khác nhau để so XCom và run ID. Kết thúc bằng bài 08 để kiểm tra cách Airflow chọn tháng theo lịch.

[TaskFlow](https://airflow.apache.org/docs/apache-airflow/2.10.3/tutorial/taskflow.html) · [Tasks và trạng thái](https://airflow.apache.org/docs/apache-airflow/2.10.3/core-concepts/tasks.html) · [Pools](https://airflow.apache.org/docs/apache-airflow/2.10.3/administration-and-deployment/pools.html) · [DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.3/authoring-and-scheduling/dag-run.html)
