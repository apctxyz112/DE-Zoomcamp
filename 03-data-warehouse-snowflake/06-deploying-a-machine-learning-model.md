---
video_url: https://www.youtube.com/watch?v=BjARzEWaznU
video_duration_seconds: 266
prev_url: 05-machine-learning-with-snowflake.md
next_url: ../04-analytics-engineering/01-analytics-engineering-basics.md
---
# Bài 06: Triển khai mô hình Machine Learning (FastAPI + Docker)

Ở [Bài 05](05-machine-learning-with-snowflake.md), chúng ta đã huấn luyện và lưu lại mô hình dự đoán tiền tip tại `models/tip_model.joblib`. Trong bài cuối của Module 3 này, chúng ta đưa mô hình đó ra khỏi môi trường huấn luyện để phục vụ dự đoán thời gian thực qua **REST API (HTTP)** chạy trong Docker container.

---

## 1. So sánh kiến trúc triển khai: Bản gốc vs Bản mới

| Bước | Bản gốc (BigQuery ML + TF Serving) | Bản mới (Snowflake/Python + FastAPI) |
|---|---|---|
| **Xuất mô hình** | Dùng `bq extract -m` xuất TensorFlow SavedModel ra GCS (`gs://taxi_ml_model/tip_model`), rồi `gsutil cp` về máy | `ml/train_tip_model.py` lưu trực tiếp Pipeline (`ColumnTransformer` + `Ridge`) ra `models/tip_model.joblib` |
| **Cấu trúc thư mục phục vụ** | Phải tạo `serving_dir/tip_model/1/` theo chuẩn version của TensorFlow Serving | Thư mục `models/` được mount thẳng vào `/opt/airflow/models` trong container |
| **Runtime Server** | Docker image `tensorflow/serving` lắng nghe port `8501` | Docker service `ml-api` chạy **FastAPI + Uvicorn** ([ml/serve_model.py](ml/serve_model.py)) lắng nghe port `8501` |
| **Endpoint dự đoán** | `POST /v1/models/tip_model:predict` | `POST /predict` (và `GET /health` để kiểm tra trạng thái model) |

---

## 2. Khởi động dịch vụ ML Serving trong Docker Compose

Đảm bảo bạn đã chạy [Bài 05](05-machine-learning-with-snowflake.md) để có file `models/tip_model.joblib`, sau đó khởi động service `ml-api` (được cấu hình sẵn trong `docker-compose.yml` dưới profile `ml`):

```powershell
cd 03-data-warehouse-snowflake
docker compose --profile ml up -d ml-api
```

Kiểm tra container đang chạy:
```powershell
docker compose ps
```

*(Nếu muốn chạy trực tiếp bằng Python trên máy không cần Docker)*:
```powershell
.venv\Scripts\python.exe -m uvicorn ml.serve_model:app --host 0.0.0.0 --port 8501
```

---

## 3. Kiểm tra trạng thái & Gọi dự đoán qua HTTP

### Bước 1: Kiểm tra endpoint `/health`
Tương đương bước gọi `GET http://localhost:8501/v1/models/tip_model` trong video gốc để xác nhận model đã sẵn sàng:

```powershell
curl http://localhost:8501/health
```
Kết quả trả về:
```json
{"status": "ok", "model_ready": true}
```

### Bước 2: Gửi request dự đoán (`POST /predict`)
Ta gửi JSON chứa đúng 7 trường features mà mô hình đã học (`passenger_count`, `trip_distance`, `PULocationID`, `DOLocationID`, `payment_type`, `fare_amount`, `tolls_amount`).

**Trường hợp 1: Thanh toán bằng thẻ tín dụng (`payment_type = "1"`)**
```powershell
curl -X POST http://localhost:8501/predict `
  -H "Content-Type: application/json" `
  -d '{"instances": [{"passenger_count": 1, "trip_distance": 12.2, "PULocationID": "193", "DOLocationID": "264", "payment_type": "1", "fare_amount": 20.4, "tolls_amount": 0.0}]}'
```
Với chuyến đi thanh toán bằng thẻ (`payment_type = "1"`), hệ thống ghi nhận tiền tip tự động nên mô hình dự đoán tiền tip dương (khoảng vài USD, tùy tập dữ liệu 2024 bạn train).

**Trường hợp 2: Thay đổi sang thanh toán tiền mặt (`payment_type = "2"`)**
```powershell
curl -X POST http://localhost:8501/predict `
  -H "Content-Type: application/json" `
  -d '{"instances": [{"passenger_count": 1, "trip_distance": 12.2, "PULocationID": "193", "DOLocationID": "264", "payment_type": "2", "fare_amount": 20.4, "tolls_amount": 0.0}]}'
```
Quan sát kết quả trả về: tiền tip dự đoán **giảm mạnh xuống gần `0` USD**! Lý do nghiệp vụ (giống hệt kết quả trong video gốc: `3.2 USD` tụt xuống `0.26 USD`) là vì với các chuyến trả tiền mặt (`payment_type = 2`), tài xế thường không nhập tiền tip vào hệ thống đồng hồ taxi, nên dữ liệu lịch sử ghi nhận `tip_amount ≈ 0` và mô hình đã học được đúng quy luật này từ One-Hot Encoding của `payment_type`.

---

## 4. Tổng kết Module 03

Vậy là bạn đã hoàn thành trọn vẹn vòng lặp kỹ thuật của Module 03 trên stack mới:
1. Tải & chuẩn hóa dữ liệu NYC Taxi bằng **Python + `dlt` → RustFS (`raw/` → `bronze/` → `parquet/`)**.
2. Điều phối bằng **Apache Airflow** và nạp vào **Snowflake (`STAGING` → `CORE` → `DATA_WAREHOUSE`)**.
3. Hiểu rõ **Micro-partitions**, **Clustering Keys (`CLUSTER BY`)**, **Columnar Storage** và cách tối ưu chi phí/hiệu năng.
4. Huấn luyện mô hình dự đoán tiền tip (`LinearRegression` + `Ridge` tuning) và đóng gói thành **FastAPI service** chạy trong Docker.

Bước tiếp theo ở **Module 04 (Analytics Engineering)**: chúng ta sẽ kết nối **dbt-snowflake** vào dữ liệu đã nạp để xây dựng các tầng `Intermediate` → `Marts` + `Data Quality Tests` và trực quan hóa trên **Power BI**.

<!-- nav:start -->
[← Trước: Machine Learning with Snowflake & Python](05-machine-learning-with-snowflake.md) · [Tiếp theo: Analytics Engineering Basics (Module 04) →](../04-analytics-engineering/01-analytics-engineering-basics.md)
<!-- nav:end -->
