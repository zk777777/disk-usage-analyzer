from models.data_types import FileInfo, DirInfo, ScanResult
from core.analyzer import Analyzer


def _make_result() -> ScanResult:
    return ScanResult(
        files=[
            FileInfo("/a/v.mp4", "v.mp4", 5000, ".mp4"),
            FileInfo("/a/p.jpg", "p.jpg", 3000, ".jpg"),
            FileInfo("/a/s.py", "s.py", 1000, ".py"),
            FileInfo("/a/doc.pdf", "doc.pdf", 800, ".pdf"),
            FileInfo("/a/unknown.xyz", "unknown.xyz", 200, ".xyz"),
        ],
        dirs=[
            DirInfo("/a", "a", 4000, 5),
            DirInfo("/a/sub", "sub", 2000, 2),
        ],
        type_stats={".mp4": 5000, ".jpg": 3000, ".py": 1000, ".pdf": 800, ".xyz": 200},
        total_size=10000,
    )


def test_pie_data_no_filter():
    a = Analyzer(_make_result())
    pie = a.get_pie_data()
    labels = [p[0] for p in pie]
    assert ".mp4" in labels
    assert ".jpg" in labels


def test_pie_data_with_filter():
    a = Analyzer(_make_result())
    pie = a.get_pie_data(exclude_categories={"视频"})
    labels = [p[0] for p in pie]
    assert ".mp4" not in labels


def test_pie_data_merges_small_slices():
    sr = _make_result()
    sr.type_stats = {".mp4": 9900, ".xyz": 100}
    sr.total_size = 10000
    a = Analyzer(sr)
    pie = a.get_pie_data()
    labels = [p[0] for p in pie]
    assert "其他" in labels


def test_bar_data_dirs():
    a = Analyzer(_make_result())
    bar = a.get_bar_data(mode="dirs", top_n=5)
    assert len(bar) == 2
    assert bar[0][0] == "a"  # largest dir first


def test_bar_data_files():
    a = Analyzer(_make_result())
    bar = a.get_bar_data(mode="files", top_n=5)
    assert len(bar) == 5
    assert bar[0][0] == "v.mp4"


def test_table_data():
    a = Analyzer(_make_result())
    table = a.get_table_data(top_n=100)
    assert len(table) == 7  # 5 files + 2 dirs
    assert table[0]["name"] == "v.mp4"  # largest first


def test_table_data_with_filter():
    a = Analyzer(_make_result())
    table = a.get_table_data(top_n=100, exclude_categories={"视频"})
    names = [r["name"] for r in table]
    assert "v.mp4" not in names


def test_format_size_in_table():
    a = Analyzer(_make_result())
    table = a.get_table_data(top_n=1)
    assert "KB" in table[0]["size_str"] or "B" in table[0]["size_str"]
