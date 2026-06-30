import os
import csv
import tempfile
import zipfile
from matplotlib.figure import Figure
from core.exporter import export_chart_png, export_table_csv, export_all_zip


def _make_figure():
    fig = Figure()
    ax = fig.add_subplot(111)
    ax.plot([1, 2, 3])
    return fig


def test_export_chart_png():
    fig = _make_figure()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "chart.png")
        export_chart_png(fig, path)
        assert os.path.exists(path)
        assert os.path.getsize(path) > 0


def test_export_table_csv():
    rows = [
        {"name": "a.txt", "size": 100, "size_str": "100 B", "percent": "50%", "type": ".txt"},
        {"name": "b.mp4", "size": 100, "size_str": "100 B", "percent": "50%", "type": ".mp4"},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "table.csv")
        export_table_csv(rows, path)
        assert os.path.exists(path)
        with open(path, encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            lines = list(reader)
        assert len(lines) == 3  # header + 2 rows
        assert lines[0] == ["#", "名称", "大小", "占比", "类型"]


def test_export_all_zip():
    fig = _make_figure()
    rows = [{"name": "a.txt", "size": 100, "size_str": "100 B", "percent": "50%", "type": ".txt"}]
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "export.zip")
        export_all_zip(fig, fig, rows, path)
        assert os.path.exists(path)
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
        assert "pie_chart.png" in names
        assert "bar_chart.png" in names
        assert "ranking.csv" in names
