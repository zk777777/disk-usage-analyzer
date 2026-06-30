from models.data_types import ScanResult
from config import get_category_for_ext, format_size


class Analyzer:
    """Aggregates ScanResult data for visualization."""

    def __init__(self, result: ScanResult):
        self._result = result

    def get_pie_data(
        self, exclude_categories: set[str] | None = None
    ) -> list[tuple[str, int]]:
        """Return list of (label, size) for pie chart.
        Small slices (<1%) merged into '其他'.
        """
        exclude = exclude_categories or set()
        stats: dict[str, int] = {}
        for ext, size in self._result.type_stats.items():
            cat = get_category_for_ext(ext)
            if cat in exclude:
                continue
            stats[ext] = stats.get(ext, 0) + size

        total = sum(stats.values())
        if total == 0:
            return []

        items = sorted(stats.items(), key=lambda x: x[1], reverse=True)
        result = []
        other_size = 0
        for ext, size in items:
            if size / total <= 0.01:
                other_size += size
            else:
                result.append((ext, size))
        if other_size > 0:
            result.append(("其他", other_size))
        return result

    def get_bar_data(
        self, mode: str = "dirs", top_n: int = 15, exclude_categories: set[str] | None = None
    ) -> list[tuple[str, int]]:
        """Return list of (name, size) for bar chart."""
        exclude = exclude_categories or set()
        if mode == "dirs":
            items = [(d.name, d.total_size) for d in self._result.dirs]
        else:
            items = []
            for f in self._result.files:
                cat = get_category_for_ext(f.ext)
                if cat in exclude:
                    continue
                items.append((f.name, f.size))
        items.sort(key=lambda x: x[1], reverse=True)
        return items[:top_n]

    def get_table_data(
        self, top_n: int = 100, exclude_categories: set[str] | None = None
    ) -> list[dict]:
        """Return list of dicts for ranking table."""
        exclude = exclude_categories or set()
        total = self._result.total_size
        rows = []

        for d in self._result.dirs:
            rows.append({
                "name": d.name,
                "size": d.total_size,
                "size_str": format_size(d.total_size),
                "percent": f"{d.total_size / total * 100:.1f}%" if total > 0 else "0%",
                "type": "文件夹",
                "path": d.path,
            })

        for f in self._result.files:
            cat = get_category_for_ext(f.ext)
            if cat in exclude:
                continue
            rows.append({
                "name": f.name,
                "size": f.size,
                "size_str": format_size(f.size),
                "percent": f"{f.size / total * 100:.1f}%" if total > 0 else "0%",
                "type": f.ext or "(无扩展名)",
                "path": f.path,
            })

        rows.sort(key=lambda r: r["size"], reverse=True)
        return rows[:top_n]
