---
video_url: https://www.youtube.com/watch?v=QEcps_iskgg
video_duration_seconds: 952
prev_url: 09-docker-compose.md
next_url: 11-cleanup.md
---
# 10 · Ôn SQL với dữ liệu taxi

Đầu tiên kiểm tra số dòng, giá trị thiếu và khoảng thời gian. Nếu hai trường có giá trị `NULL`, toán tử `=` không dùng để tìm giá trị thiếu; dùng `IS NULL`.

~~~sql
SELECT COUNT(*) AS so_chuyen,
       COUNT("PULocationID") AS co_diem_don,
       MIN(tpep_pickup_datetime) AS tu_luc,
       MAX(tpep_pickup_datetime) AS den_luc
FROM yellow_taxi_data;

SELECT "PULocationID" AS diem_don,
       COUNT(*) AS so_chuyen,
       ROUND(SUM(total_amount)::numeric, 2) AS tong_tien
FROM yellow_taxi_data
WHERE tpep_pickup_datetime >= TIMESTAMP '2021-01-01'
  AND tpep_pickup_datetime < TIMESTAMP '2021-02-01'
GROUP BY "PULocationID"
ORDER BY so_chuyen DESC
LIMIT 10;
~~~

`WHERE` lọc từng dòng trước khi nhóm, còn `HAVING` lọc theo tổng hợp của nhóm. `LEFT JOIN` hữu ích khi cần giữ chuyến thiếu thông tin bảng tra cứu; nếu bảng tra cứu có nhiều dòng trùng khóa thì phép nối có thể nhân số chuyến.

**Bài tập**

Thêm điều kiện chỉ giữ các điểm có ít nhất 100 chuyến rồi so tổng theo điểm đón với tổng toàn bảng.

[Tiếp theo: Dọn tài nguyên lab](11-cleanup.md)
