from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFrame, QLabel,
    QPushButton, QStackedWidget, QComboBox, QSpinBox, QDoubleSpinBox,
    QFileDialog, QMessageBox, QGroupBox, QFormLayout, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, QSplitter
)
from core.tsp import TSP
from data.generator import generate_cities
from data.loader import load_dataset
from evaluation.experiment import run_experiment, run_comparison
from gui.plot_canvas import PlotCanvas


STYLE = """
QMainWindow, QWidget { background:#f5f7fb; color:#1f2937; font-family:'Segoe UI'; font-size:10pt; }
QFrame#sidebar { background:#172554; border:0; }
QLabel#brand { color:white; font-size:18pt; font-weight:700; padding:18px 10px; }
QPushButton#nav { background:transparent; color:#dbeafe; text-align:left; padding:13px; border:0; border-radius:7px; }
QPushButton#nav:checked, QPushButton#nav:hover { background:#2563eb; color:white; }
QLabel#title { font-size:22pt; font-weight:700; color:#111827; }
QLabel#sub { color:#64748b; }
QGroupBox, QFrame#panel { background:white; border:1px solid #e2e8f0; border-radius:10px; margin-top:8px; padding:10px; }
QGroupBox { font-weight:600; }
QPushButton { background:#e2e8f0; border:0; border-radius:6px; padding:9px 13px; font-weight:600; }
QPushButton:hover { background:#cbd5e1; }
QPushButton#primary { background:#2563eb; color:white; }
QPushButton#primary:hover { background:#1d4ed8; }
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox { background:white; border:1px solid #cbd5e1; border-radius:5px; padding:6px; }
QTableWidget { background:white; border:1px solid #e2e8f0; gridline-color:#e2e8f0; }
QHeaderView::section { background:#eff6ff; padding:7px; border:0; font-weight:700; }
"""

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TSP Solver - DBA vs ACO")
        self.resize(1450, 900)
        self.tsp = TSP(generate_cities(20, 100, 42))
        self.dataset_name = "Random (20 cities)"
        self.summaries = {}
        self._build()

    def _build(self):
        root = QWidget()
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        sl = QVBoxLayout(sidebar)
        brand = QLabel("TSP\nDBA vs ACO")
        brand.setObjectName("brand")
        sl.addWidget(brand)
        self.stack = QStackedWidget()
        self.navs = []
        for i, (name, page) in enumerate([
            ("⌂   Home", self._home_page()),
            ("▦   Dataset", self._dataset_page()),
            ("⇄   Comparison", self._comparison_page()),
        ]):
            b = QPushButton(name)
            b.setObjectName("nav")
            b.setCheckable(True)
            b.setChecked(i == 0)
            b.clicked.connect(lambda checked=False, idx=i: self._navigate(idx))
            sl.addWidget(b)
            self.navs.append(b)
            self.stack.addWidget(page)
        sl.addStretch()
        footer = QLabel("TSP Optimization • v1.0")
        footer.setStyleSheet("color:#94a3b8; padding:10px;")
        sl.addWidget(footer)
        outer.addWidget(sidebar)
        outer.addWidget(self.stack, 1)

    def _navigate(self, index):
        self.stack.setCurrentIndex(index)
        for i, b in enumerate(self.navs):
            b.setChecked(i == index)

    def _shell(self, title, subtitle):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(13)
        t = QLabel(title); t.setObjectName("title")
        s = QLabel(subtitle); s.setObjectName("sub")
        layout.addWidget(t); layout.addWidget(s)
        return page, layout

    def _home_page(self):
        page, root = self._shell("Home", "Thiết lập bài toán, chọn thuật toán và chạy thử nghiệm.")
        top = QHBoxLayout()
        cfg = QGroupBox("Problem Configuration")
        form = QFormLayout(cfg)
        self.mode = QComboBox()
        self.mode.addItems(["DBA, ACO và MMAS (Comparison)", "DBA", "ACO", "MMAS"])
        self.iterations = QSpinBox(); self.iterations.setRange(10, 100000); self.iterations.setValue(500)
        self.population = QSpinBox(); self.population.setRange(2, 1000); self.population.setValue(30)
        self.runs = QSpinBox(); self.runs.setRange(1, 100); self.runs.setValue(5)
        self.seed = QSpinBox(); self.seed.setRange(0, 9999999); self.seed.setValue(42)
        form.addRow("Run mode:", self.mode)
        form.addRow("Max iterations:", self.iterations)
        form.addRow("Population / Ants:", self.population)
        form.addRow("Number of runs:", self.runs)
        form.addRow("Random seed:", self.seed)
        top.addWidget(cfg, 1)

        params = QGroupBox("Algorithm Parameters")
        pf = QFormLayout(params)
        self.dba_alpha = QDoubleSpinBox(); self.dba_alpha.setRange(.01, 1); self.dba_alpha.setValue(.9); self.dba_alpha.setSingleStep(.05)
        self.dba_gamma = QDoubleSpinBox(); self.dba_gamma.setRange(.01, 1); self.dba_gamma.setValue(.9); self.dba_gamma.setSingleStep(.05)
        self.loudness = QDoubleSpinBox(); self.loudness.setRange(.01, 1); self.loudness.setValue(1.0)
        self.pulse = QDoubleSpinBox(); self.pulse.setRange(.01, 1); self.pulse.setValue(.5)
        self.aco_alpha = QDoubleSpinBox(); self.aco_alpha.setRange(0, 10); self.aco_alpha.setValue(1)
        self.aco_beta = QDoubleSpinBox(); self.aco_beta.setRange(0, 10); self.aco_beta.setValue(2)
        self.rho = QDoubleSpinBox(); self.rho.setRange(0, 1); self.rho.setValue(.1)
        self.xi = QDoubleSpinBox(); self.xi.setRange(0, 1); self.xi.setValue(.1)
        self.q0 = QDoubleSpinBox(); self.q0.setRange(0, 1); self.q0.setValue(.9)
        self.mmas_alpha = QDoubleSpinBox(); self.mmas_alpha.setRange(0, 10); self.mmas_alpha.setValue(1.0)
        self.mmas_beta = QDoubleSpinBox(); self.mmas_beta.setRange(0, 10); self.mmas_beta.setValue(3.0)
        self.mmas_rho = QDoubleSpinBox(); self.mmas_rho.setRange(.001, 1); self.mmas_rho.setValue(.1)
        self.mmas_p_best = QDoubleSpinBox(); self.mmas_p_best.setRange(.001, .999); self.mmas_p_best.setValue(.05)
        self.mmas_gb_freq = QSpinBox(); self.mmas_gb_freq.setRange(0, 100000); self.mmas_gb_freq.setValue(25)
        for label, widget in [
            ("DBA alpha:", self.dba_alpha), ("DBA gamma:", self.dba_gamma),
            ("DBA loudness:", self.loudness), ("DBA pulse rate:", self.pulse),
            ("ACO alpha:", self.aco_alpha), ("ACO beta:", self.aco_beta),
            ("ACO rho:", self.rho), ("ACO xi:", self.xi), ("ACO q0:", self.q0),
            ("MMAS alpha:", self.mmas_alpha), ("MMAS beta:", self.mmas_beta),
            ("MMAS rho:", self.mmas_rho), ("MMAS p_best:", self.mmas_p_best),
            ("MMAS global-best frequency:", self.mmas_gb_freq)
        ]: pf.addRow(label, widget)
        top.addWidget(params, 1)
        root.addLayout(top)

        actions = QHBoxLayout()
        self.dataset_status = QLabel(f"Dataset: {self.dataset_name}")
        actions.addWidget(self.dataset_status); actions.addStretch()
        gen = QPushButton("Generate Random"); gen.clicked.connect(self.generate_from_home)
        load = QPushButton("Load Dataset"); load.clicked.connect(self.import_dataset)
        run_dba = QPushButton("▶ Run DBA")
        run_dba.setObjectName("primary")
        run_dba.clicked.connect(lambda: self.run_algorithm("DBA"))
        run_aco = QPushButton("▶ Run ACO")
        run_aco.clicked.connect(lambda: self.run_algorithm("ACO"))
        run_mmas = QPushButton("▶ Run MMAS")
        run_mmas.clicked.connect(lambda: self.run_algorithm("MMAS"))
        run_both = QPushButton("⇄ Run Comparison")
        run_both.setObjectName("primary")
        run_both.clicked.connect(lambda: self.run_algorithm("DBA, ACO và MMAS (Comparison)"))
        actions.addWidget(gen); actions.addWidget(load)
        actions.addWidget(run_dba); actions.addWidget(run_aco)
        actions.addWidget(run_mmas); actions.addWidget(run_both)
        root.addLayout(actions)

        split = QSplitter(Qt.Orientation.Horizontal)
        map_box = QGroupBox("TSP Route Preview")
        ml = QVBoxLayout(map_box)
        self.home_plot = PlotCanvas()
        self.home_plot.plot_cities(self.tsp.cities)
        ml.addWidget(self.home_plot)
        split.addWidget(map_box)

        status_box = QGroupBox("Experiment Status")
        st = QVBoxLayout(status_box)
        self.status = QLabel("Sẵn sàng. Tạo dữ liệu hoặc nhập dataset, sau đó chọn Run DBA, Run ACO hoặc Comparison.")
        self.status.setWordWrap(True)
        st.addWidget(self.status)
        st.addStretch()
        split.addWidget(status_box)
        split.setSizes([720, 400])
        root.addWidget(split, 1)
        return page

    def _dataset_page(self):
        page, root = self._shell("Dataset", "Tạo thành phố ngẫu nhiên hoặc nhập dữ liệu TSPLIB / CSV / TXT.")
        controls = QGroupBox("Dataset source")
        form = QFormLayout(controls)
        self.city_count = QSpinBox(); self.city_count.setRange(3, 1000); self.city_count.setValue(20)
        self.coord_limit = QSpinBox(); self.coord_limit.setRange(10, 100000); self.coord_limit.setValue(100)
        gen = QPushButton("Generate"); gen.setObjectName("primary"); gen.clicked.connect(self.generate_from_dataset)
        load = QPushButton("Import file..."); load.clicked.connect(self.import_dataset)
        form.addRow("Number of cities:", self.city_count)
        form.addRow("Coordinate limit:", self.coord_limit)
        form.addRow(gen, load)
        root.addWidget(controls)
        self.dataset_info = QLabel(self.dataset_name)
        root.addWidget(self.dataset_info)
        self.city_table = QTableWidget(0, 3)
        self.city_table.setHorizontalHeaderLabels(["City ID", "X", "Y"])
        self.city_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        root.addWidget(self.city_table, 1)
        self._refresh_city_table()
        return page

    def _comparison_page(self):
        page, root = self._shell("Comparison", "Kết quả thống kê sau nhiều lần chạy độc lập.")
        self.result_table = QTableWidget(0, 8)
        self.result_table.setHorizontalHeaderLabels([
            "Algorithm", "Best Distance", "Worst Distance", "Average Distance",
            "Standard Deviation", "Execution Time (s)", "Convergence Speed",
            "Iterations to Convergence"
        ])
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        root.addWidget(self.result_table)
        tabs = QTabWidget()
        self.conv_plot = PlotCanvas()
        self.dist_plot = PlotCanvas()
        self.route_plot = PlotCanvas()
        self.distance_stats_plot = PlotCanvas()
        self.std_plot = PlotCanvas()
        self.time_plot = PlotCanvas()
        tabs.addTab(self.conv_plot, "Convergence Curve")
        tabs.addTab(self.dist_plot, "Best Distance")
        tabs.addTab(self.distance_stats_plot, "Best / Average / Worst")
        tabs.addTab(self.std_plot, "Standard Deviation")
        tabs.addTab(self.time_plot, "Execution Time")
        tabs.addTab(self.route_plot, "Best Route")
        root.addWidget(tabs, 1)
        self.insights = QLabel("Chưa có kết quả. Hãy chạy DBA, ACO hoặc Comparison tại trang Home.")
        self.insights.setWordWrap(True)
        self.insights.setStyleSheet("background:white; border:1px solid #e2e8f0; border-radius:8px; padding:12px;")
        root.addWidget(self.insights)
        return page

    def _refresh_city_table(self):
        if not hasattr(self, "city_table"):
            return
        self.city_table.setRowCount(self.tsp.n)
        for i, (x, y) in enumerate(self.tsp.cities):
            for col, value in enumerate((i, f"{x:.3f}", f"{y:.3f}")):
                self.city_table.setItem(i, col, QTableWidgetItem(str(value)))

    def _set_dataset(self, cities, name):
        self.tsp = TSP(cities)
        self.dataset_name = name
        self.dataset_status.setText(f"Dataset: {name} ({self.tsp.n} cities)")
        if hasattr(self, "dataset_info"):
            self.dataset_info.setText(f"{name} — {self.tsp.n} thành phố")
        self.home_plot.plot_cities(self.tsp.cities)
        self._refresh_city_table()
        self.status.setText(f"Đã nạp {self.tsp.n} thành phố từ {name}.")

    def generate_from_home(self):
        cities = generate_cities(20, 100, self.seed.value())
        self._set_dataset(cities, "Random (20 cities)")

    def generate_from_dataset(self):
        cities = generate_cities(self.city_count.value(), self.coord_limit.value(), self.seed.value())
        self._set_dataset(cities, f"Random ({len(cities)} cities)")

    def import_dataset(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Chọn dataset TSP", "", "TSP / CSV / TXT (*.tsp *.csv *.txt)"
        )
        if not path:
            return
        try:
            cities = load_dataset(path)
            self._set_dataset(cities, Path(path).name)
        except Exception as exc:
            QMessageBox.critical(self, "Dataset error", str(exc))

    def _experiment_kwargs(self):
        return dict(
            iterations=self.iterations.value(),
            population_size=self.population.value(),
            runs=self.runs.value(),
            seed=self.seed.value(),
            dba_alpha=self.dba_alpha.value(),
            dba_gamma=self.dba_gamma.value(),
            loudness=self.loudness.value(),
            pulse_rate=self.pulse.value(),
            aco_alpha=self.aco_alpha.value(),
            aco_beta=self.aco_beta.value(),
            rho=self.rho.value(),
            xi=self.xi.value(),
            q0=self.q0.value(),
            mmas_alpha=self.mmas_alpha.value(),
            mmas_beta=self.mmas_beta.value(),
            mmas_rho=self.mmas_rho.value(),
            mmas_p_best=self.mmas_p_best.value(),
            mmas_gb_freq=self.mmas_gb_freq.value(),
        )

    def run_selected(self):
        self.run_algorithm(self.mode.currentText())

    def run_algorithm(self, mode):
        self.mode.setCurrentText(mode)
        self.status.setText("Đang chạy thử nghiệm... Vui lòng chờ.")
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()
        try:
            kwargs = self._experiment_kwargs()
            if mode in ("DBA", "ACO", "MMAS"):
                self.summaries = {
                    mode: run_experiment(self.tsp, mode, **kwargs)
                }
            else:
                self.summaries = run_comparison(self.tsp, **kwargs)
            self._show_results()
            self.status.setText(
                f"Hoàn thành: {mode}. Dataset có {self.tsp.n} thành phố, "
                f"{self.runs.value()} lần chạy, {self.iterations.value()} vòng lặp."
            )
            self._navigate(2)
        except Exception as exc:
            self.status.setText("Có lỗi khi chạy thử nghiệm.")
            QMessageBox.critical(self, "Experiment error", str(exc))

    def _show_results(self):
        names = list(self.summaries)
        self.result_table.setRowCount(len(names))
        metric_keys = [
            "best_distance", "worst_distance", "average_distance",
            "std_deviation", "execution_time", "convergence_speed",
            "iterations_to_convergence"
        ]
        for row, name in enumerate(names):
            summary = self.summaries[name]
            values = [name] + [
                f"{summary[key]:.4f}" if key != "iterations_to_convergence"
                else f"{summary[key]:.1f}" for key in metric_keys
            ]
            for col, value in enumerate(values):
                self.result_table.setItem(row, col, QTableWidgetItem(value))

        histories = {n: s["convergence"] for n, s in self.summaries.items()}
        self.conv_plot.plot_convergence(histories)
        self.dist_plot.plot_distances(self.summaries)
        self.distance_stats_plot.plot_distance_statistics(self.summaries)
        self.std_plot.plot_standard_deviation(self.summaries)
        self.time_plot.plot_execution_time(self.summaries)

        best_name = min(self.summaries, key=lambda n: self.summaries[n]["best_distance"])
        best = self.summaries[best_name]
        self.route_plot.plot_cities(self.tsp.cities, best["best_route"],
                                    f"Best Route - {best_name}")
        self.home_plot.plot_cities(self.tsp.cities, best["best_route"],
                                   f"Best Route - {best_name}")

        ranking = sorted(
            self.summaries.items(),
            key=lambda item: item[1]["best_distance"]
        )
        best_lines = [
            f"{name}: Best={summary['best_distance']:.3f}, "
            f"Average={summary['average_distance']:.3f}, "
            f"Time={summary['execution_time']:.3f}s"
            for name, summary in ranking
        ]
        insight = (
            f"Thuật toán có Best Distance thấp nhất: {best_name}. "
            f"Best Distance = {best['best_distance']:.3f}.\n"
            + "\n".join(best_lines)
            + "\nLưu ý: Convergence Speed hiện là mức cải thiện khoảng cách "
              "trên thời gian chạy của lần chạy tốt nhất; cần diễn giải thận trọng."
        )
        self.insights.setText(insight)
