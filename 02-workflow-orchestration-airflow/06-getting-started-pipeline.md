---
prev_url: 05-orchestrate-python-code.md
next_url: 07-load-taxi-data-to-postgres.md
---
# Bài 06: Getting Started Pipeline (REST API → Python → DuckDB)

## 1. Tổng quan bài thực hành

Đây là data pipeline hoàn chỉnh đầu tiên của chúng ta: lấy dữ liệu sản phẩm từ một REST API công khai, làm sạch/lọc cột bằng Python, và dùng **DuckDB** để chạy câu truy vấn phân tích OLAP ngay trong bộ nhớ.

```mermaid
flowchart LR
  Extract["1. extract\n(GET dummyjson.com/products)"] --> Transform["2. transform\n(Lọc cột bằng Python)"]
  Transform --> Query["3. query_with_duckdb\n(SQL AVG(price) GROUP BY brand)"]
```

## 2. Tại sao dùng DuckDB?
- **DuckDB** là hệ quản trị cơ sở dữ liệu phân tích dạng cột (in-process OLAP database), thường được ví như *"SQLite cho phân tích dữ liệu"*.
- Không cần cài server riêng, chạy trực tiếp trong tiến trình Python (`import duckdb`).
- Đọc trực tiếp file JSON, CSV, Parquet cực nhanh bằng SQL chuẩn.

## 3. Phân tích code [`dags/dag_03_getting_started_pipeline.py`](dags/dag_03_getting_started_pipeline.py)

1. **Task `extract`**:
   - Gọi `https://dummyjson.com/products` và lưu JSON thô vào `/opt/airflow/data/getting_started/raw_products.json` (được mount vào Docker volume `airflow_data`).
   - Trả về **đường dẫn file** (string) qua XCom.
2. **Task `transform`**:
   - Đọc `raw_products.json`, chỉ giữ lại các cột được chỉ định trong `params["columns_to_keep"]` (mặc định `["brand", "price"]`).
   - Ghi kết quả đã lọc ra `/opt/airflow/data/getting_started/products.json` và trả về đường dẫn mới.
3. **Task `query_with_duckdb`**:
   - Mở kết nối DuckDB in-memory (`duckdb.connect(database=":memory:")`).
   - Dùng `read_json_auto(?)` đọc trực tiếp file `products.json` và tính giá trung bình theo thương hiệu:
     ```sql
     SELECT brand, ROUND(AVG(price), 2) AS avg_price
     FROM read_json_auto(?)
     WHERE brand IS NOT NULL
     GROUP BY brand
     ORDER BY avg_price DESC;
     ```

## 4. Thực hành & Kiểm tra kết quả

1. Unpause và Trigger DAG **`03_getting_started_pipeline`**.
2. Vào chi tiết DAG Run → mở tab **Gantt** để quan sát thời gian chạy tuần tự của 3 task (`extract` → `transform` → `query_with_duckdb`).
3. Mở **Logs** của task `query_with_duckdb`, bạn sẽ thấy danh sách các thương hiệu và giá trung bình được sắp xếp giảm dần:
   ```text
   INFO - Brand: Apple                | Avg Price: ...
   INFO - Brand: ...
   ```
4. Thử Trigger lại với config tùy chỉnh để thấy tính linh hoạt của `Params`:
   ```json
   {"columns_to_keep": ["brand", "price", "category", "rating"]}
   ```

## Kiểm tra dữ liệu đi qua volume

Sau run thành công, xem cùng thư mục từ scheduler:

```bash
docker compose exec airflow-scheduler ls -lh /opt/airflow/data/getting_started
docker compose exec airflow-scheduler head -c 500 /opt/airflow/data/getting_started/products.json
```

JSON thô có khóa `products`. File đã lọc là một mảng, mỗi object có `brand` và `price` ở cấu hình mặc định. DuckDB đọc chính file đó và trả trung bình theo brand. Số dòng hoặc giá có thể đổi theo nội dung API và phân trang mặc định. `price` và `brand` phải có trong Params vì câu SQL dùng cả hai. Dữ liệu thiếu được đưa thành JSON null. DAG dùng tên file cố định và giới hạn một run hoạt động. Khi cần chạy song song nhiều run, dùng thư mục theo run ID.

**Bài tự làm:** Thêm `category` vào Params và đối chiếu file trên volume. Giải thích vì sao file JSON xem được từ task khác trong stack nhưng kết nối DuckDB `:memory:` biến mất khi process kết thúc.

<!-- nav:start -->
[← Trước: Orchestrate Python Code](05-orchestrate-python-code.md) · [Tiếp theo: Local DB: Load Taxi Data to Postgres →](07-load-taxi-data-to-postgres.md)
<!-- nav:end -->
