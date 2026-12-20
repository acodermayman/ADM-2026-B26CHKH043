# Data Provenance — ADM 2026 (B26CHKH043)

- **Học viên:** Trương Bá Hoàng Hiệp (`B26CHKH043`)
- **Nguồn được chọn và sử dụng nhất quán cho cả 4 Lab:** Phương án A — Dữ liệu mô phỏng (synthetic) có sẵn trong gói `ADM_Local_Spark_Starter`.
- **Đường dẫn tệp:** `data/raw/hour.csv`
- **Tác giả / Script tạo dữ liệu:** `scripts/generate_data.py` (seed `2026`).
- **Quy mô xác minh (Lab 01):** `17.544` dòng, `17` cột, định dạng CSV, giai đoạn theo giờ `2011-01-01` đến `2012-12-31`.
- **Ngày xác minh:** `2026-12-20`.
- **Thay đổi đối với dữ liệu gốc:** Không chỉnh sửa `data/raw/hour.csv`.

## Nguồn tham chiếu schema & Giấy phép
Dữ liệu mô phỏng tuân theo cấu trúc 17 thuộc tính của bộ dữ liệu **UCI Bike Sharing Dataset**:
- **Trích dẫn:** Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. DOI: `10.24432/C5W894`.
- **URL:** https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset
- **Giấy phép:** CC BY 4.0.

## Lưu ý minh bạch
- `data/raw/hour.csv` là dữ liệu mô phỏng (synthetic) phục vụ thực hành ngoại tuyến, **không phải dữ liệu quan sát thực tế**; không suy rộng kết quả mô phỏng thành kết luận về hành vi người dùng thật.
