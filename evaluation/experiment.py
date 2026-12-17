from algorithms.dba import DBA
from algorithms.aco import ACO
from algorithms.mmas import MMAS
from evaluation.metrics import summarize_runs


def run_experiment(
    tsp, algorithm, iterations=500, population_size=30, runs=5, seed=42,
    dba_alpha=0.9, dba_gamma=0.9, loudness=1.0, pulse_rate=0.5,
    aco_alpha=1.0, aco_beta=2.0, rho=0.1, xi=0.1, q0=0.9,
    mmas_alpha=1.0, mmas_beta=3.0, mmas_rho=0.1,
    mmas_p_best=0.05, mmas_gb_freq=25,
):
    """Chạy một thuật toán nhiều lần độc lập và trả về thống kê."""
    algorithm = algorithm.upper()
    results = []

    for run_index in range(runs):
        run_seed = seed + run_index

        if algorithm == "DBA":
            solver = DBA(
                tsp, population_size=population_size, iterations=iterations,
                alpha=dba_alpha, gamma=dba_gamma, loudness=loudness,
                pulse_rate=pulse_rate, seed=run_seed
            )
        elif algorithm == "ACO":
            solver = ACO(
                tsp, n_ants=population_size, iterations=iterations,
                alpha=aco_alpha, beta=aco_beta, rho=rho, xi=xi,
                q0=q0, seed=run_seed
            )
        elif algorithm == "MMAS":
            solver = MMAS(
                tsp, n_ants=population_size, iterations=iterations,
                alpha=mmas_alpha, beta=mmas_beta, rho=mmas_rho,
                p_best=mmas_p_best, gb_freq=mmas_gb_freq, seed=run_seed
            )
        else:
            raise ValueError("Thuật toán phải là DBA, ACO hoặc MMAS.")

        results.append(solver.solve())

    return summarize_runs(results)


def run_comparison(tsp, **kwargs):
    """So sánh DBA, ACO và MMAS trên cùng một bộ dữ liệu/cấu hình chạy."""
    return {
        name: run_experiment(tsp, name, **kwargs)
        for name in ("DBA", "ACO", "MMAS")
    }
