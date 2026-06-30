import csv
import io
import zipfile
from matplotlib.figure import Figure


def export_chart_png(figure: Figure, path: str):
    """Save a Matplotlib figure as PNG."""
    figure.savefig(path, dpi=150, bbox_inches="tight")


def export_table_csv(rows: list[dict], path: str):
    """Save ranking table data as UTF-8 CSV."""
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["#", "名称", "大小", "占比", "类型"])
        for i, row in enumerate(rows, 1):
            writer.writerow([i, row["name"], row["size_str"], row["percent"], row["type"]])


def export_all_zip(
    pie_figure: Figure,
    bar_figure: Figure,
    table_rows: list[dict],
    path: str,
):
    """Export pie chart, bar chart, and table CSV into a ZIP file."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        # Pie chart
        buf = io.BytesIO()
        pie_figure.savefig(buf, format="png", dpi=150, bbox_inches="tight")
        buf.seek(0)
        zf.writestr("pie_chart.png", buf.read())

        # Bar chart
        buf = io.BytesIO()
        bar_figure.savefig(buf, format="png", dpi=150, bbox_inches="tight")
        buf.seek(0)
        zf.writestr("bar_chart.png", buf.read())

        # CSV
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["#", "名称", "大小", "占比", "类型"])
        for i, row in enumerate(table_rows, 1):
            writer.writerow([i, row["name"], row["size_str"], row["percent"], row["type"]])
        zf.writestr("ranking.csv", buf.getvalue())
