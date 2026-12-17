import csv
import re
from pathlib import Path


def load_dataset(file_path):
    """Đọc TSPLIB .tsp hoặc CSV/TXT có hai cột tọa độ x,y."""
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".tsp":
        return _load_tsplib(path)
    if suffix in (".csv", ".txt"):
        return _load_delimited(path)
    raise ValueError("Định dạng chưa hỗ trợ. Hãy dùng .tsp, .csv hoặc .txt.")


def _load_tsplib(path):
    coords = []
    in_section = False
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.strip()
            upper = line.upper()
            if upper.startswith("NODE_COORD_SECTION"):
                in_section = True
                continue
            if upper.startswith("EOF"):
                break
            if not in_section or not line:
                continue
            parts = line.split()
            if len(parts) >= 3:
                try:
                    coords.append((float(parts[1]), float(parts[2])))
                except ValueError:
                    continue
    if not coords:
        raise ValueError("Không tìm thấy NODE_COORD_SECTION hợp lệ trong file .tsp.")
    return coords


def _load_delimited(path):
    rows = []
    with path.open("r", encoding="utf-8-sig", errors="ignore", newline="") as f:
        sample = f.read(2048)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",; \t")
        except csv.Error:
            dialect = csv.excel
            dialect.delimiter = ","
        reader = csv.reader(f, dialect)
        for row in reader:
            if len(row) < 2:
                continue
            try:
                # Cho phép file có cột ID, x, y: lấy hai số cuối.
                nums = [float(re.sub(r"[^\d.eE+-]", "", item)) for item in row if item.strip()]
                if len(nums) >= 3:
                    rows.append((nums[-2], nums[-1]))
                elif len(nums) == 2:
                    rows.append((nums[0], nums[1]))
            except ValueError:
                continue
    if len(rows) < 2:
        raise ValueError("File cần có ít nhất hai dòng tọa độ x,y.")
    return rows
