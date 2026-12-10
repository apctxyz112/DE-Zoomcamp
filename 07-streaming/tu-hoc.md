# Tự học Module 07 · Kafka, Flink và RustFS

Bạn sẽ tự gửi sự kiện, dùng consumer để đọc từng offset, giải thích sự kiện đến trễ và kiểm chứng file do Flink ghi. Bài này dùng Kafka KRaft, PyFlink và kho RustFS của Module 3. Có thể học nửa đầu mà chưa cần tài khoản Snowflake.

## 1. Một sự kiện đi qua Kafka thế nào?

**Producer** gửi sự kiện vào một **topic**. Topic chia thành **partition**. Kafka cấp **offset** theo từng partition khi ghi. Trong một partition, offset thể hiện thứ tự bản ghi được thêm vào, nhưng timestamp trong nội dung có thể không tăng dần. Khi có nhiều partition, không suy ra thứ tự toàn cục chỉ từ offset.

**Consumer group** lưu tiến độ đọc độc lập với group khác. Trong một group, mỗi partition được giao cho một consumer tại một thời điểm. Hai group có thể đọc toàn bộ cùng một dữ liệu cho hai mục đích, ví dụ một group xem log và một group ghi DB. Broker giữ dữ liệu theo chính sách retention, nên một group mới dùng earliest chỉ đọc được phần log broker còn giữ.

| Khái niệm | Ví dụ với Taxi |
| --- | --- |
| Topic | `rides` |
| Payload | Mã điểm đón, số tiền, timestamp mili giây |
| Offset | Ví dụ 12 trong partition 0 |
| Consumer group | `rides-console` hoặc `rides-to-postgres` |
| Listener nội bộ | `kafka:29092` cho Flink trong Compose |
| Listener host | `localhost:9092` cho Python chạy ngoài Docker trên cùng host |

Kafka trả về địa chỉ broker mà client phải dùng sau khi bootstrap. Nếu Python nhận được hostname Compose từ ngoài network Docker, có thể bootstrap được nhưng đọc/ghi không được. Khi dùng Codespaces, chạy producer trong terminal của Codespace; việc mở port bằng trình duyệt không tự cấu hình địa chỉ Kafka cho client Windows.

## 2. Lab offset bằng hai group đọc độc lập

Từ `07-streaming/code`, bật Kafka và tạo topic theo [bài cấu hình broker](02-kafka.md). Sau khi `uv sync`, chạy:

~~~bash
uv run python src/producers/producer.py
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh   --bootstrap-server kafka:29092 --describe --topic rides
uv run python src/consumers/consumer.py
~~~

Lệnh cuối có thể chờ sự kiện tiếp theo; dùng Ctrl+C khi đã quan sát đủ. Producer hiện có đọc file mẫu rồi gửi các sự kiện. Log gửi dữ liệu hữu ích để quan sát, nhưng cần phía consumer hoặc đích xác nhận. Dùng một group mới để xem các bản ghi cũ khi cần:

~~~bash
docker compose exec kafka /opt/kafka/bin/kafka-console-consumer.sh   --bootstrap-server kafka:29092 --topic rides --group zoomcamp-offset-lab-01   --from-beginning --max-messages 3   --property print.partition=true --property print.offset=true
~~~

Nếu đã chạy group trên rồi, đổi hậu tố khi muốn thử với một group mới. Khi dùng cùng group, hành vi còn phụ thuộc offset đã commit. So offset của bản ghi thứ nhất và thứ hai trong cùng partition. Kiểm tra timestamp payload có nhất thiết tăng cùng offset hay không.

### Thử đường PostgreSQL

Bài [ghi bằng Python](05-save-events-to-postgresql.md) và [Flink chuyển tiếp](08-the-pass-through-flink-job.md) dùng bảng `processed_events`. Để đánh giá riêng từng cách, chạy lần lượt hoặc ghi số hàng ngay trước khi thử. Job chuyển tiếp Flink đọc từ latest, nên khởi động job và xác nhận nó đang chạy trước khi phát lô mới.

Mở `docker compose exec postgres psql -U postgres -d postgres`, rồi kiểm tra:

~~~sql
SELECT COUNT(*) AS rows_seen,
       COUNT(pickup_datetime) AS valid_event_times,
       MIN(pickup_datetime) AS first_seen
FROM processed_events;
~~~

Bảng chuyển tiếp là append-only. Phát lại cùng mẫu có thể làm số dòng tăng. Upsert chỉ có hiệu lực nếu đầu ra có khoá nghiệp vụ phù hợp và sink thật sự cập nhật theo khoá đó.

## 3. Event time, cửa sổ và watermark

**Event time** là thời điểm chuyến đi trong payload. **Processing time** là thời điểm tiến trình xử lý bản ghi. Event time phù hợp khi hỏi có bao nhiêu chuyến trong giờ 10:00, kể cả khi một vài bản ghi đến hệ thống muộn. Watermark là mốc tiến độ event time dùng để quyết định đóng cửa sổ. Với ví dụ `event_timestamp - INTERVAL '5' SECOND`, watermark dựa vào tiến độ timestamp tại nguồn. Trên luồng nhiều partition, partition im lặng hoặc đi sau có thể làm tiến độ chung chậm.

Ví dụ một partition gửi bốn sự kiện:

| Thứ tự đến | Event time | Tiền | Cửa sổ 1 giờ |
| --- | --- | --- | --- |
| 1 | 10:10:00 | 12 | 10:00 |
| 2 | 10:40:00 | 8 | 10:00 |
| 3 | 11:00:10 | 5 | 11:00 |
| 4 | 10:55:00 | 3 | 10:00 nhưng đến sau watermark minh hoạ |

Sau dòng thứ ba, watermark lý tưởng hoá đi qua 11:00:05. Khi watermark đã được phát và cửa sổ 10:00 đóng, kết quả của hai dòng đầu là 2 chuyến và tổng 20. Một bản ghi cũ đến sau không mặc nhiên làm cửa sổ cũ được cập nhật. Cơ chế dữ liệu đến muộn phải phù hợp với toán tử và các tùy chọn trong job.

| Cửa sổ | Kết quả mong muốn |
| --- | --- |
| Tumbling | Tổng mỗi giờ riêng biệt |
| Sliding | Tổng 15 phút gần nhất mỗi phút, các kết quả có thể chồng lên nhau |
| Session | Các cụm hoạt động theo khoá, kết thúc khi vượt ngưỡng im lặng |

Mở [bài tumbling thực hành](10-aggregation-with-tumbling-windows.md). Bảng tổng hợp có khoá `(window_start, PULocationID)`. Khoá giúp JDBC cập nhật hàng của một cửa sổ khi có kết quả mới cho cùng tổ hợp; khoá không thay quy tắc watermark.

## 4. Checkpoint, savepoint và file chờ hoàn tất

**Checkpoint** giữ tiến độ nguồn và state để job có thể phục hồi. **Savepoint** thường được tạo theo chủ đích để dừng hoặc nâng cấp một job sau đó. Khi khôi phục từ state phù hợp, tiến độ đã lưu có thể chi phối việc bắt đầu đọc. Khi submit job mới với earliest và không khôi phục state, nó có thể phát lại dữ liệu Kafka.

Một sink có thể ghi state hoặc commit file theo checkpoint. Commit offset, commit bảng DB và việc file đã có thể đọc được là các tín hiệu khác nhau. Không thể suy từ một dòng log checkpoint rằng mọi đích đều ghi chính xác một lần; điều đó phụ thuộc connector và cơ chế commit. Với JDBC, thử chạy lại và kiểm chứng khoá. Với RustFS, kiểm chứng prefix và tránh gộp hai bản replay.

## 5. Lưu raw JSON vào RustFS và đối chứng với Spark

Bật RustFS Module 3, chọn bucket `nyc-taxi-lake`, chạy [bài Kafka/Flink/RustFS](kafka-flink-rustfs.md) và đặt run label riêng:

~~~bash
docker compose exec jobmanager ./bin/flink run -d   -py /opt/src/job/rustfs_sink.py -- --run-label self-study-01
~~~

Quan sát UI Flink ở port 8081. Sau khi có checkpoint và thời gian cuộn file, tìm file hoàn tất trong `raw/stream/rides/self-study-01/`. Mở hai dòng JSON để kiểm tra `pickup_location_id`, `total_amount` và `pickup_epoch_ms`. Dùng Spark của Module 6 đọc prefix bằng `--source-format json`; ghi Parquet sang prefix khác và so số trips theo ngày/khu vực.

| Hiện tượng | Kiểm tra |
| --- | --- |
| Producer chạy nhưng consumer chỉ chờ | Topic, listener, group và offset |
| Job Flink chạy mà bảng cửa sổ trống | Dữ liệu đầu vào, event time và watermark có qua cuối cửa sổ chưa |
| Không có part file hoàn tất | Có checkpoint thành công, quyền ghi đúng bucket và đủ thời gian cuộn file chưa |
| Có hai lần cùng tổng khi đọc cả raw | Mẫu nguồn được phát lại hoặc Spark đọc nhiều run label cùng lúc |

**Hoàn thành khi:** Có một offset thật, một run checkpoint, một prefix raw và một phép đếm đối chứng ở Spark hoặc SQL. Giải thích được khác biệt giữa phát lại nguồn và khôi phục job. Khi kết thúc, dừng job bằng [hướng dẫn dọn lab](13-cleanup.md).

[Kafka Docker](https://kafka.apache.org/41/getting-started/docker/) · [Event time trong Flink](https://nightlies.apache.org/flink/flink-docs-release-2.2/docs/concepts/time/) · [Quay lại mục lục](README.md) · [Dự án cuối khóa](../projects/huong-dan-du-an.md)
