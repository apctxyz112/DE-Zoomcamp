
# Bài 01: What is Workflow Orchestration?

> [!NOTE]
> Bài học này được thiết kế để bạn **tự học hoàn toàn qua tài liệu** mà không cần xem video. Mọi khái niệm nền tảng đều được giải thích chi tiết kèm ví dụ thực tế.

## 1. Workflow Orchestration là gì?

Hãy tưởng tượng một dàn nhạc giao hưởng: có violon, cello, sáo, trống, kèn... Mỗi nhạc cụ chơi một phần khác nhau, nhưng để tạo nên một bản nhạc hoàn chỉnh, tất cả phải vào đúng nhịp và đúng thời điểm dưới sự chỉ huy của **nhạc trưởng (Conductor)**.

Trong Data Engineering, hệ thống dữ liệu của bạn cũng giống như một dàn nhạc:
- **Các "nhạc cụ"**: Python script tải dữ liệu từ API, MinIO lưu trữ file thô, PostgreSQL/Snowflake làm nơi lưu trữ & phân tích, DuckDB truy vấn nhanh, dbt biến đổi dữ liệu.
- **"Nhạc trưởng"**: **Workflow Orchestrator** (trong module này là **Apache Airflow**).

Nếu không có Orchestrator, bạn sẽ phải tự chạy thủ công từng script, hoặc viết hàng loạt `cron job` rời rạc trên server — dẫn đến rất nhiều vấn đề khi hệ thống lớn lên.

## 2. Tại sao không dùng Cron Job đơn thuần?

| Tiêu chí | Cron Job truyền thống | Workflow Orchestrator (Airflow) |
| :--- | :--- | :--- |
| **Quản lý phụ thuộc (Dependencies)** | Rất khó. Phải ước lượng thời gian (ví dụ: job A chạy 9:00, đoán job B chạy 9:15). Nếu job A chậm, job B sẽ chạy trên dữ liệu cũ hoặc lỗi. | Khai báo rõ `task_a >> task_b`. `task_b` chỉ chạy khi `task_a` thành công. |
| **Xử lý lỗi & Thử lại (Retry)** | Tự viết code try/except, khó theo dõi lần nào thất bại. | Tích hợp sẵn `retries`, `retry_delay`, cảnh báo email/Slack khi lỗi. |
| **Chạy bù lịch sử (Backfill)** | Phải tự viết vòng lặp bash/python truyền ngày tháng. | Hỗ trợ sẵn `logical_date` và lệnh `airflow dags backfill` theo khoảng ngày. |
| **Giám sát & Log (Observability)** | Phải SSH vào server đọc file log rời rạc. | Giao diện Web UI tập trung: xem Graph, Grid, Gantt chart và log từng task. |
| **Idempotency (Tính bất biến)** | Dễ gây trùng lặp dữ liệu nếu chạy lại. | Thiết kế pipeline theo ngày logic, dễ dàng kết hợp `MERGE` / `TRUNCATE` để chạy lại an toàn. |

## 3. Các tác vụ cốt lõi của một Workflow Orchestrator

1. **Điều phối theo đồ thị có hướng không chu trình (DAG)**: Đảm bảo dữ liệu đi theo đúng luồng (Extract → Load → Transform → Test) và không bị vòng lặp vô tận.
2. **Lập lịch (Scheduling)**: Tự động chạy theo giờ, ngày, tháng (`cron`) hoặc theo sự kiện dữ liệu mới.
3. **Quản lý tài nguyên & Concurrency**: Giới hạn số lượng pipeline chạy song song để không làm sập database.
4. **Truyền ngữ cảnh (Execution Context)**: Cung cấp mốc thời gian chạy (`logical_date`) để cùng một code có thể xử lý đúng phân vùng dữ liệu của từng ngày/tháng.

## 4. Mục tiêu của Module 2

Trong module này, bạn sẽ từng bước xây dựng từ pipeline đơn giản đến hệ thống ELT hoàn chỉnh:
1. Làm quen với **Apache Airflow**, Docker Compose và các khái niệm DAG, Task, Params, XCom.
2. Xử lý dữ liệu với **Python + DuckDB**.
3. Xây dựng pipeline **ETL cục bộ** nạp dữ liệu NYC Taxi vào **PostgreSQL** kèm cơ chế chống trùng lặp (`MERGE INTO`) và **Backfill**.
4. Chuyển sang kiến trúc **ELT hiện đại**: `NYC Taxi CSV → MinIO (Data Lake) → Snowflake Internal Stage → Snowflake (Data Warehouse) → dbt (Staging & Marts + Data Tests)`.
5. Tìm hiểu **AI & Context Engineering** và tự xây dựng pipeline **RAG cục bộ miễn phí** với **Ollama + DuckDB**.

<!-- nav:start -->
[← Quay lại README](README.md) · [Tiếp theo: What is Apache Airflow? →](02-what-is-airflow.md)
<!-- nav:end -->
