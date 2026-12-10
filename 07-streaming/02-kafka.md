---
prev_url: 01-introduction.md
next_url: 03-produce-messages-to-kafka.md
---
# Apache Kafka trên Docker

Một **topic** là luồng sự kiện. **Partition** là đơn vị Kafka dùng để giữ thứ tự và chia tải. **Offset** là vị trí một sự kiện trong partition. Producer gửi bản ghi; các consumer trong cùng group chia nhau đọc các partition. Lab dùng một broker và một partition để bạn quan sát được rõ thứ tự.

Trong thư mục [code](code/), khởi động broker KRaft và tạo topic:

```bash
docker compose up -d --remove-orphans kafka
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --create --if-not-exists --topic rides --partitions 1 --replication-factor 1
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --describe --topic rides
```

Nếu kết nối chưa được, xem `docker compose logs --tail=50 kafka`. Trong Codespaces, producer Python chạy ngay trong terminal từ xa.

| Client | Địa chỉ |
| --- | --- |
| Python chạy ngoài Docker trên cùng host | `localhost:9092` |
| Flink hoặc Kafka CLI chạy bên trong Compose | `kafka:29092` |
| Controller KRaft | `kafka:29093` |

Broker trả về địa chỉ **advertised listener** để client tìm partition leader. Vì vậy, mở cổng thôi chưa đủ. Nếu producer nhận địa chỉ `kafka:29092` từ bên ngoài network Docker, DNS của host có thể không phân giải được. Khi đổi `KAFKA_HOST_PORT`, cập nhật `KAFKA_BOOTSTRAP_SERVERS` của producer/consumer trên host. Listener nội bộ giữ nguyên.

**Tự kiểm tra**

ghi topic, partition count và leader từ lệnh `--describe`. Đến bài producer, theo dõi số lượng bản ghi gửi thành công. Mở [nhánh Flink → RustFS](kafka-flink-rustfs.md) sau khi đã xem một consumer đọc topic.

[Kafka Docker](https://kafka.apache.org/41/getting-started/docker/)

[← Giới thiệu](01-introduction.md) · [Gửi sự kiện →](03-produce-messages-to-kafka.md)
