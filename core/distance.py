from core.tsp import TSP


def create_distance_matrix(cities):
    """Tạo ma trận khoảng cách từ danh sách tọa độ."""
    return TSP(cities).distance_matrix
