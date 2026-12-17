import random


def generate_cities(count=20, coordinate_limit=100, seed=None):
    """Sinh danh sách tọa độ thành phố ngẫu nhiên."""
    rng = random.Random(seed)
    return [
        (rng.uniform(0, coordinate_limit), rng.uniform(0, coordinate_limit))
        for _ in range(count)
    ]
