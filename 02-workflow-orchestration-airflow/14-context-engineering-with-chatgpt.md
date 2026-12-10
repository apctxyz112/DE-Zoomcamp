---
prev_url: 13-why-ai-for-workflows.md
next_url: 15-ai-assisted-airflow-development.md
---
# Bài 14: Context Engineering with ChatGPT

## 1. Context Engineering là gì?

**Context Engineering** là kỹ thuật thiết kế và cung cấp đầy đủ ngữ cảnh (phiên bản thư viện, kiến trúc hạ tầng, schema dữ liệu, file mẫu, ràng buộc bảo mật) vào prompt để LLM sinh ra kết quả chính xác, đúng phiên bản và có thể chạy được ngay.

## 2. Thử nghiệm thực tế: Khi AI thiếu Context

Hãy thử đặt câu hỏi chung chung cho ChatGPT (hoặc bất kỳ LLM nào) trong cửa sổ ẩn danh:

```text
Create an Apache Airflow DAG that loads NYC taxi data from a CSV file to MinIO and then to Snowflake.
```

Những lỗi rất phổ biến mà LLM thiếu ngữ cảnh sẽ mắc phải:
1. **Dùng cú pháp Airflow cũ (Deprecated)**:
   - Dùng `schedule_interval="@daily"` thay vì `schedule="@daily"` (đã deprecated từ Airflow 2.4+).
   - Dùng `PythonOperator(..., provide_context=True)` rườm rà thay vì **TaskFlow API (`@dag`, `@task`)** hiện đại.
   - Dùng `DummyOperator` thay vì `EmptyOperator`.
2. **Ảo giác kiến trúc (Architectural Hallucination)**:
   - Tự bịa ra `CREATE EXTERNAL STAGE ... URL='s3://minio:9000/...'` trên Snowflake — câu lệnh này **không thể chạy** vì Snowflake Cloud không truy cập được MinIO chạy trên Docker máy cá nhân.
3. **Hardcode thông tin nhạy cảm hoặc dùng Operator chưa cài**:
   - Hardcode password trực tiếp trong DAG hoặc import `SnowflakeOperator` từ gói provider chưa có trong `requirements.txt`.

## 3. So sánh Prompt: Không có Context vs Có Context

| Tiêu chí | Prompt thiếu Context | Prompt có Context Engineering |
| :--- | :--- | :--- |
| **Phiên bản** | Không nêu → AI đoán ngẫu nhiên (1.10 / 2.0 / 2.10) | Nêu rõ: `Apache Airflow 2.10.4, Python 3.11, TaskFlow API` |
| **Hạ tầng** | Không nêu → AI giả định MinIO có IP public | Nêu rõ: `MinIO local Docker -> Python PUT -> Snowflake Internal Stage` |
| **Thư viện** | AI tự bịa provider bất kỳ | Nêu rõ: chỉ dùng `minio`, `snowflake-connector-python` có trong `requirements.txt` |
| **Bảo mật** | AI có thể viết chuỗi password mẫu vào code | Nêu rõ: đọc từ `os.getenv(...)`, không hardcode credentials |

## 4. Bài học rút ra
- ❌ **Prompt ngắn, mơ hồ** → tốn nhiều thời gian debug code sai phiên bản.
- ✅ **Prompt giàu ngữ cảnh (Context-grounded)** → AI trở thành công cụ sinh code chuẩn chỉnh, chỉ cần review nhẹ là chạy được.

<!-- nav:start -->
[← Trước: Introduction: Why AI for Workflows?](13-why-ai-for-workflows.md) · [Tiếp theo: AI-Assisted Airflow DAG Development →](15-ai-assisted-airflow-development.md)
<!-- nav:end -->
