# Data Engineering Zoomcamp · Lộ trình thực hành bằng tiếng Việt

Từ một tệp dữ liệu taxi, bạn sẽ xây dựng pipeline có thể nạp dữ liệu, chạy lại khi lỗi, xử lý lịch sử và đưa số liệu đã kiểm tra lên Power BI. Mỗi module có bài đọc, thao tác thực hành và dấu hiệu để tự kiểm chứng kết quả.

**Nếu mới bắt đầu, hãy làm [Module 1](01-docker-terraform/README.md) trước.** Bạn chỉ cần kiến thức Python và SQL cơ bản. Những bài đầu chạy bằng Docker và PostgreSQL. Tài khoản Snowflake chỉ cần khi đến phần kho dữ liệu, còn Power BI Desktop dùng ở phần báo cáo.

## Lộ trình học theo thứ tự

| Module | Bạn sẽ làm gì? | Kết quả cần kiểm tra |
| --- | --- | --- |
| [01 · Docker, PostgreSQL và Terraform](01-docker-terraform/README.md) | Đóng gói script Python, chạy PostgreSQL và pgAdmin, tạo một kho RustFS bằng Terraform | Truy vấn được bảng taxi và giải thích đường đi từ container đến cơ sở dữ liệu |
| [02 · Điều phối với Airflow](02-workflow-orchestration-airflow/README.md) | Viết DAG, đọc log, cấu hình retry và nạp bù một tháng dữ liệu | Chạy xanh trong Airflow và SQL xác nhận lần nạp lại không tăng số dòng |
| [03 · Kho dữ liệu với Snowflake](03-data-warehouse-snowflake/README.md) | Giữ Parquet trong RustFS, dùng Internal Stage để nạp vào Snowflake và so sánh chi phí quét | Kiểm tra được tệp trên kho, số dòng trong bảng và thông tin trong Query Profile |
| [04 · Biến đổi và kiểm thử dữ liệu với dbt](04-analytics-engineering/README.md) | Dựng staging, intermediate, marts rồi kết nối Power BI | dbt báo kết quả kiểm thử và số liệu dashboard khớp với SQL |
| [05 · Vận hành pipeline báo cáo](05-data-platforms/README.md) | Điều phối hai nguồn taxi và chờ dbt chạy xong trước khi công bố mart | Theo dõi được run chính, run con và lỗi ở từng bước |
| [06 · Xử lý theo lô với Spark](06-batch/README.md) | Đọc dữ liệu từ RustFS, nhóm theo ngày/điểm đón, ghi Parquet và nạp kết quả vào Snowflake | Đối chiếu số lượt chuyến và tổng tiền theo ngày |
| [07 · Xử lý luồng với Kafka và Flink](07-streaming/README.md) | Gửi sự kiện, đọc Kafka, xử lý theo cửa sổ thời gian và lưu raw vào RustFS | Quan sát offset, checkpoint và tệp dữ liệu sau khi ghi |
| [Dự án cuối khóa](projects/huong-dan-du-an.md) | Tự chọn bài toán theo lô hoặc theo luồng rồi xây dashboard | Có mã chạy lại được, truy vấn đối chứng và một tình huống phục hồi lỗi |

## Dữ liệu đi qua hệ thống thế nào?

~~~mermaid
flowchart TD
    S["Nguồn dữ liệu"]
    B["Theo lô · Python, dlt, Airflow, Spark"]
    F["Theo luồng · Kafka, Flink"]
    R["RustFS · kho tệp dữ liệu"]
    W["Snowflake · kho dữ liệu phân tích"]
    D["dbt · mô hình và kiểm thử"]
    P["Power BI · báo cáo"]
    S --> B --> R
    S --> F --> R
    R --> W --> D --> P
~~~

RustFS lưu tệp qua giao thức S3. Snowflake lưu các bảng phục vụ truy vấn. Airflow quản lý lịch và trạng thái công việc. Spark và Flink thực thi xử lý dữ liệu. Đường dẫn tệp, tên bảng và mã lần chạy là ba thông tin bạn có thể dùng để lần theo một bộ dữ liệu.

## Bắt đầu trên Windows hoặc Codespaces

1. Mở repository bằng VS Code. Nếu đang kết nối GitHub Codespaces, dùng terminal của **Codespace** để chạy Docker. Nếu học trên máy local, mở Docker Desktop trước.
2. Chạy `docker version` và `docker compose version`. Kiểm tra có thông tin **Server** của Docker rồi mở [bài Docker đầu tiên](01-docker-terraform/01-introduction.md).
3. Nạp một tháng dữ liệu và kiểm tra bằng SQL ở Module 1 trước khi mở Airflow. Khi sang Module 2, làm theo [hướng dẫn cài Airflow](02-workflow-orchestration-airflow/03-installing-airflow.md).
4. Mở giao diện qua tab **Ports** nếu dùng Codespaces. Khi VS Code trên Windows hiện dự án cũ ở 8080, dùng URL forwarded của đúng Codespace. Xem [cách phân biệt cổng máy Windows, cổng Codespace và cổng container](02-workflow-orchestration-airflow/docker-thuc-hanh.md).

| Giao diện | Cổng mặc định trên máy chạy Docker |
| --- | --- |
| pgAdmin của Module 1 và Module 2 | 8085, nên chạy lần lượt hoặc đổi cổng nếu mở cả hai |
| Airflow Module 2 | 8080 |
| Airflow Module 3 | 18080 |
| RustFS Module 3 | 19000 cho S3 API, 19001 cho giao diện quản trị |
| Flink Module 7 | 8081 |

Học xong mỗi bài, lưu lại **lệnh đã chạy**, **dấu hiệu thành công** và **một lỗi bạn đã tự xử lý**. Với Snowflake, bắt đầu bằng một tháng dữ liệu và kiểm tra warehouse trước khi chạy bù hàng loạt.

## Tài liệu tham khảo

- [Khóa học gốc của DataTalksClub](https://github.com/DataTalksClub/data-engineering-zoomcamp)
- [Danh sách video bài giảng](https://www.youtube.com/playlist?list=PL3MmuxUbc_hJed7dXYoJw8DoCuVHhGEQb)
- [Workshop nạp dữ liệu với dlt](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/cohorts/2026/workshops/dlt.md)
