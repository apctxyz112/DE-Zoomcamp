# Tự học Module 04 · Mô hình dữ liệu, dbt và Power BI

Bài này nhận hai bảng RAW của Module 2 và dựng báo cáo Taxi theo tháng, khu vực đón và loại dịch vụ. Trước khi mở Power BI, chứng minh số liệu bằng SQL. Grain, phép nối và điều kiện lọc là ba nơi thường gây sai số.

## 1. Hiểu grain trước khi đặt tên bảng

**Grain** trả lời một dòng đại diện cho gì. Khoá dùng để kiểm tra grain phải chứa đúng các trường cần phân biệt hai dòng.

| Tầng | Grain và nhiệm vụ | Tệp ví dụ |
| --- | --- | --- |
| RAW | Dòng nguồn của từng file, giữ quy ước cột ban đầu | Bảng Green và Yellow của Snowflake |
| Staging | Dòng nguồn đã chuẩn hoá, cột chung giữa hai loại taxi | `stg_green_tripdata.sql`, `stg_yellow_tripdata.sql` |
| Intermediate | Chuyến đi đã hợp nhất và làm giàu | `int_trips.sql` |
| Fact | Dòng phục vụ phân tích ở cấp chuyến | `fct_trips.sql` |
| Dimension | Một khu vực hoặc một mã nhà cung cấp | `dim_zones.sql`, `dim_vendors.sql` |
| Mart tháng | Một tháng, một khu vực đón, một loại dịch vụ | `fct_monthly_zone_revenue.sql` |

Fact chứa giá trị đo và khoá liên kết. Dimension cung cấp ngữ cảnh như tên khu vực. Ví dụ có hai chuyến ở khu A với tiền 10 và 20. Nếu dimension có hai dòng cùng mã A thì `JOIN` tạo bốn dòng, tổng thành 60. Thêm `DISTINCT` ở cuối có thể che vấn đề và loại nhầm hai chuyến thật. Kiểm tra grain và sửa bảng lookup trước khi nối.

Chọn `LEFT JOIN` nếu muốn giữ những chuyến chưa ánh xạ được khu vực để theo dõi chất lượng. Mart hiện gán tên `Unknown Zone` cho khu vực thiếu. Nhóm này nên xuất hiện trong kiểm tra dữ liệu trước khi quyết định lọc trên dashboard.

## 2. Đọc một model từ nguồn đến đích

dbt dùng SQL và Jinja để tạo câu lệnh, Snowflake thực hiện câu lệnh đó. `source('raw', 'yellow_tripdata')` tham chiếu bảng nạp bởi quy trình bên ngoài dbt. `ref('int_trips')` tạo tham chiếu tới model khác và thông báo quan hệ phụ thuộc. Đọc hai loại tham chiếu để biết phải truy ngược lỗi về đâu.

~~~mermaid
flowchart TD
    R["RAW Green và Yellow"]
    S["Chuẩn hoá cột và kiểu"]
    I["Hợp nhất và loại trùng"]
    F["Fact chuyến và dimension"]
    M["Mart theo tháng, khu vực, loại xe"]
    R --> S --> I --> F --> M
~~~

[Staging](taxi_rides_ny/models/staging/) đổi tên thời gian đón của Green và Yellow về cùng `pickup_datetime`. [Intermediate](taxi_rides_ny/models/intermediate/) hợp nhất nguồn, tạo khoá và giữ một dòng theo quy tắc đã định. Đọc kỹ điều kiện loại trùng trong `int_trips.sql`: định danh được suy từ tổ hợp thuộc tính, nên khi học hãy ghi rõ quy tắc và tác động đến số dòng. [Reporting mart](taxi_rides_ny/models/marts/reporting/fct_monthly_zone_revenue.sql) nhóm theo tháng, khu vực và loại xe.

- **View** lưu SQL, kết quả thường được tính khi truy vấn.
- **Table** lưu kết quả của lần build, vì vậy thay dữ liệu nguồn xong cần chạy build lại theo quy trình.
- **Incremental** có thể giảm phần cần tính lại, nhưng phải hiểu khoá cập nhật và cách xử lý bản ghi đến muộn. Dự án có model fact dùng incremental; khi sửa logic lịch sử, xem model SQL và giới hạn kỳ cần chạy trước khi chọn full refresh trên môi trường học.
- **Seed** hợp với dữ liệu tra cứu nhỏ có kiểm soát phiên bản. **Macro** giúp tái sử dụng logic SQL. Gói dbt có thể cung cấp macro, seed/schema và test. Chạy `dbt deps` trước khi build.

## 3. Chạy lab từ nhỏ đến lớn

1. Làm [bài thiết lập dbt Snowflake](snowflake-power-bi.md), dùng profile mẫu trong dự án `taxi_rides_ny`. Kiểm tra hai bảng RAW thực sự có dữ liệu. Role chạy dbt phải đọc được RAW và ghi được schema REPORTING.
2. Mở terminal ở thư mục dự án dbt, trong môi trường đã cài dbt và adapter Snowflake. Xem danh sách model trước khi chạy:

   ~~~bash
   dbt debug --profiles-dir .
   dbt deps --profiles-dir .
   dbt ls --select +fct_monthly_zone_revenue --profiles-dir .
   dbt build --select +fct_monthly_zone_revenue --profiles-dir .
   ~~~

3. Dấu `+` bên trái chọn cả upstream. Truy vấn mart sau khi build. Xem log test và tìm artifact trong `target/` khi cần truy ngược SQL đã biên dịch.
4. Mở Power BI Desktop trên Windows sau khi bảng mart đọc được. Quy định cùng role, warehouse và schema. Trong bài Import, dữ liệu của report cập nhật sau refresh.

`dbt debug` qua xác nhận kết nối và cấu hình, còn `dbt parse` dựng ra thông tin dự án. Hai thao tác này không chạy model. `dbt run` tạo model; `dbt test` kiểm tra theo test đã định nghĩa. `dbt build` giúp chạy model, seed và test theo đồ thị. Nếu build thất bại, đọc test cụ thể thay vì chỉ nhìn trạng thái cuối.

## 4. Kiểm thử chất lượng theo grain

| Loại kiểm tra | Áp dụng vào đâu? | Phát hiện được gì? |
| --- | --- | --- |
| `not_null` | Khoá chuyến hoặc trường bắt buộc | Thiếu giá trị |
| `unique` | Khoá đơn của bảng ở grain một chuyến | Lặp khoá |
| `relationships` | Mã khu vực trên fact đối chiếu dimension | Mã tham chiếu không tồn tại |
| `accepted_values` | Loại taxi | Giá trị ngoài tập kỳ vọng |
| Unique theo nhiều cột | Mart theo tháng, khu vực và loại xe | Nhóm mart trùng |
| Đối chứng số liệu | Tổng số chuyến từ fact và mart theo cùng kỳ | Lệch do bộ lọc hoặc phép nối |

Ví dụ kiểm tra grain mart ở Snowflake:

~~~sql
SELECT revenue_month, pickup_zone, service_type, COUNT(*) AS copies
FROM NYC_TAXI_DB.REPORTING.FCT_MONTHLY_ZONE_REVENUE
GROUP BY revenue_month, pickup_zone, service_type
HAVING COUNT(*) > 1;
~~~

Kết quả kỳ vọng là 0 dòng. Một bảng có thể qua toàn bộ test kỹ thuật mà chỉ số vẫn sai cách hiểu. Chẳng hạn `SUM(total_amount)` có thể gồm những phí đã có trong cột tổng, nên cộng thêm `tip_amount` có nguy cơ đếm hai lần. Đọc định nghĩa cột gốc và chọn quy tắc nghiệp vụ trước khi làm measure.

Với dữ liệu lịch sử, dùng thời gian nạp hoặc metadata phù hợp để kiểm tra độ mới. Nếu lấy giờ chuyến để so với hôm nay thì một lần backfill thành công vẫn có thể nhìn như dữ liệu cũ.

## 5. Đối chứng số liệu trong Power BI

Trong Power BI Desktop, lấy bảng `REPORTING.FCT_MONTHLY_ZONE_REVENUE`, chọn Import cho lab và tạo hai measure từ [bài kết nối](snowflake-power-bi.md). Giá trị hiển thị cần được đối chứng theo **cùng bộ lọc** trong máy chủ SQL.

~~~sql
SELECT service_type,
       SUM(total_monthly_trips) AS total_trips,
       SUM(revenue_monthly_total_amount) AS total_amount
FROM NYC_TAXI_DB.REPORTING.FCT_MONTHLY_ZONE_REVENUE
WHERE revenue_month = '2020-01-01'::DATE
GROUP BY service_type
ORDER BY service_type;
~~~

Nếu dùng biểu đồ slicer theo khu vực, thêm cùng điều kiện `pickup_zone` vào SQL. Measure tính theo filter context. Với số trung bình, không lấy trung bình đơn giản của các trung bình theo khu vực nếu các khu vực có số chuyến khác nhau. Cần dùng tử số/mẫu số tương ứng với định nghĩa chỉ số hoặc tính lại trên dữ liệu gốc.

### Bài nghiệm thu có đáp án

- Một khu vực có doanh thu tăng gấp đôi sau khi nối dimension. Kiểm tra các mã trùng ở dimension và số dòng trước/sau JOIN.
- Snowflake đã cập nhật mart nhưng Power BI Import vẫn thấy số cũ. Kiểm tra thời điểm refresh và schema kết nối.
- Test `unique` trên riêng tháng thất bại vì nhiều khu vực trong cùng tháng. Kiểm tra tính duy nhất trên tổ hợp tháng, khu vực, loại xe.

**Hoàn thành khi:** Có kết quả dbt build, câu SQL kiểm tra grain và ảnh báo cáo có một điểm số khớp với SQL. Ghi rõ ý nghĩa và đơn vị của mỗi measure.

[Kiểm thử dữ liệu trong dbt](https://docs.getdbt.com/docs/build/data-tests) · [Quay lại mục lục](README.md) · [Sang vận hành pipeline báo cáo](../05-data-platforms/tu-hoc.md)
