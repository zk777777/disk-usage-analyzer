# ui/main_window.py
import os
import time
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QProgressBar,
    QComboBox, QSplitter, QMessageBox, QApplication,
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent

from ui.chart_widgets import PieChartWidget, BarChartWidget
from ui.table_widget import RankTableWidget
from ui.filter_bar import FilterBar
from ui.theme import get_theme_colors, detect_system_theme
from core.scanner import scan_directory
from core.analyzer import Analyzer
from core.exporter import export_chart_png, export_table_csv, export_all_zip
from models.data_types import ScanResult
from config import TOP_N_CHART, TOP_N_TABLE, format_size


class ScanWorker(QThread):
    """Background thread for directory scanning."""
    progress = Signal(int, int, str)  # file_count, total_size, current_path
    finished = Signal(object, float)  # ScanResult, elapsed_seconds
    error = Signal(str)

    def __init__(self, path: str):
        super().__init__()
        self._path = path

    def run(self):
        try:
            start = time.time()
            result = scan_directory(self._path, progress_cb=self._on_progress)
            elapsed = time.time() - start
            self.finished.emit(result, elapsed)
        except Exception as e:
            self.error.emit(str(e))

    def _on_progress(self, file_count: int, total_size: int, current_path: str):
        self.progress.emit(file_count, total_size, current_path)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("磁盘空间分析工具")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)

        self._theme = detect_system_theme()
        self._colors = get_theme_colors(self._theme)
        self._scan_result: ScanResult | None = None
        self._analyzer: Analyzer | None = None
        self._worker: ScanWorker | None = None

        self._setup_ui()
        self._apply_theme()
        self.setAcceptDrops(True)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # --- Top bar: directory selection ---
        top_bar = QHBoxLayout()
        self._path_label = QLabel("请选择目录...")
        self._path_label.setStyleSheet("padding: 4px;")
        top_bar.addWidget(self._path_label, stretch=1)

        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self._browse_directory)
        top_bar.addWidget(browse_btn)

        self._scan_btn = QPushButton("开始分析")
        self._scan_btn.clicked.connect(self._start_scan)
        self._scan_btn.setEnabled(False)
        top_bar.addWidget(self._scan_btn)

        self._cancel_btn = QPushButton("取消")
        self._cancel_btn.clicked.connect(self._cancel_scan)
        self._cancel_btn.setVisible(False)
        top_bar.addWidget(self._cancel_btn)

        main_layout.addLayout(top_bar)

        # --- Progress bar ---
        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 0)  # indeterminate
        self._progress_bar.setVisible(False)
        self._status_label = QLabel("")
        main_layout.addWidget(self._progress_bar)
        main_layout.addWidget(self._status_label)

        # --- Charts area ---
        charts_splitter = QSplitter(Qt.Horizontal)

        self._pie_chart = PieChartWidget()
        charts_splitter.addWidget(self._pie_chart)

        # Bar chart with mode selector
        bar_container = QWidget()
        bar_layout = QVBoxLayout(bar_container)
        bar_layout.setContentsMargins(0, 0, 0, 0)
        self._bar_mode = QComboBox()
        self._bar_mode.addItems(["按文件夹大小", "按文件大小"])
        self._bar_mode.currentIndexChanged.connect(self._update_bar_chart)
        bar_layout.addWidget(self._bar_mode)
        self._bar_chart = BarChartWidget()
        bar_layout.addWidget(self._bar_chart)
        charts_splitter.addWidget(bar_container)

        charts_splitter.setSizes([500, 500])
        main_layout.addWidget(charts_splitter, stretch=2)

        # --- Table ---
        self._table = RankTableWidget()
        main_layout.addWidget(self._table, stretch=1)

        # --- Bottom bar: filter + export ---
        bottom_bar = QHBoxLayout()
        self._filter_bar = FilterBar()
        self._filter_bar.filter_changed.connect(self._on_filter_changed)
        bottom_bar.addWidget(self._filter_bar, stretch=1)

        export_img_btn = QPushButton("导出图片")
        export_img_btn.clicked.connect(self._export_images)
        bottom_bar.addWidget(export_img_btn)

        export_csv_btn = QPushButton("导出CSV")
        export_csv_btn.clicked.connect(self._export_csv)
        bottom_bar.addWidget(export_csv_btn)

        export_zip_btn = QPushButton("全部打包")
        export_zip_btn.clicked.connect(self._export_zip)
        bottom_bar.addWidget(export_zip_btn)

        main_layout.addLayout(bottom_bar)

    def _apply_theme(self):
        c = self._colors
        self.setStyleSheet(f"""
            QMainWindow {{ background-color: {c['bg']}; }}
            QLabel {{ color: {c['text']}; }}
            QPushButton {{
                background-color: {c['accent']};
                color: white;
                border: none;
                padding: 6px 16px;
                border-radius: 4px;
            }}
            QPushButton:hover {{ background-color: #1a8ae8; }}
            QPushButton:disabled {{ background-color: #888; }}
            QTableWidget {{
                background-color: {c['table_bg']};
                color: {c['text']};
                gridline-color: #444;
            }}
            QHeaderView::section {{
                background-color: {c['header_bg']};
                color: {c['text']};
                padding: 4px;
                border: 1px solid #555;
            }}
            QComboBox {{
                background-color: {c['table_bg']};
                color: {c['text']};
                padding: 4px;
            }}
            QProgressBar {{
                border: 1px solid #555;
                background-color: {c['table_bg']};
            }}
            QProgressBar::chunk {{ background-color: {c['accent']}; }}
        """)

    def _browse_directory(self):
        path = QFileDialog.getExistingDirectory(self, "选择目录")
        if path:
            self._set_directory(path)

    def _set_directory(self, path: str):
        self._path_label.setText(path)
        self._selected_path = path
        self._scan_btn.setEnabled(True)

    def _start_scan(self):
        path = getattr(self, "_selected_path", None)
        if not path or not os.path.isdir(path):
            QMessageBox.warning(self, "错误", "请选择有效的目录")
            return

        self._scan_btn.setEnabled(False)
        self._cancel_btn.setVisible(True)
        self._progress_bar.setVisible(True)
        self._status_label.setText("扫描中...")

        self._worker = ScanWorker(path)
        self._worker.progress.connect(self._on_scan_progress)
        self._worker.finished.connect(self._on_scan_finished)
        self._worker.error.connect(self._on_scan_error)
        self._worker.start()

    def _cancel_scan(self):
        if self._worker and self._worker.isRunning():
            self._worker.terminate()
            self._worker.wait()
        self._progress_bar.setVisible(False)
        self._cancel_btn.setVisible(False)
        self._scan_btn.setEnabled(True)
        self._status_label.setText("扫描已取消")

    def _on_scan_progress(self, file_count: int, total_size: int, current_path: str):
        """Update status bar during scanning."""
        size_str = format_size(total_size)
        # Show last 60 chars of path if too long
        display_path = current_path if len(current_path) <= 60 else "..." + current_path[-57:]
        self._status_label.setText(
            f"已扫描 {file_count:,} 个文件，总大小 {size_str}　|　{display_path}"
        )

    def _on_scan_finished(self, result: ScanResult, elapsed: float):
        self._progress_bar.setVisible(False)
        self._cancel_btn.setVisible(False)
        self._scan_btn.setEnabled(True)

        if not result.files:
            self._status_label.setText("该目录为空，无数据可展示")
            return

        self._scan_result = result
        self._analyzer = Analyzer(result)
        self._refresh_views()

        # Build summary
        skipped_msg = f"，跳过 {result.skipped_count} 个无权限项" if result.skipped_count else ""
        type_count = len(result.type_stats)
        dir_count = len(result.dirs)

        summary = (
            f"扫描完成！\n\n"
            f"📊 文件总数：{len(result.files):,} 个\n"
            f"📁 文件夹数：{dir_count:,} 个\n"
            f"💾 总大小：{format_size(result.total_size)}\n"
            f"📄 文件类型：{type_count} 种\n"
            f"⏱ 耗时：{elapsed:.1f} 秒{skipped_msg}"
        )

        self._status_label.setText(
            f"扫描完成 | {len(result.files):,} 个文件 | {format_size(result.total_size)} | 耗时 {elapsed:.1f}s{skipped_msg}"
        )

        QMessageBox.information(self, "扫描总结", summary)

    def _on_scan_error(self, msg: str):
        self._progress_bar.setVisible(False)
        self._cancel_btn.setVisible(False)
        self._scan_btn.setEnabled(True)
        QMessageBox.critical(self, "扫描错误", msg)

    def _on_filter_changed(self, excluded: set[str]):
        self._refresh_views()

    def _refresh_views(self):
        if not self._analyzer:
            return
        try:
            excluded = self._filter_bar.get_excluded_categories()
            style = self._colors["chart_style"]

            # Pie chart
            pie_data = self._analyzer.get_pie_data(exclude_categories=excluded)
            self._pie_chart.update_chart(pie_data, style=style)

            # Bar chart
            self._update_bar_chart()

            # Table
            table_data = self._analyzer.get_table_data(top_n=TOP_N_TABLE, exclude_categories=excluded)
            self._table.update_data(table_data)
        except Exception as e:
            self._status_label.setText(f"刷新视图出错: {e}")

    def _update_bar_chart(self):
        if not self._analyzer:
            return
        excluded = self._filter_bar.get_excluded_categories()
        mode = "dirs" if self._bar_mode.currentIndex() == 0 else "files"
        title = "文件夹大小排行" if mode == "dirs" else "文件大小排行"
        bar_data = self._analyzer.get_bar_data(mode=mode, top_n=TOP_N_CHART, exclude_categories=excluded)
        self._bar_chart.update_chart(bar_data, title=title, style=self._colors["chart_style"])

    def _export_images(self):
        if not self._analyzer:
            QMessageBox.information(self, "提示", "请先扫描目录")
            return
        path, _ = QFileDialog.getSaveFileName(self, "导出饼状图", "pie_chart.png", "PNG (*.png)")
        if path:
            export_chart_png(self._pie_chart._figure, path)
            # Also export bar chart
            bar_path = path.replace(".png", "_bar.png")
            export_chart_png(self._bar_chart._figure, bar_path)
            QMessageBox.information(self, "导出成功", f"已保存到:\n{path}\n{bar_path}")

    def _export_csv(self):
        if not self._analyzer:
            QMessageBox.information(self, "提示", "请先扫描目录")
            return
        path, _ = QFileDialog.getSaveFileName(self, "导出CSV", "ranking.csv", "CSV (*.csv)")
        if path:
            excluded = self._filter_bar.get_excluded_categories()
            rows = self._analyzer.get_table_data(top_n=TOP_N_TABLE, exclude_categories=excluded)
            export_table_csv(rows, path)
            QMessageBox.information(self, "导出成功", f"已保存到:\n{path}")

    def _export_zip(self):
        if not self._analyzer:
            QMessageBox.information(self, "提示", "请先扫描目录")
            return
        path, _ = QFileDialog.getSaveFileName(self, "全部打包", "disk_analysis.zip", "ZIP (*.zip)")
        if path:
            excluded = self._filter_bar.get_excluded_categories()
            rows = self._analyzer.get_table_data(top_n=TOP_N_TABLE, exclude_categories=excluded)
            export_all_zip(
                self._pie_chart._figure,
                self._bar_chart._figure,
                rows,
                path,
            )
            QMessageBox.information(self, "导出成功", f"已保存到:\n{path}")

    # --- Drag and drop ---
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if os.path.isdir(path):
                self._set_directory(path)
            else:
                QMessageBox.warning(self, "提示", "请拖入文件夹，不是文件")

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        from config import format_size
        return format_size(size_bytes)
