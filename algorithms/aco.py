import random
import time


class ACO:
    """Ant Colony Optimization theo cấu trúc code ACO người dùng cung cấp."""

    def __init__(self, tsp, n_ants=20, iterations=500, alpha=1.0,
                 beta=2.0, rho=0.1, xi=0.1, q0=0.9, seed=None):
        self.tsp = tsp
        self.n = tsp.n
        self.n_ants = n_ants
        self.iterations = iterations
        self.alpha = alpha
        self.beta = beta
        self.rho = rho
        self.xi = xi
        self.q0 = q0
        self.rng = random.Random(seed)

        if self.n < 2:
            raise ValueError("TSP cần ít nhất 2 thành phố.")
        if n_ants <= 0 or iterations <= 0:
            raise ValueError("Số kiến và số vòng lặp phải dương.")
        if alpha < 0 or beta < 0:
            raise ValueError("Alpha và beta phải không âm.")
        if not 0 <= rho <= 1 or not 0 <= xi <= 1 or not 0 <= q0 <= 1:
            raise ValueError("Rho, xi và q0 phải nằm trong [0, 1].")

        nearest_route = [0]
        unvisited = set(range(1, self.n))
        while unvisited:
            current = nearest_route[-1]
            nxt = min(unvisited, key=lambda c: tsp.distance_matrix[current][c])
            nearest_route.append(nxt)
            unvisited.remove(nxt)
        nearest_distance = tsp.calculate_distance(nearest_route)
        self.tau0 = 1.0 / max(self.n * nearest_distance, 1e-12)
        self.pheromones = self._initial_pheromones()

    def _initial_pheromones(self):
        return [[0.0 if i == j else self.tau0 for j in range(self.n)]
                for i in range(self.n)]

    def calculate_probability(self, current_city, unvisited):
        weights = []
        for city in unvisited:
            d = self.tsp.distance_matrix[current_city][city]
            tau = self.pheromones[current_city][city]
            eta = 1.0 / max(d, 1e-12)
            weights.append((tau ** self.alpha) * (eta ** self.beta))
        total = sum(weights)
        if total <= 0:
            return [1.0 / len(unvisited)] * len(unvisited)
        return [w / total for w in weights]

    def construct_solution(self):
        start_city = self.rng.randrange(self.n)
        route = [start_city]
        unvisited = set(range(self.n))
        unvisited.remove(start_city)

        while unvisited:
            current = route[-1]
            candidates = sorted(unvisited)
            probabilities = self.calculate_probability(current, candidates)
            if self.rng.random() <= self.q0:
                next_city = candidates[probabilities.index(max(probabilities))]
            else:
                next_city = self.rng.choices(candidates, weights=probabilities, k=1)[0]

            tau = self.pheromones[current][next_city]
            updated = (1 - self.xi) * tau + self.xi * self.tau0
            self.pheromones[current][next_city] = updated
            self.pheromones[next_city][current] = updated
            route.append(next_city)
            unvisited.remove(next_city)

        return route

    def update_pheromones(self, best_route, best_distance):
        deposit = 1.0 / max(best_distance, 1e-12)
        for i in range(self.n):
            a = best_route[i]
            b = best_route[(i + 1) % self.n]
            updated = ((1 - self.rho) * self.pheromones[a][b]
                       + self.rho * deposit)
            self.pheromones[a][b] = updated
            self.pheromones[b][a] = updated

    def solve(self):
        start = time.perf_counter()
        self.pheromones = self._initial_pheromones()
        best_route = None
        best_distance = float("inf")
        history = []
        initial_best = float("inf")

        for iteration in range(self.iterations):
            for _ in range(self.n_ants):
                route = self.construct_solution()
                distance = self.tsp.calculate_distance(route)
                if distance < best_distance:
                    best_distance = distance
                    best_route = route[:]
            if iteration == 0:
                initial_best = best_distance
            self.update_pheromones(best_route, best_distance)
            history.append(best_distance)

        elapsed = time.perf_counter() - start
        return {
            "best_route": best_route,
            "best_distance": best_distance,
            "initial_best": initial_best,
            "convergence": history,
            "execution_time": elapsed,
            "iterations": self.iterations,
        }
