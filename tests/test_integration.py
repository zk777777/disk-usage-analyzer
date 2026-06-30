# tests/test_integration.py
"""Integration test: scan -> analyze -> export pipeline (no GUI)."""
import os
import tempfile
from core.scanner import scan_directory
from core.analyzer import Analyzer
from core.exporter import export_table_csv
from matplotlib.figure import Figure


def test_full_pipeline():
    """End-to-end: create files, scan, analyze, export CSV."""
    with tempfile.TemporaryDirectory() as tmp:
        # Create test files
        with open(os.path.join(tmp, "video.mp4"), "wb") as f:
            f.write(b"\x00" * 5000)
        with open(os.path.join(tmp, "photo.jpg"), "wb") as f:
            f.write(b"\x00" * 3000)
        with open(os.path.join(tmp, "script.py"), "w") as f:
            f.write("print('hello')")

        # Scan
        result = scan_directory(tmp)
        assert len(result.files) == 3

        # Analyze
        analyzer = Analyzer(result)
        pie_data = analyzer.get_pie_data()
        assert len(pie_data) > 0

        bar_data = analyzer.get_bar_data(mode="files")
        assert len(bar_data) == 3

        table_data = analyzer.get_table_data()
        assert len(table_data) >= 3  # includes dirs + files

        # Filter
        filtered = analyzer.get_pie_data(exclude_categories={"视频"})
        labels = [p[0] for p in filtered]
        assert ".mp4" not in labels

        # Export CSV
        csv_path = os.path.join(tmp, "out.csv")
        export_table_csv(table_data, csv_path)
        assert os.path.exists(csv_path)
