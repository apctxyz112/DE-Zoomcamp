---
video_url: https://www.youtube.com/watch?v=B-WtpB0PuG4
video_duration_seconds: 952
prev_url: 04-internals-of-snowflake.md
next_url: 06-deploying-a-machine-learning-model.md
---
# Bài 05: Machine Learning với Snowflake và Python (`scikit-learn`)

Trong bài gốc, Zoomcamp minh họa **BigQuery ML** — cho phép Data Analyst xây dựng, đánh giá, giải thích và tinh chỉnh tham số (hyperparameter tuning) cho một mô hình hồi quy tuyến tính dự đoán tiền tip (`tip_amount`) hoàn toàn bằng câu lệnh SQL (`CREATE MODEL ...`).

Khi chuyển sang **Snowflake**, cần lưu ý một điểm khác biệt kỹ thuật quan trọng:
- **Snowflake không có cú pháp SQL `CREATE MODEL ... OPTIONS(model_type='linear_reg')`** như BigQuery ML (Snowflake Cortex ML tập trung vào Forecasting/Anomaly Detection, còn mô hình ML tổng quát trong hệ sinh thái Snowflake được viết bằng **Python / Snowpark ML / `scikit-learn`**).
- Vì vậy, trong phiên bản này, chúng ta **giữ nguyên 100% quy trình ML, tập features, điều kiện lọc dữ liệu, cách xử lý biến phân loại (One-Hot Encoding) và bước Hyperparameter Tuning** của file `big_query_ml.sql`, nhưng triển khai bằng **Python (`scikit-learn`)** trong [ml/train_tip_model.py](ml/train_tip_model.py) và điều phối qua Airflow DAG [dag_03_train_tip_model.py](dags/dag_03_train_tip_model.py).

---

## 1. Quy trình phát triển một mô hình Machine Learning

Một vòng đời ML chuẩn gồm các bước:
1. **Thu thập & chuẩn bị dữ liệu**: Đã hoàn tất ở các bài trước (dữ liệu Yellow Taxi nằm trong RustFS Parquet & Snowflake `DATA_WAREHOUSE`).
2. **Chọn thuật toán phù hợp**:
   - Dự đoán một **con số liên tục** (doanh số, giá cổ phiếu, tiền tip `tip_amount`) → dùng **Linear Regression** (hoặc Ridge/Lasso, Boosted Trees, DNN Regressor).
   - Phân cụm khách hàng → dùng K-Means.
   - Dự đoán **phân loại / nhãn** (email spam hay không) → dùng Logistic Regression, Decision Trees / XGBoost Classifier.
   - Trong bài này, ta dự đoán `tip_amount` (một con số) nên chọn **Linear Regression** và **Ridge Regression**.
3. **Feature Engineering & Preprocessing** (xử lý đặc trưng).
4. **Chia tập dữ liệu (Train / Test Split)**: Tách 80% để huấn luyện và 20% để đánh giá khách quan.
5. **Huấn luyện & Đánh giá (Evaluation)**: Dùng các chỉ số sai số như **MAE** (Mean Absolute Error), **RMSE** (Root Mean Squared Error), **R²**.
6. **Hyperparameter Tuning**: Tinh chỉnh tham số điều chuẩn (L2 regularization) để cải thiện mô hình.
7. **Triển khai (Deployment)**: Đóng gói model và phục vụ qua HTTP API (ở [Bài 06](06-deploying-a-machine-learning-model.md)).

---

## 2. Chọn Features và Lọc dữ liệu nhiễu

Từ bảng Yellow Taxi, ta chọn 7 cột làm features đầu vào và 1 cột nhãn (`tip_amount`):

```sql
SELECT
    passenger_count,
    trip_distance,
    PULocationID,
    DOLocationID,
    payment_type,
    fare_amount,
    tolls_amount,
    tip_amount
FROM NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered
WHERE fare_amount != 0
  AND tip_amount IS NOT NULL;
```

### Tại sao phải lọc `WHERE fare_amount != 0`?
Trong dữ liệu taxi NYC có khá nhiều chuyến đi ghi nhận `fare_amount = 0` (chuyến hủy, lỗi đồng hồ, chuyến miễn phí), và gần như toàn bộ các chuyến đó đều có `tip_amount = 0`. Nếu giữ lại, mô hình sẽ học sai quy luật giữa quãng đường và tiền tip.

---

## 3. Bẫy kiểu dữ liệu (Numeric vs Categorical) & Preprocessing

Đây là chi tiết rất hay trong bài giảng gốc mà bạn cần chú ý:
- Các cột `PULocationID` (mã khu vực đón), `DOLocationID` (mã khu vực trả), và `payment_type` (1 = thẻ tín dụng, 2 = tiền mặt, 3 = miễn phí...) được lưu trong Parquet/SQL dưới dạng **số nguyên (`INTEGER`)**.
- Nhưng về mặt ý nghĩa, chúng **KHÔNG phải đại lượng số học**! Khu vực `264` không hề "lớn gấp đôi" khu vực `132`, và `payment_type = 2` không lớn hơn `payment_type = 1`.
- Nếu để nguyên kiểu số nguyên, thuật toán hồi quy tuyến tính sẽ nhân trực tiếp với hệ số số học (hoặc chuẩn hóa min-max/z-score) — hoàn toàn sai bản chất!
- **Cách xử lý**: Ép kiểu 3 cột này sang **`STRING` (`VARCHAR`)** và áp dụng **One-Hot Encoding** (biến mỗi giá trị phân loại thành một vector thưa toàn `0` và một số `1` tại vị trí tương ứng):
  - Trong bản gốc `big_query_ml.sql`, ta tạo bảng `yellow_tripdata_ml` có `CAST(PULocationID AS STRING)`, `CAST(DOLocationID AS STRING)`, `CAST(payment_type AS STRING)` để BigQuery ML tự One-Hot Encode.
  - Trong `ml/train_tip_model.py`, ta dùng `ColumnTransformer` của `scikit-learn`:
    - `NUMERIC_FEATURES = ["passenger_count", "trip_distance", "fare_amount", "tolls_amount"]` → điền giá trị thiếu bằng `SimpleImputer(strategy="median")`.
    - `CATEGORICAL_FEATURES = ["PULocationID", "DOLocationID", "payment_type"]` → ép sang `str` và biến đổi bằng `OneHotEncoder(handle_unknown="ignore")`.

---

## 4. Huấn luyện, Đánh giá và Hyperparameter Tuning

Trong [ml/train_tip_model.py](ml/train_tip_model.py), hàm `train_and_evaluate` thực hiện 2 vòng huấn luyện tương ứng với 2 câu `CREATE MODEL` trong `big_query_ml.sql`:

1. **Mô hình cơ sở (`LinearRegression`)** — tương đương `tip_model`:
   - Tự động chia `train_test_split(test_size=0.2, random_state=42)` (tương đương `DATA_SPLIT_METHOD='AUTO_SPLIT'`).
   - Tính các chỉ số đánh giá trên tập test (`MAE`, `RMSE`, `R²`) — tương đương `ML.EVALUATE`.
   - Trong video gốc, mô hình cơ sở trên BigQuery cho `MAE ≈ 1` và `MSE ≈ 8–150` (tùy tập đánh giá), chưa tối ưu nhưng đủ để chứng minh toàn bộ luồng ML.

2. **Tinh chỉnh siêu tham số (`GridSearchCV` với `Ridge`)** — tương đương `tip_hyperparam_model`:
   - Trong `big_query_ml.sql`, BigQuery thử `l2_reg=hparam_candidates([0, 0.1, 1, 10])` với `num_trials=5`.
   - Trong `ml/train_tip_model.py`, `GridSearchCV` thử `Ridge` với `alpha` trong `[0.01, 0.1, 1.0, 10.0]` (cross-validation `cv=3`, tối ưu theo `neg_root_mean_squared_error`).
   - Mô hình tốt nhất được lưu thành `models/tip_model.joblib` và báo cáo metrics được lưu tại `models/tip_model_metrics.json`.

---

## 5. Cách chạy thực hành

### Cách 1: Chạy qua Airflow UI
Bật và trigger DAG [`03_train_tip_model`](dags/dag_03_train_tip_model.py) trên http://localhost:18080.

### Cách 2: Chạy trực tiếp bằng Python CLI
```powershell
cd 03-data-warehouse-snowflake

# Train từ dữ liệu Parquet đã tải về local (nhanh, không cần cloud)
python -m ml.train_tip_model --source local --sample-limit 200000

# Hoặc train trực tiếp từ bảng DATA_WAREHOUSE trên Snowflake (cần điền .env)
python -m ml.train_tip_model --source snowflake --sample-limit 200000
```

Sau khi chạy xong, kiểm tra file `models/tip_model_metrics.json` để xem `MAE`, `RMSE`, `R²` của cả hai mô hình trước và sau khi tuning!

<!-- nav:start -->
[← Trước: Internals of Snowflake](04-internals-of-snowflake.md) · [Tiếp theo: Deploying a Machine Learning Model →](06-deploying-a-machine-learning-model.md)
<!-- nav:end -->
