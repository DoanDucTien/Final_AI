import statistics


def convergence_iteration(history, final_best, tolerance=0.01):
    """Vòng lặp đầu tiên đạt ngưỡng final_best * (1 + tolerance)."""
    if not history:
        return 0
    threshold = final_best * (1 + tolerance)
    for index, value in enumerate(history, start=1):
        if value <= threshold:
            return index
    return len(history)


def summarize_runs(results):
    if not results:
        raise ValueError("Không có kết quả để thống kê.")

    distances = [r["best_distance"] for r in results]
    times = [r["execution_time"] for r in results]
    best_run = min(results, key=lambda r: r["best_distance"])
    avg = statistics.mean(distances)
    std = statistics.stdev(distances) if len(distances) > 1 else 0.0
    avg_time = statistics.mean(times)
    conv_iters = [
        convergence_iteration(r["convergence"], r["best_distance"])
        for r in results
    ]
    avg_conv_iter = statistics.mean(conv_iters)

    initial = best_run.get("initial_best", best_run["best_distance"])
    speed = max(0.0, initial - best_run["best_distance"]) / max(
        best_run["execution_time"], 1e-12
    )

    return {
        "best_distance": min(distances),
        "worst_distance": max(distances),
        "average_distance": avg,
        "std_deviation": std,
        "execution_time": avg_time,
        "convergence_speed": speed,
        "iterations_to_convergence": avg_conv_iter,
        "best_route": best_run["best_route"],
        "convergence": best_run["convergence"],
        "runs": len(results),
        "run_results": results,
    }
