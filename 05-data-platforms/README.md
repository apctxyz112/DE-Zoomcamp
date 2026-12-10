# Module 5 · Nền tảng dữ liệu đầu cuối

**[Bắt đầu với tài liệu tự học](tu-hoc.md).** Đọc theo thứ tự, làm bài thực hành và đối chiếu với phần nghiệm thu. Mục lục bên dưới dùng để tra cứu từng bài.

Bạn sẽ trigger một run cho một tháng, nạp hai nguồn Taxi vào Snowflake, đợi dbt build và test thành công, rồi đọc kết quả để phục vụ BI.

| Thành phần | Nhiệm vụ trong pipeline |
| --- | --- |
| Python | Tải hai file nguồn và chuyển dữ liệu giữa các hệ thống |
| Airflow | Quản lý thứ tự nạp Green và Yellow, chờ dbt và ghi lại trạng thái từng run |
| RustFS | Lưu bản CSV để kiểm tra và chạy lại |
| Snowflake | Nhận file qua Internal Stage và cung cấp bảng RAW, staging, marts |
| dbt | Build model SQL và kiểm tra chất lượng |
| Power BI | Kết nối tới marts trong Snowflake để báo cáo |

## 1. Chuẩn bị và chạy

1. Khởi động stack của Module 2. Chạy qua [bài cấu hình RustFS và Snowflake](../02-workflow-orchestration-airflow/10-setup-minio-and-snowflake.md) để tạo bucket và schema.
2. Trong Airflow UI, bật `08_minio_snowflake_taxi`, `12_dbt_snowflake_transform` và `13_platform_reporting`. DAG báo cáo dùng ít nhất hai slot chạy task, vì task chờ cần một slot và DAG con cần slot để thực thi. Stack mặc định có đủ slot.
3. Trigger `13_platform_reporting` với `{"year": "2020", "month": "01"}`. Lần đầu bạn có thể chọn một tháng đã thử từng DAG ở Module 2 để kiểm tra khả năng chạy lặp.
4. Mở Graph để theo dõi `load_green_month → load_yellow_month → publish_reporting_marts`. Từng bước chờ DAG con hoàn thành. Mở log hoặc liên kết task để tìm child run ID. Nếu bước dbt test lỗi, DAG phục vụ báo cáo cũng báo lỗi.

## 2. Xác nhận đầu ra báo cáo

Trong Snowsight, chạy:

```sql
SELECT revenue_month, service_type, total_trips, total_revenue
FROM NYC_TAXI_DB.ANALYTICS.DM_MONTHLY_REVENUE
WHERE revenue_month = '2020-01-01'
ORDER BY service_type;
```

Kỳ vọng có dòng cho mỗi loại taxi đã nạp. Trong Power BI dùng Snowflake connector như [Module 4](../04-analytics-engineering/snowflake-power-bi.md#3-tạo-báo-cáo-trong-power-bi-desktop), chọn mart `ANALYTICS.DM_MONTHLY_REVENUE` của pipeline này. Đặt `TOTAL_TRIPS`, `TOTAL_REVENUE` thành các tổng và dùng tháng, loại taxi để lọc. Module 4 có mart theo khu vực ở `REPORTING` cho bài riêng.

## 3. Luyện gỡ lỗi và vận hành

- Nếu run dừng ở nạp Green, đọc log DAG con tại đúng tháng. Sau khi sửa, tạo một run cha mới với cùng Params để kiểm tra end-to-end. Hai lần thành công tuần tự dùng cùng khóa ghi của Module 2.
- Nếu Raw đã nạp nhưng test lỗi, đọc `dbt_test` và xử lý dữ liệu hoặc model trước khi refresh báo cáo. Power BI Import cập nhật khi bạn refresh.
- Tạo worksheet đối chiếu số dòng theo file và xuất bằng chứng ở ba nơi: object key trong RustFS, số dòng RAW và số liệu mart.

[Mã DAG](../02-workflow-orchestration-airflow/dags/dag_13_platform_reporting.py) · [Vận hành Airflow](../02-workflow-orchestration-airflow/airflow-thuc-hanh.md)

## 4. Kiểm tra một lần chạy lại

Ghi lại năm, tháng, số dòng RAW và tổng doanh thu ở mart. Kích hoạt lại DAG với cùng năm/tháng và một run mới. Đối chiếu số dòng trước/sau và mở lần chạy dbt liên quan để xem test. Nếu dữ liệu thay đổi thật ở nguồn, lưu lại khác biệt thay vì kết luận pipeline sinh trùng.

Thử tình huống lỗi có kiểm soát trên môi trường học: chọn một tham số tháng ngoài phạm vi, xác nhận giao diện từ chối hoặc bước đầu báo lỗi, rồi chạy lại với tham số hợp lệ. Khi một run con đã tạo, hãy xem log của run con trước khi quyết định xóa trạng thái hoặc gửi một run mới.
