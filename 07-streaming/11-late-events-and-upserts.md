---
prev_url: 10-aggregation-with-tumbling-windows.md
next_url: 12-understanding-window-types.md
---
# 11 · Sự kiện đến trễ, watermark và upsert

Sự kiện có thể đến sau các bản ghi mang timestamp lớn hơn. Watermark giúp Flink quyết định cửa sổ đã đủ dữ liệu để phát kết quả. Sự kiện đến sau khi cửa sổ đã đóng có thể bị bỏ qua theo cấu hình. Một khóa upsert ở PostgreSQL chỉ định hàng nào được cập nhật khi sink nhận bản ghi mới cho cùng một nhóm.

Trong `07-streaming/code`, chạy nhiều sự kiện thời gian thực để nhìn thứ tự đến:

~~~bash
uv run python src/producers/producer_realtime.py
~~~

[Producer thời gian thực](code/src/producers/producer_realtime.py) tạo sự kiện có timestamp lệch nhau. Đối chiếu log producer, watermark trong Flink UI và kết quả SQL. Vì job mẫu dùng cửa sổ một giờ, để thử nhanh hãy làm một bản sao cấu hình job trong môi trường học và dùng cửa sổ ngắn hơn. Kiểm tra dữ liệu đầu ra để biết một bản ghi được tính, bị trì hoãn hay bị bỏ qua.

[Tiếp theo: Chọn loại cửa sổ](12-understanding-window-types.md)
