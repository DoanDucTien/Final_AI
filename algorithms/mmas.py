import random
import time


class MMAS:
    """MAX-MIN Ant System (MMAS) cho bài toán TSP."""

    def __init__(self, tsp, n_ants=20, iterations=500, alpha=1.0, beta=3.0,
                 rho=0.1, p_best=0.05, gb_freq=25, stagnation_limit=100,
                 seed=None):
        self.tsp = tsp
        self.n = tsp.n
        self.n_ants = n_ants
        self.iterations = iterations
        self.alpha = alpha
        self.beta = beta
        self.rho = rho
        self.p_best = p_best
        self.gb_freq = gb_freq
        self.stagnation_limit = stagnation_limit
        self.rng = random.Random(seed)

        if self.n < 2:
            raise ValueError("TSP cần ít nhất 2 thành phố.")
        if n_ants <= 0 or iterations <= 0:
            raise ValueError("Số kiến và số vòng lặp phải dương.")
        if alpha < 0 or beta < 0:
            raise ValueError("Alpha và beta phải không âm.")
        if not 0 < rho <= 1:
            raise ValueError("Rho phải nằm trong (0, 1].")
        if not 0 < p_best < 1:
            raise ValueError("p_best phải nằm trong (0, 1).")
        if gb_freq < 0 or stagnation_limit < 0:
            raise ValueError("gb_freq và stagnation_limit phải không âm.")

        self.heuristic = [
            [0.0 if i == j else
             (1.0 / max(tsp.distance_matrix[i][j], 1e-12)) ** beta
             for j in range(self.n)]
            for i in range(self.n)
        ]
        self.tau_max = 0.0
        self.tau_min = 0.0
        self.pheromones = []
        self.choice_info = []
        self._set_limits(self._nearest_neighbor_distance())
        self.pheromones = self._initial_pheromones()

    def _nearest_neighbor_distance(self):
        route = [0]
        unvisited = set(range(1, self.n))
        while unvisited:
            current = route[-1]
            nxt = min(unvisited,
                      key=lambda city: self.tsp.distance_matrix[current][city])
            route.append(nxt)
            unvisited.remove(nxt)
        return self.tsp.calculate_distance(route)

    def _set_limits(self, best_distance):
        self.tau_max = 1.0 / (self.rho * max(best_distance, 1e-12))
        root = self.p_best ** (1.0 / self.n)
        avg_choices = self.n / 2.0
        denom = max((avg_choices - 1.0) * root, 1e-12)
        self.tau_min = min(
            self.tau_max * (1.0 - root) / denom, self.tau_max
        )

    def _initial_pheromones(self):
        return [[0.0 if i == j else self.tau_max for j in range(self.n)]
                for i in range(self.n)]

    def _compute_choice_info(self):
        self.choice_info = [
            [(tau ** self.alpha) * eta
             for tau, eta in zip(tau_row, eta_row)]
            for tau_row, eta_row in zip(self.pheromones, self.heuristic)
        ]

    def construct_solution(self):
        start_city = self.rng.randrange(self.n)
        route = [start_city]
        unvisited = [city for city in range(self.n) if city != start_city]

        while unvisited:
            current = route[-1]
            weights = [self.choice_info[current][city] for city in unvisited]
            if sum(weights) > 0:
                index = self.rng.choices(range(len(unvisited)),
                                         weights=weights, k=1)[0]
            else:
                index = self.rng.randrange(len(unvisited))
            route.append(unvisited.pop(index))
        return route

    def update_pheromones(self, route, distance):
        keep = 1.0 - self.rho
        for i in range(self.n):
            for j in range(self.n):
                self.pheromones[i][j] *= keep

        deposit = 1.0 / max(distance, 1e-12)
        for i in range(self.n):
            a = route[i]
            b = route[(i + 1) % self.n]
            self.pheromones[a][b] += deposit
            self.pheromones[b][a] += deposit

        for i in range(self.n):
            for j in range(self.n):
                if i == j:
                    self.pheromones[i][j] = 0.0
                else:
                    self.pheromones[i][j] = min(
                        self.tau_max,
                        max(self.tau_min, self.pheromones[i][j])
                    )

    def solve(self):
        start = time.perf_counter()
        best_route = None
        best_distance = float("inf")
        initial_best = float("inf")
        history = []
        stagnation = 0

        self._set_limits(self._nearest_neighbor_distance())
        self.pheromones = self._initial_pheromones()

        for iteration in range(1, self.iterations + 1):
            self._compute_choice_info()
            iter_route = None
            iter_distance = float("inf")

            for _ in range(self.n_ants):
                route = self.construct_solution()
                distance = self.tsp.calculate_distance(route)
                if distance < iter_distance:
                    iter_distance = distance
                    iter_route = route

            if iter_distance < best_distance:
                best_distance = iter_distance
                best_route = iter_route[:]
                self._set_limits(best_distance)
                stagnation = 0
            else:
                stagnation += 1

            if iteration == 1:
                initial_best = best_distance

            use_global = self.gb_freq > 0 and iteration % self.gb_freq == 0
            if use_global:
                self.update_pheromones(best_route, best_distance)
            else:
                self.update_pheromones(iter_route, iter_distance)

            if self.stagnation_limit and stagnation >= self.stagnation_limit:
                self.pheromones = self._initial_pheromones()
                stagnation = 0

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
