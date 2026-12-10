---
prev_url: 01-introduction.md
next_url: 03-dockerizing-pipeline.md
---
# 02 · Tạo môi trường Python và pipeline đầu tiên

**Mục tiêu**

Dùng môi trường Python riêng của dự án để phiên bản thư viện có thể tái lập.

Từ thư mục [pipeline](pipeline/), chạy:

~~~bash
uv sync --locked
uv run python -c "import pandas as pd; print(pd.__version__)"
~~~

`pyproject.toml` nêu thư viện dự án yêu cầu. `uv.lock` ghi các phiên bản đã giải quyết. Thư mục `.venv` giữ môi trường thực thi. Khi dùng `uv run`, bạn gọi đúng Python và thư viện của dự án.

Thử với một dữ liệu nhỏ để tách lỗi môi trường khỏi lỗi tải dữ liệu thật:

~~~python
import pandas as pd

trips = pd.DataFrame({"pickup_zone": ["A", "A", "B"], "fare": [12, 8, 15]})
print(trips.groupby("pickup_zone")["fare"].sum())
~~~

**Kết quả**

Khu A có tổng 20, khu B có tổng 15. Nếu chạy được trong terminal nhưng VS Code báo thiếu `pandas`, kiểm tra interpreter IDE đang chọn.

[Tiếp theo: Đóng gói pipeline](03-dockerizing-pipeline.md)
