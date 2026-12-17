def calculate_fitness(route, distance_matrix):
    """Tính tổng quãng đường khép kín của một hành trình."""
    if not route:
        return 0.0
    n = len(route)
    return sum(
        distance_matrix[route[i]][route[(i + 1) % n]]
        for i in range(n)
    )
