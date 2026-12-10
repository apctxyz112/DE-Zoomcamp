# Pipeline Python nạp NYC Taxi vào PostgreSQL

Từ thư mục này, chạy `docker compose up -d pgdatabase`, rồi chạy:

~~~bash
uv sync --locked
uv run python ingest_data.py --year 2021 --month 1 --target-table yellow_taxi_data
docker compose exec pgdatabase psql -U root -d ny_taxi -c 'SELECT COUNT(*) FROM yellow_taxi_data;'
~~~

Nếu chạy script trong container cùng mạng Compose, dùng `--pg-host pgdatabase`. Nếu chạy trong terminal máy chủ Docker, dùng `--pg-host localhost` và cổng được publish. Script thay bảng đích khi bắt đầu một lần nạp, vì vậy hãy dùng bảng học tập riêng. Xem [bài giải thích script](../06-ingestion-script.md).
