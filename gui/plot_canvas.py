from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class PlotCanvas(FigureCanvas):
    def __init__(self, parent=None):
        self.figure = Figure(figsize=(5, 3), dpi=100, tight_layout=True)
        self.ax = self.figure.add_subplot(111)
        super().__init__(self.figure)
        self.setParent(parent)
        self.empty("Chưa có dữ liệu")

    def empty(self, message):
        self.ax.clear()
        self.ax.text(.5, .5, message, ha="center", va="center",
                     transform=self.ax.transAxes, color="#64748b")
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.draw()

    def plot_cities(self, cities, route=None, title="TSP Route"):
        self.ax.clear()
        xs = [p[0] for p in cities]
        ys = [p[1] for p in cities]
        self.ax.scatter(xs, ys, s=38, color="#2563eb", zorder=3)
        for i, (x, y) in enumerate(cities):
            self.ax.annotate(str(i), (x, y), xytext=(4, 4),
                             textcoords="offset points", fontsize=8)
        if route:
            full = route + [route[0]]
            self.ax.plot([cities[i][0] for i in full],
                         [cities[i][1] for i in full],
                         color="#0f766e", linewidth=1.7,
                         marker="o", markersize=3)
        self.ax.set_title(title)
        self.ax.set_xlabel("X")
        self.ax.set_ylabel("Y")
        self.ax.grid(alpha=.2)
        self.draw()

    def plot_convergence(self, histories):
        self.ax.clear()
        for name, history in histories.items():
            if history:
                self.ax.plot(range(1, len(history) + 1), history, label=name)
        self.ax.set_title("Convergence Curve")
        self.ax.set_xlabel("Iterations")
        self.ax.set_ylabel("Best Distance")
        self.ax.grid(alpha=.25)
        if histories:
            self.ax.legend()
        self.draw()

    def plot_distances(self, summaries):
        self.plot_metric(
            summaries,
            "best_distance",
            "Best Distance Comparison",
            "Distance"
        )

    def plot_distance_statistics(self, summaries):
        self.ax.clear()
        names = list(summaries)
        x = list(range(len(names)))
        width = 0.25
        for offset, key, label in [
            (-width, "best_distance", "Best"),
            (0, "average_distance", "Average"),
            (width, "worst_distance", "Worst"),
        ]:
            values = [summaries[n][key] for n in names]
            self.ax.bar([v + offset for v in x], values,
                        width=width, label=label)
        self.ax.set_xticks(x, names)
        self.ax.set_title("Best / Average / Worst Distance")
        self.ax.set_ylabel("Distance")
        self.ax.grid(axis="y", alpha=.2)
        self.ax.legend()
        self.draw()

    def plot_metric(self, summaries, key, title, ylabel):
        self.ax.clear()
        names = list(summaries)
        values = [summaries[name][key] for name in names]
        self.ax.bar(names, values)
        self.ax.set_title(title)
        self.ax.set_ylabel(ylabel)
        self.ax.grid(axis="y", alpha=.2)
        self.draw()

    def plot_standard_deviation(self, summaries):
        self.plot_metric(
            summaries, "std_deviation",
            "Stability Comparison (Standard Deviation)", "Std Deviation"
        )

    def plot_execution_time(self, summaries):
        self.plot_metric(
            summaries, "execution_time",
            "Average Execution Time", "Seconds"
        )
