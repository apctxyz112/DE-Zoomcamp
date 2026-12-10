---
prev_url: 11-late-events-and-upserts.md
next_url: 13-cleanup.md
---
# 12 · Chọn loại cửa sổ cho bài toán

| Cửa sổ | Cách nhóm | Ví dụ |
| --- | --- | --- |
| Tumbling | Độ dài cố định, không chồng lấn | Tổng chuyến từng giờ |
| Sliding | Độ dài và bước nhảy độc lập, có thể chồng lấn | Tổng 15 phút gần nhất, cập nhật mỗi phút |
| Session | Các sự kiện gần nhau, ngắt khi quá khoảng im lặng | Gom lượt hoạt động của mỗi tài xế |

Một bản ghi có thể thuộc nhiều cửa sổ sliding. Nếu cộng tất cả cửa sổ để tính tổng ngày, bạn có thể đếm trùng. Với session, xác định khóa nhóm và ngưỡng im lặng trước khi tính chỉ số. Với cả ba loại, chọn event time và quy tắc xử lý dữ liệu đến muộn.

**Bài tập**

Vẽ các mốc 10:00, 10:03, 10:12. Thử nhóm bằng cửa sổ 10 phút không chồng lấn rồi bằng session với khoảng im lặng 5 phút. Giải thích sự khác biệt.

[Tiếp theo: Dừng job và dọn tài nguyên](13-cleanup.md)
