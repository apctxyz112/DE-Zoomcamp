---
prev_url: 01-what-is-workflow-orchestration.md
next_url: 03-installing-airflow.md
---
# Bài 02 · Apache Airflow chạy pipeline như thế nào?

Airflow là công cụ điều phối các công việc theo lịch và theo quan hệ phụ thuộc. Bạn viết logic nghiệp vụ bằng Python hoặc SQL. Airflow quyết định lúc nào từng bước được chạy, giữ lịch sử các lần chạy và cung cấp log để bạn tìm nguyên nhân khi lỗi. Airflow trong bài học chạy phiên bản **2.10.3** với Python 3.11.

## Từ file Python đến một lần chạy

```mermaid
flowchart TD
    F["File DAG trong dags/"] --> P["Tiến trình parse DAG"]
    P --> M[("Metadata PostgreSQL")]
    W["Webserver và giao diện"] <--> M
    S["Scheduler và LocalExecutor"] <--> M
    S --> T["Tiến trình task"]
    T --> D[("API, file, DB hoặc kho dữ liệu")]
```

1. Bạn lưu file vào `dags/`. Tiến trình parse do scheduler quản lý trong stack này đọc file và tạo định nghĩa DAG. Lỗi cú pháp, import hay code chạy ở cấp module có thể làm bước này thất bại.
2. Scheduler tìm DAG đến hạn, tạo một **DAG Run**, xác định task nào đã đủ dependency và giao cho executor. Nếu bạn bấm Trigger trong UI, webserver ghi yêu cầu chạy vào metadata DB.
3. **LocalExecutor** chạy task trong các tiến trình ở môi trường scheduler. Khi một task gọi GitHub hoặc PostgreSQL, network và file mà task nhìn thấy thuộc container đó.
4. Metadata DB lưu lịch, trạng thái, XCom mặc định và các đối tượng cấu hình Airflow. **PostgreSQL Taxi** lưu dữ liệu nghiệp vụ. Hai DB này là hai service độc lập.
5. UI truy vấn metadata để hiển thị Grid, Graph và trạng thái. Volume log dùng chung giúp webserver đọc log task.

| Tôi nhìn thấy gì? | Tầng nên kiểm tra đầu tiên |
| --- | --- |
| UI mở nhưng thiếu DAG | Parser, mount `dags/`, import Python |
| Có DAG nhưng task queued lâu | Scheduler, executor, pool, giới hạn song song |
| Task đỏ sau khi chạy | Log của đúng task instance, cấu hình và hệ thống đích |
| Task xanh nhưng báo cáo sai | SQL kiểm tra nghiệp vụ, record count, khóa và nguồn |
| Lịch và lịch sử biến mất sau khi đổi project Compose | Metadata DB và tên volume của project |

## Airflow phù hợp với bài toán nào?

Pipeline dữ liệu theo lô thường có thời điểm đến hạn, nhiều bước phụ thuộc nhau và cần chạy bù. Ví dụ mỗi tháng lấy file giao dịch, nạp kho, chạy model SQL rồi kiểm tra chất lượng. Công việc xử lý theo từng sự kiện với độ trễ rất thấp thường do hệ thống streaming đảm nhiệm. Airflow có thể điều phối phần quản trị và các job batch xung quanh hệ thống đó.

**Executor và worker.** LocalExecutor tiết kiệm việc vận hành cho lab. Với triển khai phân tán, CeleryExecutor gửi task tới worker và dùng broker, còn KubernetesExecutor chạy task theo pod. Sensor dạng deferrable có thể chờ nhờ triggerer nếu deployment bật thành phần này. [Bài 17](17-deploy-to-the-cloud.md) giải thích khi nào các lựa chọn đó cần thiết.

**Tự kiểm tra:** Nếu scheduler dừng nhưng webserver và DB còn chạy, bạn có thể xem lịch sử từ UI. Các task mới sẽ thiếu tiến trình lập lịch để được đưa đến executor. Nếu cả hai PostgreSQL cùng chạy, hãy chỉ ra DB nào dùng cho log trạng thái và DB nào trả lời câu hỏi “tháng 01 có bao nhiêu chuyến?”.

[Kiến trúc Airflow 2.10.3](https://airflow.apache.org/docs/apache-airflow/2.10.3/core-concepts/overview.html) · [TaskFlow API](https://airflow.apache.org/docs/apache-airflow/2.10.3/tutorial/taskflow.html)

<!-- nav:start -->
[← Điều phối quy trình dữ liệu là gì?](01-what-is-workflow-orchestration.md) · [Cài Airflow bằng Docker Compose →](03-installing-airflow.md)
<!-- nav:end -->
