from models.data_types import FileInfo, DirInfo, ScanResult


def test_file_info_creation():
    f = FileInfo(path="/a/b.txt", name="b.txt", size=1024, ext=".txt")
    assert f.path == "/a/b.txt"
    assert f.name == "b.txt"
    assert f.size == 1024
    assert f.ext == ".txt"


def test_dir_info_creation():
    d = DirInfo(path="/a/b", name="b", total_size=2048, file_count=5)
    assert d.path == "/a/b"
    assert d.total_size == 2048
    assert d.file_count == 5


def test_scan_result_defaults():
    sr = ScanResult()
    assert sr.files == []
    assert sr.dirs == []
    assert sr.type_stats == {}
    assert sr.skipped_count == 0
    assert sr.total_size == 0
