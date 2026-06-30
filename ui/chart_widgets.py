# ui/chart_widgets.py
import matplotlib

matplotlib.use("QtAgg")

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from PySide6.QtWidgets import QWidget, QVBoxLayout
from config import format_size

TAB10_COLORS = plt.cm.tab10.colors


def _apply_chinese_font():
    """Apply Chinese font settings (call after style.use)."""
    matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial"]
    matplotlib.rcParams["axes.unicode_minus"] = False


class PieChartWidget(QWidget):
    """Pie chart showing file type distribution."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._figure = Figure(figsize=(5, 4), dpi=100)
        self._canvas = FigureCanvas(self._figure)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._canvas)

    def update_chart(self, data: list[tuple[str, int]], style: str = "default"):
        """Update pie chart with (label, size) pairs."""
        self._figure.clear()
        matplotlib.style.use(style)
        _apply_chinese_font()

        if not data:
            ax = self._figure.add_subplot(111)
            ax.text(0.5, 0.5, "无数据", ha="center", va="center", fontsize=14)
            ax.set_axis_off()
            self._canvas.draw()
            return

        ax = self._figure.add_subplot(111)
        labels = [d[0] for d in data]
        sizes = [d[1] for d in data]
        total = sum(sizes)

        def autopct(pct):
            val = int(pct * total / 100)
            return f"{pct:.1f}%\n({format_size(val)})"

        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=labels,
            autopct=autopct,
            startangle=90,
            colors=TAB10_COLORS[:len(sizes)],
            textprops={"fontsize": 9},
        )
        for t in autotexts:
            t.set_fontsize(8)
        ax.set_title("文件类型占比", fontsize=14, pad=12)

        self._figure.tight_layout()
        self._canvas.draw()


class BarChartWidget(QWidget):
    """Horizontal bar chart showing top N items by size."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._figure = Figure(figsize=(5, 4), dpi=100)
        self._canvas = FigureCanvas(self._figure)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._canvas)

    def update_chart(
        self, data: list[tuple[str, int]], title: str = "大小排行", style: str = "default"
    ):
        """Update bar chart with (name, size) pairs."""
        self._figure.clear()
        matplotlib.style.use(style)
        _apply_chinese_font()

        if not data:
            ax = self._figure.add_subplot(111)
            ax.text(0.5, 0.5, "无数据", ha="center", va="center", fontsize=14)
            ax.set_axis_off()
            self._canvas.draw()
            return

        ax = self._figure.add_subplot(111)
        # Reverse so largest is at top
        names = [d[0] for d in reversed(data)]
        sizes = [d[1] for d in reversed(data)]

        bars = ax.barh(range(len(names)), sizes, color=TAB10_COLORS[:len(names)])
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names, fontsize=9)
        ax.set_xlabel("大小", fontsize=10)
        ax.set_title(title, fontsize=14, pad=12)

        # Add size labels on bars
        for bar, size in zip(bars, sizes):
            ax.text(
                bar.get_width() + max(sizes) * 0.01,
                bar.get_y() + bar.get_height() / 2,
                format_size(size),
                va="center",
                fontsize=8,
            )

        self._figure.tight_layout()
        self._canvas.draw()
