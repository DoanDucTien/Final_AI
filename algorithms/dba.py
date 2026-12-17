
import math
import random
import time


class DBA:
    """
    Improved Discrete Bat Algorithm cho TSP.

    Cơ chế:
    - Random Initialization
    - Swap Operator
    - 2-opt Local Search
    """

    def __init__(self, tsp, population_size=30, iterations=500,
                 alpha=0.9, gamma=0.9, loudness=1.0, pulse_rate=0.5,
                 seed=None, local_search_trials=10):

        if tsp.n < 2:
            raise ValueError("TSP cần ít nhất 2 thành phố.")

        if population_size < 2 or iterations < 1:
            raise ValueError("Population size phải >= 2 và iterations phải >= 1.")

        if local_search_trials < 1:
            raise ValueError("local_search_trials phải >= 1.")

        self.tsp = tsp
        self.population_size = population_size
        self.iterations = iterations

        self.alpha = alpha
        self.gamma = gamma

        self.initial_loudness = loudness
        self.initial_pulse_rate = pulse_rate

        self.local_search_trials = local_search_trials

        self.rng = random.Random(seed)

    # --------------------------------
    # 1. Swap Operator
    # --------------------------------
    def _swap(self, route):

        new_route = route[:]

        i, j = self.rng.sample(range(len(route)), 2)

        new_route[i], new_route[j] = (
            new_route[j], new_route[i]
        )

        return new_route

    # --------------------------------
    # 2. 2-opt Operator
    # --------------------------------
    def _two_opt(self, route):

        new_route = route[:]

        i, j = sorted(
            self.rng.sample(range(len(route)), 2)
        )

        new_route[i:j + 1] = reversed(
            new_route[i:j + 1]
        )

        return new_route

    # --------------------------------
    # 3. Local Search bằng 2-opt
    # --------------------------------
    def _local_search(self, best_route):

        best_local = best_route[:]

        best_local_distance = (
            self.tsp.calculate_distance(best_local)
        )

        # Thử nhiều phép 2-opt khác nhau
        for _ in range(self.local_search_trials):

            candidate = self._two_opt(best_route)

            candidate_distance = (
                self.tsp.calculate_distance(candidate)
            )

            if candidate_distance < best_local_distance:

                best_local = candidate
                best_local_distance = candidate_distance

        return best_local, best_local_distance

    # --------------------------------
    # 4. Main Algorithm
    # --------------------------------
    def solve(self):

        start = time.perf_counter()

        n = self.tsp.n

        # Random Initialization
        bats = []

        for _ in range(self.population_size):

            route = list(range(n))

            self.rng.shuffle(route)

            bats.append(route)

        # Khởi tạo Loudness và Pulse Rate
        loudness = [
            self.initial_loudness
        ] * self.population_size

        pulse = [
            self.initial_pulse_rate
        ] * self.population_size

        # Tính khoảng cách ban đầu
        scores = [
            self.tsp.calculate_distance(route)
            for route in bats
        ]

        # Tìm nghiệm tốt nhất ban đầu
        best_index = min(
            range(len(scores)),
            key=scores.__getitem__
        )

        best_route = bats[best_index][:]

        best_distance = scores[best_index]

        initial_best = best_distance

        history = []

        # Bắt đầu vòng lặp
        for iteration in range(1, self.iterations + 1):

            for i in range(self.population_size):

                accepted = False

                # --------------------------------
                # Bước 1: Tìm kiếm bằng Swap
                # --------------------------------

                candidate = self._swap(bats[i])

                candidate_distance = (
                    self.tsp.calculate_distance(candidate)
                )

                if (
                    self.rng.random() < loudness[i]
                    and candidate_distance < scores[i]
                ):

                    bats[i] = candidate

                    scores[i] = candidate_distance

                    accepted = True

                # --------------------------------
                # Bước 2: Local Search bằng 2-opt
                # --------------------------------

                if self.rng.random() > pulse[i]:

                    local, local_distance = (
                        self._local_search(best_route)
                    )

                    if (
                        self.rng.random() < loudness[i]
                        and local_distance < scores[i]
                    ):

                        bats[i] = local

                        scores[i] = local_distance

                        accepted = True

                # --------------------------------
                # Bước 3: Cập nhật nghiệm tốt nhất
                # --------------------------------

                if scores[i] < best_distance:

                    best_distance = scores[i]

                    best_route = bats[i][:]

                # --------------------------------
                # Bước 4: Cập nhật A và r
                # --------------------------------

                if accepted:

                    loudness[i] *= self.alpha

                    pulse[i] = (
                        self.initial_pulse_rate
                        * (1 - math.exp(-self.gamma * iteration))
                    )

            # Lưu lịch sử hội tụ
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
