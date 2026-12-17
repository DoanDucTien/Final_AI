import math


class TSP:
    """Lưu tọa độ thành phố và ma trận khoảng cách Euclid."""

    def __init__(self, cities):
        # cities: list[(x, y)]
        if len(cities) < 2:
            raise ValueError("Dataset phải có ít nhất 2 thành phố.")
        self.cities = [(float(x), float(y)) for x, y in cities]
        self.n = len(self.cities)
        self.distance_matrix = [
            [self.distance(i, j) for j in range(self.n)]
            for i in range(self.n)
        ]

    def distance(self, city_a, city_b):
        x1, y1 = self.cities[city_a]
        x2, y2 = self.cities[city_b]
        return math.hypot(x2 - x1, y2 - y1)

    def calculate_distance(self, route):
        if not route or len(route) != self.n or len(set(route)) != self.n:
            raise ValueError("Hành trình không hợp lệ.")
        total = sum(
            self.distance_matrix[route[i]][route[(i + 1) % self.n]]
            for i in range(self.n)
        )
        return total
