# ADM 2026 — Lab 01: Local Spark Setup & Bike Sharing Exploration

- **Học viên:** Trương Bá Hoàng Hiệp — **Mã học viên:** `B26CHKH043`
- **Học phần:** Khai phá dữ liệu nâng cao (PTIT 2026)
- **Bài toán xuyên suốt:** Thu thập, lưu trữ, làm sạch và dự báo nhu cầu thuê xe đạp theo giờ (`cnt = casual + registered`) trên Apache Spark cục bộ (`local[2]`), không sử dụng cloud hay cluster phân tán.

## 1. Môi trường thực thi thực tế
- **OS / Phần cứng:** Linux `7.1.5-100.fc43.x86_64`, 12 CPU cores, 15 GiB RAM.
- **Java JDK:** OpenJDK Temurin `17.0.20.1+1` (`JAVA_HOME=/usr/lib/jvm/java-17-temurin-jdk`).
- **Python:** `3.11.15` trong môi trường ảo `.venv`.
- **Thư viện:** `pyspark==3.5.10`, `numpy==1.26.4`, `pandas==2.2.3`, `scikit-learn==1.5.2`, `matplotlib==3.11.2`.

## 2. Lệnh cài đặt và chạy Lab 01 (Linux / bash)
```bash
export JAVA_HOME=/usr/lib/jvm/java-17-temurin-jdk
export PATH="$JAVA_HOME/bin:$PATH"

python3.11 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt matplotlib

# Lab 01: smoke test, khảo sát dữ liệu và thực nghiệm (đổi 10 nhóm + E1/E2)
.venv/bin/python scripts/lab1_smoke.py
.venv/bin/python scripts/lab1_explore.py
.venv/bin/python scripts/lab1_experiments.py
```

## 3. Dữ liệu đầu vào & Nguồn
- Sử dụng dữ liệu mô phỏng `data/raw/hour.csv` (`17.544` dòng, `17` cột, seed `2026`) theo schema UCI Bike Sharing (DOI: `10.24432/C5W894`, CC BY 4.0). Chi tiết nguồn và lưu ý minh bạch được ghi trong `data/PROVENANCE.md`.

## 4. Tóm tắt kết quả Lab 01
- **Smoke test (`reports/lab1/lab1_environment.json`):** `master=local[2]`, `rows=10000`, `partitions=2`, 5 nhóm × 2.000 bản ghi.
- **Thay đổi cá nhân (`id % 5` → `id % 10`):** 10 nhóm × 1.000 bản ghi, tổng vẫn 10.000 dòng / 2 partitions.
- **Khảo sát Bike Sharing (`lab1_explore.py`):** 17.544 dòng × 17 cột; biến mục tiêu `cnt` (`mean=143.09`, `stddev=77.16`, `min=1`, `max=388`).
- **E1 — So sánh song song (1 triệu dòng):** `local[1]` median `0.1277 s` (1 partition) vs `local[2]` median `0.1835 s` (2 partitions).
- **E2 — Truy vấn tự thiết kế (`workingday == 1`):** Cao điểm tại 18h (`258.98`), 17h (`258.39`), 7h (`257.91`), 8h (`256.83`); đối chiếu Python độc lập khớp 100%.
- **Báo cáo & dữ liệu:** Lưu tại `reports/lab1/` (`ADM_B26CHKH043_Lab01.pdf`, JSON và biểu đồ PNG).

## 5. Hạn chế và Phân tách đóng góp
- **Hạn chế:** Dữ liệu synthetic không đại diện hành vi người dùng thật; chế độ `local[2]` chỉ chạy 2 luồng trên 1 JVM cục bộ, không phải cluster nhiều máy.
- **Phân tách mã nguồn:**
  - *Mã có sẵn (Starter):* `scripts/common.py`, `scripts/generate_data.py`, `scripts/lab1_smoke.py`.
  - *Mã tự bổ sung (có AI hỗ trợ rà soát/chuẩn hóa):* `scripts/lab1_explore.py`, `scripts/lab1_experiments.py`.
