---
prev_url: 01-what-is-workflow-orchestration.md
next_url: 03-installing-airflow.md
---
# Bài 02: Apache Airflow là gì?

**Apache Airflow** là nền tảng điều phối workflow mã nguồn mở, ra đời tại Airbnb năm 2014, gia nhập Apache Incubator năm 2016 và trở thành dự án Apache cấp cao (Top-Level Project) từ năm 2019. Hiện tại dòng ổn định là **Airflow 3.x** (GA từ tháng 4/2025) — bản nâng cấp kiến trúc lớn nhất kể từ khi dự án ra đời.

## Kiến trúc Airflow 3.x

Khác với các công cụ orchestration khai báo (declarative) chạy quanh một engine duy nhất, Airflow tách rời thành nhiều thành phần độc lập, có thể scale riêng lẻ.

**Thành phần bắt buộc:**
- **Scheduler**: "bộ não" của Airflow — đọc DAG đã serialize, quyết định task nào chạy khi nào, và đẩy task cho executor.
- **DAG Processor**: tách riêng khỏi Scheduler kể từ Airflow 3 — chuyên trách parse file DAG (Python) và serialize vào metadata database, giúp Scheduler không bị chậm bởi code DAG lỗi hoặc nặng.
- **API Server**: thay thế cho **Webserver** ở Airflow 2 — vừa cung cấp REST API, vừa phục vụ giao diện Web UI (viết lại hoàn toàn bằng React).
- **Metadata Database** (PostgreSQL/MySQL): lưu trạng thái DAG, Task Instance, Variable, Connection...

**Thành phần tùy chọn:**
- **Worker**: tiến trình thực thi task thật sự khi dùng executor phân tán (CeleryExecutor, KubernetesExecutor...).
- **Triggerer**: xử lý các *deferrable task* (ví dụ Sensor chờ sự kiện) mà không chiếm slot worker.
- **Executor**: không phải một service riêng mà là cấu hình bên trong Scheduler, quy định *cách* và *nơi* task được thực thi.

Thay đổi quan trọng nhất ở Airflow 3 là **Task Execution Interface / Task SDK (AIP-72)**: worker không còn truy cập trực tiếp metadata database mà giao tiếp qua một Execution API riêng. Nhờ vậy Airflow có thể chạy task ở môi trường tách biệt (kể cả edge, đa ngôn ngữ) với mô hình bảo mật chặt hơn.

## Các khái niệm cốt lõi

- **DAG** (Directed Acyclic Graph): định nghĩa bằng Python, mô tả tập hợp Task và quan hệ phụ thuộc giữa chúng.
- **Task**: đơn vị công việc nhỏ nhất trong một DAG.
- **Operator / TaskFlow API**: cách viết logic cho Task — Operator truyền thống (`BashOperator`, `PythonOperator`...) hoặc TaskFlow hiện đại hơn với decorator `@task`.
- **`logical_date`** (trước đây gọi là `execution_date`): mốc thời gian *logic* mà DAG run đó đại diện cho, không phải thời điểm DAG thực sự chạy.
- **Backfill**: chạy bù hàng loạt DAG cho các `logical_date` trong quá khứ.

## Vì sao chọn Apache Airflow?

- **Workflows as Code (Python)**: pipeline là code Python thuần — version control bằng Git, viết unit test, tái sử dụng hàm, kiểm tra kiểu dữ liệu.
- **Hệ sinh thái Provider phong phú**: hàng trăm package kết nối (PostgreSQL, MinIO/S3, Snowflake, dbt, DuckDB, HTTP, Docker...).
- **Lập lịch và Backfill mạnh mẽ**: quản lý `logical_date`, hỗ trợ chạy bù theo khoảng ngày.
- **Giao diện Web trực quan**: theo dõi DAG theo dạng Graph, Grid, Gantt, xem log chi tiết từng Task.

## So sánh nhanh với Kestra

| | Kestra | Apache Airflow |
|---|---|---|
| Định nghĩa workflow | YAML (declarative) | Python DAG (code-first) |
| Cấu hình | UI/API, KV Store nội bộ | Code + Variables/Connections trong metadata DB |
| Phù hợp với | Team muốn cấu hình nhanh, ít code | Team kỹ sư dữ liệu muốn tùy biến logic sâu, tích hợp CI/CD |

## Lưu ý khi tra cứu tài liệu: Airflow 2.x và 3.x

Rất nhiều tài liệu/tutorial trên mạng vẫn viết cho Airflow 2.x, trong khi Airflow 3 có một số thay đổi phá vỡ tương thích (breaking changes) cần chú ý:
- Import thay đổi: `airflow.decorators.dag/task` → `airflow.sdk.dag/task`, tương tự với `BaseOperator`, `Param`...
- Các Operator/Sensor phổ biến (`BashOperator`, `PythonOperator`, `FileSensor`...) được tách khỏi `airflow-core` sang package riêng `apache-airflow-providers-standard`.
- `SequentialExecutor` đã bị loại bỏ.
- `Webserver` được đổi tên/thay thế bằng `API Server`.

## Tài nguyên tham khảo
- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [Architecture Overview](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/overview.html)
- [TaskFlow API Tutorial](https://airflow.apache.org/docs/apache-airflow/stable/tutorial/taskflow.html)
- [Upgrading to Airflow 3](https://airflow.apache.org/docs/apache-airflow/stable/installation/upgrading_to_airflow3.html)

<!-- nav:start -->
[← Trước: What is Workflow Orchestration?](01-what-is-workflow-orchestration.md) · [Tiếp theo: Installing Airflow →](03-installing-airflow.md)
<!-- nav:end -->