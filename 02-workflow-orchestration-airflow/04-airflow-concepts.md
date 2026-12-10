---
prev_url: 03-installing-airflow.md
next_url: 05-orchestrate-python-code.md
---
# Bài 04 · Các khái niệm cốt lõi của Airflow

Để làm chủ Apache Airflow, bạn cần hiểu rõ 8 khái niệm cốt lõi thông qua ví dụ thực tế trong file [`dags/dag_01_hello_world.py`](dags/dag_01_hello_world.py).

## 1. Giải thích các khái niệm cốt lõi

1. **DAG (Directed Acyclic Graph)**:
   - Là một đồ thị có hướng (các bước nối tiếp nhau) và không có chu trình (Task B không thể quay ngược lại kích hoạt Task A).
   - Trong Airflow 2.x, ta dùng decorator `@dag(...)` trên một hàm Python để định nghĩa DAG.
2. **Task**:
   - Là một bước thực thi độc lập bên trong DAG (ví dụ: tải file, chạy SQL, gọi API).
   - Với **TaskFlow API**, bạn chỉ cần gắn `@task` lên hàm Python. Ngoài ra Airflow còn có các **Operators** dựng sẵn như `BashOperator`, `PythonOperator`, `TriggerDagRunOperator`.
3. **Dependencies (Phụ thuộc giữa các Task)**:
   - Sử dụng toán tử bitshift `>>` hoặc `<<` để quy định thứ tự:
     ```python
     welcome >> output_val >> sleep >> logged >> bye
     ```
   - Hoặc chạy song song nhiều task cùng lúc bằng list:
     ```python
     extract >> [load_to_postgres, upload_to_minio]
     ```
4. **Params (Tham số đầu vào lúc chạy)**:
   - Khai báo bằng `params={"name": Param("Will", type="string")}`.
   - Khi nhấn **Trigger DAG w/ config** trên UI, Airflow tự tạo form nhập liệu cho tham số này. Bên trong task, bạn đọc giá trị qua `context["params"]["name"]`.
5. **XCom (Cross-Communication)**:
   - Cơ chế trao đổi dữ liệu nhỏ giữa các task. Trong TaskFlow API, khi task A `return` một giá trị và bạn truyền kết quả đó làm đối số cho task B (`log_output(output_val)`), Airflow tự động đẩy vào XCom và giải nén cho task B — đồng thời tự động tạo luôn dependency `output_val >> log_output`!
6. **Schedule & `logical_date`**:
   - `schedule="0 10 * * *"` dùng cú pháp cron (chạy lúc 10:00 UTC hàng ngày). Nếu đặt `schedule=None`, DAG chỉ chạy khi kích hoạt thủ công.
   - `start_date`: Mốc thời gian bắt đầu hợp lệ của DAG.
   - `catchup=False`: Không tự động chạy bù toàn bộ quá khứ từ `start_date` đến hiện tại khi vừa bật DAG.
7. **`default_args`**:
   - Từ điển cấu hình áp dụng cho mọi task trong DAG, thường chứa `owner`, `retries` (số lần thử lại khi lỗi), `retry_delay` (thời gian chờ giữa các lần thử lại).
8. **`max_active_runs` (Concurrency)**:
   - Giới hạn tối đa bao nhiêu `DAG Run` được phép chạy đồng thời (ví dụ `max_active_runs=2`).

## 2. Đọc hiểu [`dags/dag_01_hello_world.py`](dags/dag_01_hello_world.py)

Luồng chạy của DAG `01_hello_world`:
```mermaid
flowchart LR
  A["hello_message\n(In lời chào với param name)"] --> B["generate_output\n(Trả về chuỗi qua XCom)"]
  B --> C["sleep_task\n(Tạm dừng 5 giây)"]
  C --> D["log_output\n(Đọc chuỗi từ XCom và in log)"]
  D --> E["goodbye_message\n(In lời tạm biệt)"]
```

## 3. Thực hành trên Airflow UI

1. Mở Airflow UI theo địa chỉ ở [Bài 03](03-installing-airflow.md).
2. Tìm DAG **`01_hello_world`** (mặc định đang ở trạng thái **Paused** vì `AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION='true'`).
3. Gạt công tắc bên trái để **Unpause** DAG.
4. Nhấn biểu tượng **Play (Trigger DAG)** ở góc phải → chọn **Trigger DAG w/ config** → thử đổi `"name": "An"` → nhấn **Trigger**.
5. Click vào tên DAG `01_hello_world` → xem:
   - Tab **Graph**: Trạng thái màu xanh lá (`success`) của từng task.
   - Tab **Grid**: Lịch sử các lần chạy theo cột dọc.
   - Click vào task `log_output` → tab **Logs**: Xác nhận dòng log `"This is an output from XCom: I was generated during this workflow."`.
   - Tab **XCom**: Xem giá trị thực tế được lưu trong Metadata DB.

## Tự viết một DAG rồi gây lỗi có kiểm soát

Mở [Airflow từ DAG đầu tiên đến vận hành](airflow-thuc-hanh.md). Tạo DAG ba task bằng TaskFlow, thử một Param hợp lệ và một Param sai, xem XCom của task đầu. Sau đó làm task giữa fail có chủ đích, quan sát retry, sửa code và clear đúng nhánh. Bạn cần phân biệt được DAG Run, Task Instance và từng attempt trong cùng một run.

Khi đã ôn xong Hello World, có thể pause DAG mẫu để lịch hằng ngày của ví dụ không thêm run trong lúc học bài khác.

<!-- nav:start -->
[← Cài Airflow bằng Docker Compose](03-installing-airflow.md) · [Điều phối mã Python bằng Airflow →](05-orchestrate-python-code.md)
<!-- nav:end -->
