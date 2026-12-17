# TSP Solver - DBA vs ACO vs MMAS

Ứng dụng desktop giải bài toán người du lịch (TSP) bằng Discrete Bat Algorithm (DBA), Ant Colony Optimization (ACO) và Min-Max Ant System (MMAS).

## 1. Cài đặt

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

Cài thư viện:
```bash
pip install -r requirements.txt
```

## 2. Chạy chương trình

```bash
python main.py
```

## 3. Chức năng

- Chạy riêng DBA.
- Chạy riêng ACO.
- Chạy riêng MMAS
- Chạy so sánh 2 hoặc 3 algorithm trên cùng dataset.
- Sinh tọa độ thành phố ngẫu nhiên hoặc thêm các file tọa độ có sẵn.
- Nhập TSPLIB `.tsp` có `NODE_COORD_SECTION`, hoặc CSV/TXT gồm tọa độ.
- Hiển thị bản đồ tuyến đường và đường cong hội tụ.
- Chạy nhiều lần độc lập và thống kê 6 chỉ số.

## 4. Định nghĩa các chỉ số

- **Best Distance:** khoảng cách tốt nhất trong các lần chạy.
- **Average Distance:** trung bình khoảng cách tốt nhất của từng lần chạy.
- **Standard Deviation:** độ lệch chuẩn của các khoảng cách tốt nhất.
- **Execution Time:** thời gian chạy trung bình của một lần chạy.
- **Convergence Speed:** mức cải thiện từ nghiệm tốt nhất ban đầu đến nghiệm cuối chia cho thời gian chạy (đơn vị khoảng cách/giây).
- **Iterations to Convergence:** vòng lặp đầu tiên có khoảng cách không vượt quá 1% so với nghiệm cuối; lấy trung bình qua các lần chạy.

## 5. Cấu trúc

- `algorithms/`: DBA , ACO và MMAS.
- `core/`: đối tượng TSP, khoảng cách và fitness.
- `data/`: sinh và đọc dataset.
- `evaluation/`: chạy thử nghiệm và thống kê.
- `gui/`: giao diện PyQt6 và biểu đồ.
- `main.py`: điểm khởi chạy.

Lưu ý: thời gian chạy phụ thuộc số thành phố, số vòng lặp, kích thước quần thể và số lần chạy. Với dataset lớn, nên bắt đầu bằng 20–50 thành phố.


## Chạy thực nghiệm DBA, ACO và MMAS

Tại thư mục gốc dự án, cài thư viện:

```bash
pip install -r requirements.txt
```

Khởi chạy giao diện:

```bash
python main.py
```

Ở trang Home, chọn số vòng lặp, số cá thể/kiến, số lần chạy và seed. Có thể chạy riêng DBA, ACO, MMAS hoặc chọn **DBA, ACO và MMAS (Comparison)** để so sánh cả ba.

Trang Comparison hiển thị:
- Best Distance, Worst Distance, Average Distance.
- Standard Deviation và Execution Time.
- Convergence Speed và Iterations to Convergence.
- Biểu đồ hội tụ, khoảng cách, độ lệch chuẩn, thời gian chạy và hành trình tốt nhất.

Lưu ý: `algorithms/dba.py` trong phiên bản project này hiện đã tích hợp 2-opt Local Search. Vì vậy, kết quả mang tên DBA thực chất là kết quả của phiên bản DBA có 2-opt, không phải DBA gốc thuần túy.
