---
prev_url: 12-schedule-and-backfill-full-dataset.md
next_url: 14-context-engineering-with-chatgpt.md
---
# Bài 13: Introduction — Why AI for Workflows?

## 1. Tại sao Data Engineer cần biết cách dùng AI cho Workflow?

Trong công việc hàng ngày, một Data Engineer thường tốn nhiều thời gian cho các tác vụ lặp đi lặp lại:
- Viết code boilerplate cho Airflow DAG (`default_args`, `Params`, `retries`, `logging`).
- Tra cứu cú pháp của từng thư viện/hệ thống khác nhau (`psycopg2`, `minio`, `snowflake-connector-python`, `dbt` YAML tests).
- Viết SQL DDL tạo bảng, `MERGE INTO`, hoặc tài liệu mô tả cho từng model.

Các công cụ AI (LLM) giúp tăng tốc đáng kể những việc này:
1. **Khởi tạo khung DAG nhanh hơn**: Biến mô tả nghiệp vụ bằng ngôn ngữ tự nhiên thành khung code Python TaskFlow API trong vài giây.
2. **Giảm lỗi vặt**: Hỗ trợ kiểm tra cấu trúc SQL, gợi ý edge-case (ví dụ xử lý `NULL` trong `MD5(COALESCE(...))`).

## 2. Giới hạn của AI và Nguyên tắc cốt lõi

Tuy nhiên, AI **không thể thay thế** tư duy kiến trúc của kỹ sư dữ liệu:
- AI không tự biết hạ tầng mạng của bạn (ví dụ: MinIO chạy ở local Docker nên Snowflake Cloud không kéo trực tiếp được).
- AI có thể dùng cú pháp lỗi thời (như Airflow 1.x thay vì 2.10) nếu bạn không chỉ rõ phiên bản.
- AI có thể tự tin sinh ra câu lệnh SQL hoặc tham số không tồn tại (**hallucination**).

> [!IMPORTANT]
> **Nguyên tắc vàng:** *AI là trợ lý viết nháp tốc độ cao; **Context Engineering**, kiểm thử tự động (`airflow dags list-import-errors`, `dbt test`) và **human review** mới là yếu tố đảm bảo hệ thống chạy đúng trên production.*

Trong 3 bài tiếp theo (14, 15, 16), bạn sẽ học:
- **Bài 14**: Tại sao LLM hay viết sai khi thiếu ngữ cảnh (Context Engineering).
- **Bài 15**: Quy trình thực tế dùng AI hỗ trợ viết Airflow DAG (thay cho AI Copilot của Kestra).
- **Bài 16**: Tự xây dựng hệ thống **RAG** cục bộ miễn phí bằng **Ollama + DuckDB** để neo câu trả lời của AI vào tài liệu thật.

<!-- nav:start -->
[← Trước: ELT Workflow: Schedule, Backfill & dbt](12-schedule-and-backfill-full-dataset.md) · [Tiếp theo: Context Engineering with ChatGPT →](14-context-engineering-with-chatgpt.md)
<!-- nav:end -->
