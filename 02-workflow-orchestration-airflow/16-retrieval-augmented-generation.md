---
prev_url: 15-ai-assisted-airflow-development.md
next_url: 17-deploy-to-the-cloud.md
---
# Bài 16: Bonus — Retrieval Augmented Generation (RAG)

## 1. RAG là gì và tại sao nó giải quyết được "ảo giác" của AI?

LLM thông thường chỉ biết những gì nằm trong dữ liệu huấn luyện cũ của nó. Khi bạn hỏi về một phiên bản phần mềm mới (ví dụ: *Apache Airflow 2.10 có tính năng gì mới?*) hoặc tài liệu nội bộ công ty, model rất dễ trả lời chung chung hoặc bịa ra thông tin sai.

**RAG (Retrieval Augmented Generation)** giải quyết triệt để vấn đề này qua 3 bước:
1. **Retrieve (Truy xuất)**: Tìm các đoạn văn bản liên quan nhất trong kho tài liệu thực tế.
2. **Augment (Bổ sung ngữ cảnh)**: Ghép các đoạn tài liệu tìm được vào trong prompt gửi cho LLM.
3. **Generate (Sinh câu trả lời)**: LLM tổng hợp câu trả lời **chỉ dựa trên ngữ cảnh được cung cấp**.

## 2. Kiến trúc RAG Local miễn phí (Ollama + DuckDB)

Trong phiên bản gốc, bài học dùng Kestra KV Store + Google Gemini API. Để bạn có thể thực hành **miễn phí 100%, không cần thẻ tín dụng, không lo hết quota API**, hệ sinh thái mới sử dụng:
- **Ollama**: Chạy model chat (`llama3.2:3b`) và model tạo vector embedding (`nomic-embed-text`) ngay trên Docker.
- **DuckDB**: Đóng vai trò **Embedded Vector Store** (`/opt/airflow/data/rag_store.duckdb`), lưu trữ đoạn văn bản (`content`) kèm vector (`DOUBLE[]`), và tính độ tương đồng **Cosine Similarity** bằng NumPy.

```mermaid
flowchart LR
  Source["1. Airflow 2.10.4\nRELEASE_NOTES.rst"] --> Chunk["2. Chunking\n(800 ký tự, overlap 150)"]
  Chunk --> Embed["3. Ollama\n(nomic-embed-text)"]
  Embed --> Store[("4. DuckDB\nrag_documents")]
  Q["Câu hỏi người dùng"] --> QEmbed["Ollama Embed\ncâu hỏi"]
  QEmbed --> Sim["5. Cosine Similarity\nLấy Top-4 đoạn"]
  Store --> Sim
  Sim --> Chat["6. Ollama (llama3.2:3b)\nSinh câu trả lời chuẩn xác"]
```

## 3. Phân tích code trong [`scripts/rag_utils.py`](scripts/rag_utils.py)
- `chunk_markdown()`: Chia tài liệu dài thành các đoạn nhỏ 800 ký tự, gối đầu (overlap) 150 ký tự để không làm đứt gãy ngữ nghĩa giữa hai đoạn.
- `ingest_url_to_duckdb()`: Tải tài liệu từ URL, gọi `/api/embeddings` của Ollama cho từng chunk, lưu vào bảng `rag_documents` trong DuckDB.
- `retrieve_top_k()`: Chuyển câu hỏi thành vector, tính tích vô hướng chuẩn hóa (Cosine Similarity) với toàn bộ vector trong DuckDB, trả về `top_k=4` đoạn giống nhất.

## 4. Thực hành từng bước: So sánh Không RAG vs Có RAG

### Bước 1: Khởi động Ollama và tải 2 model (chỉ làm 1 lần)
```powershell
docker compose --profile ai up -d ollama
docker compose exec ollama ollama pull llama3.2:3b
docker compose exec ollama ollama pull nomic-embed-text
```

### Bước 2: Chạy DAG KHÔNG có RAG (`10_chat_without_rag`)
1. Mở Airflow UI → Unpause và Trigger DAG [`10_chat_without_rag`](dags/dag_10_chat_without_rag.py).
2. Vào task `ask_without_rag` → **Logs**.
3. **Quan sát**: Model chỉ đoán từ kiến thức cũ nên câu trả lời về Airflow 2.10 thường chung chung, thiếu chính xác hoặc kể nhầm tính năng của bản 2.7/2.8.

### Bước 3: Chạy DAG CÓ RAG (`11_chat_with_rag`)
1. Mở Airflow UI → Unpause và Trigger DAG [`11_chat_with_rag`](dags/dag_11_chat_with_rag.py).
2. Theo dõi 2 task:
   - `ingest_docs`: Tải `RELEASE_NOTES.rst` của Airflow 2.10.4 từ GitHub, tạo embedding và lưu vào DuckDB.
   - `answer_with_rag`: Truy xuất 4 đoạn liên quan nhất từ DuckDB và yêu cầu `llama3.2:3b` trả lời **chỉ dựa trên Context**.
3. Vào **Logs** của `answer_with_rag` và so sánh: câu trả lời lúc này nêu chính xác các tính năng có thật trong release notes của Airflow 2.10.4!

## 5. Best Practices khi làm RAG thực tế
1. **Cập nhật định kỳ**: Chạy lại pipeline ingest khi tài liệu gốc thay đổi.
2. **Tinh chỉnh kích thước Chunk**: Chunk quá nhỏ sẽ thiếu ngữ cảnh; quá lớn sẽ làm loãng vector embedding.
3. **Luôn yêu cầu LLM trích dẫn hoặc từ chối khi không có thông tin** trong System Prompt để tránh bịa đặt.

<!-- nav:start -->
[← Trước: AI-Assisted Airflow DAG Development](15-ai-assisted-airflow-development.md) · [Tiếp theo: Bonus: Deploy to the Cloud (Optional) →](17-deploy-to-the-cloud.md)
<!-- nav:end -->
