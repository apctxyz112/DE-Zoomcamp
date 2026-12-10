# Tự học Module 05 · Vận hành pipeline báo cáo đầu cuối

Module này kết nối công việc đã làm ở Airflow, kho dữ liệu và dbt. Bạn sẽ điều phối một tháng Taxi hoàn chỉnh, truy vết lỗi theo mã run, kiểm tra dữ liệu trước/sau khi chạy lại và phân biệt hai bảng báo cáo đang có trong repo.

## 1. Xác định giao kèo dữ liệu

Một giao kèo dữ liệu mô tả điều kiện mà đầu ra phải đáp ứng để bước kế tiếp sử dụng được. Trong lab, đơn vị chạy là **một tháng và một loại taxi** ở tầng RAW; run báo cáo chờ cả hai loại xe.

| Ranh giới | Đầu vào | Đầu ra cần kiểm tra |
| --- | --- | --- |
| Nguồn → RustFS | Năm, tháng, loại taxi | Có file nguồn với object key đúng kỳ |
| RustFS → Snowflake | Object key trên kho | Có số dòng RAW, tên file nguồn và khoá chuyến |
| Snowflake → dbt | Bảng RAW của cả hai loại | dbt build và test hoàn tất |
| Mart → Power BI | Bảng tháng phù hợp với báo cáo | Có cùng bộ lọc và số liệu khi đối chiếu |

**Điểm quan trọng.** Nếu run tháng 01 có log đúng nhưng bảng đích chứa tháng 02, hợp đồng đã bị vi phạm. Vì vậy ghi cả phạm vi đầu vào và các dấu hiệu của dữ liệu ở từng ranh giới. Điều này hữu ích hơn việc chỉ lưu ảnh Graph của Airflow.

## 2. Theo dõi ba bước của DAG cha

Trong Module 2, xác minh RustFS và Snowflake qua [bài kết nối](../02-workflow-orchestration-airflow/10-setup-minio-and-snowflake.md). Bật ba DAG cần dùng: `08_minio_snowflake_taxi`, `12_dbt_snowflake_transform` và `13_platform_reporting`. Sau đó trigger DAG `13_platform_reporting` với:

~~~json
{"year":"2020","month":"01"}
~~~

| Task của DAG cha | DAG con được khởi động | Điều kiện đi tiếp |
| --- | --- | --- |
| `load_green_month` | `08_minio_snowflake_taxi` với `taxi=green` | Run con thành công |
| `load_yellow_month` | Cùng DAG nạp, với `taxi=yellow` | Run con thành công |
| `publish_reporting_marts` | `12_dbt_snowflake_transform` | Quy trình dbt hoàn thành theo trạng thái của DAG con |

[Mã DAG cha](../02-workflow-orchestration-airflow/dags/dag_13_platform_reporting.py) dùng `TriggerDagRunOperator` với `wait_for_completion=True`. ID của run con chứa ID của run cha kèm tiền tố Green, Yellow hoặc reporting. Task cha đang chờ có thể chiếm slot vì cấu hình lab `deferrable=False`. Nếu tài nguyên chỉ đủ cho task cha mà không còn slot cho task con, pipeline có thể đứng chờ. Kiểm tra cấu hình executor, concurrency và pool trước khi tăng số run đồng thời.

**Bài tự làm.** Mở Grid của DAG cha, ghi lại mã run, sau đó tìm đúng hai run của DAG nạp và một run của DAG dbt. Ở mỗi run, ghi thông số mà task thật sự dùng. Điều này giúp phân biệt run hiện tại với một run thủ công vừa chạy trước đó.

## 3. Đối chiếu dữ liệu báo cáo

DAG báo cáo dùng dự án dbt bên trong Module 2 và ghi `ANALYTICS.DM_MONTHLY_REVENUE`. Bài dbt nâng cao trong Module 4 dùng một dự án khác và ghi `REPORTING.FCT_MONTHLY_ZONE_REVENUE`. Bảng ANALYTICS có grain theo tháng và loại xe; bảng REPORTING bổ sung khu vực đón. Nếu chỉ cần so số theo loại xe, phải tổng hợp bảng REPORTING về cùng grain, và kiểm tra xem hai dự án có cùng quy tắc làm sạch không.

Trong Snowsight, dùng cấu hình mặc định:

~~~sql
SELECT 'green' AS taxi, COUNT(*) AS raw_rows,
       COUNT(DISTINCT unique_row_id) AS raw_keys
FROM NYC_TAXI_DB.RAW.GREEN_TRIPDATA
WHERE filename = 'green_tripdata_2020-01.csv'
UNION ALL
SELECT 'yellow', COUNT(*), COUNT(DISTINCT unique_row_id)
FROM NYC_TAXI_DB.RAW.YELLOW_TRIPDATA
WHERE filename = 'yellow_tripdata_2020-01.csv';

SELECT revenue_month, service_type, total_trips, total_revenue
FROM NYC_TAXI_DB.ANALYTICS.DM_MONTHLY_REVENUE
WHERE revenue_month = '2020-01-01'::DATE
ORDER BY service_type;
~~~

Câu đầu lọc theo **tên tệp nguồn**. Câu thứ hai lọc theo **tháng tính từ thời điểm chuyến** và có thể áp dụng quy tắc staging. Kỳ vọng báo cáo có dữ liệu cho hai loại đã nạp, nhưng số chuyến mart không đương nhiên bằng số dòng nguồn. Đọc model dbt để giải thích phần lệch thay vì chỉnh dashboard cho khớp số thô.

## 4. Vận hành và phục hồi

| Hiện tượng | Việc kiểm tra trước | Cách tiến tiếp |
| --- | --- | --- |
| Run cha xanh, report Import vẫn cũ | Thời điểm refresh và schema Power BI đang đọc | Refresh đúng bảng ANALYTICS hoặc đổi lại kết nối |
| Green thành công, Yellow lỗi | Run con Yellow, log tải file và kết quả COPY | Sửa nguyên nhân, sau đó chọn run mới với cùng tháng để chạy lại toàn bộ lab |
| Một task trigger báo run con đã tồn tại | ID run con và trạng thái upstream | Kiểm tra run con rồi chọn chiến lược phục hồi; clear riêng task trigger có thể gặp lại ID đã được tạo |
| RAW có đủ hai loại nhưng dbt lỗi | Task `dbt_run` hoặc `dbt_test` trong run con | Sửa model, quyền hoặc dữ liệu trước khi công bố báo cáo |
| Run lâu hơn bình thường | Số file, dung lượng, thời gian kho dữ liệu và slot scheduler | Tách bước chậm bằng timestamp/log rồi xác định nguyên nhân |

**Chạy lại có chủ đích.** Ghi số dòng và khoá trong RAW sau lần đầu. Tạo một run cha mới với cùng tháng. Đối chiếu số đếm và kết quả mart. Khi nguồn và cấu hình không đổi, việc nạp lại không nên sinh thêm khoá. Nếu nguồn thay đổi, ghi file và kỳ đã tác động. Code nạp dùng MERGE để chèn khoá mới; nó không phải cơ chế xoá tự động các hàng đã mất khỏi file nguồn.

### Bài nghiệm thu có đáp án

Một báo cáo lọc tháng 01 có số liệu cũ, nhưng chạy lại DAG cha vẫn xanh. Kiểm tra theo chuỗi: dùng mã run để xác nhận đúng tháng, kiểm tra file và schema RAW, truy vấn mart ở Snowflake, rồi kiểm tra bảng và thời điểm refresh Power BI. Nếu mart đã đổi nhưng Power BI chưa đổi, lỗi ở bước tiêu thụ. Nếu mart chưa đổi do chỉ pod/worker chạy task sai kho, nhìn role, database và schema thật trong log.

**Hoàn thành khi:** Lưu được một nhật ký ngắn gồm mã run cha, ba mã run con, hai tên file, kiểm tra số hàng/khoá và truy vấn báo cáo. Có thể giải thích nên chạy lại phần nào khi một bước lỗi.

[Quay lại mục lục](README.md) · [Sang Spark](../06-batch/tu-hoc.md)
