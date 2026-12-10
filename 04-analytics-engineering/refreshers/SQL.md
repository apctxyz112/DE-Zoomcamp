# Ôn SQL phục vụ mô hình dbt

`WHERE` lọc hàng trước khi tổng hợp. `GROUP BY` đặt grain của kết quả. `HAVING` lọc kết quả tổng hợp. Hàm cửa sổ tính toán trên nhóm nhưng vẫn giữ từng dòng.

~~~sql
SELECT service_type, revenue_month,
       SUM(total_monthly_trips) AS so_chuyen
FROM NYC_TAXI_DB.REPORTING.FCT_MONTHLY_ZONE_REVENUE
GROUP BY service_type, revenue_month
HAVING SUM(total_monthly_trips) > 0
ORDER BY revenue_month, service_type;
~~~

Khi nối, kiểm tra khóa ở mỗi phía trước khi tính tổng. Nếu bảng lookup có nhiều bản ghi cho một ID, hệ quả là các dòng fact có thể bị nhân. Nếu cần giữ một bản ghi theo thứ tự, dùng `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` và xác định điều kiện sắp xếp rõ ràng.

**Bài tập:** Tách một chỉ số từ báo cáo Power BI, viết câu SQL đối chứng, rồi giải thích vì sao hai phép tính có thể lệch nếu bộ lọc thời gian khác nhau.

[Quay lại Module 4](../README.md)
