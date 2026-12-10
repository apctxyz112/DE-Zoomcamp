# Chọn nguồn dữ liệu cho dự án

Chọn nguồn có mô tả cột, quyền sử dụng rõ ràng và mẫu đủ nhỏ để kiểm tra trước khi chạy toàn bộ. Ghi lại nơi lấy dữ liệu, thời điểm tải và đơn vị mỗi dòng trong README dự án.

| Nguồn | Phù hợp để luyện |
| --- | --- |
| [NYC Taxi TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) | Nạp Parquet theo tháng, chuẩn hóa Green và Yellow, báo cáo khu vực |
| [Dữ liệu mở AWS](https://registry.opendata.aws/) | Đọc dữ liệu khối lượng lớn từ kho đối tượng |
| [Kaggle](https://www.kaggle.com/datasets) | Tìm CSV nhỏ, luyện kiểm tra dữ liệu thiếu và chất lượng |
| [GH Archive](https://www.gharchive.org/) | Phân tích sự kiện GitHub theo thời gian |
| [Open Food Facts](https://world.openfoodfacts.org/data) | Làm sạch JSON hoặc CSV có nhiều trường không đồng nhất |
| [NOAA](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) | Xử lý dữ liệu thời tiết theo ngày và trạm quan trắc |
| [Eurostat](https://ec.europa.eu/eurostat/data/database) | Đối chiếu kỳ báo cáo, đơn vị và mã địa lý |
| [Danh sách nguồn dữ liệu luồng công khai](https://github.com/ColinEberhardt/awesome-public-streaming-datasets) | Chọn nguồn sự kiện cho Kafka và Flink |

Trước khi chọn, hãy đọc thử một mẫu và tự trả lời: cột nào là khóa, thời gian dùng múi giờ nào, nguồn cập nhật ra sao và lần chạy lại cần giữ hay thay dữ liệu cũ.

[Quay lại dự án cuối khóa](README.md)
