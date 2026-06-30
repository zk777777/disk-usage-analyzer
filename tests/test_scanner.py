import os
import tempfile
from core.scanner import scan_directory
from models.data_types import ScanResult


def _create_test_tree(base: str):
    """Create a temp directory tree for testing."""
    os.makedirs(os.path.join(base, "sub1"))
    os.makedirs(os.path.join(base, "sub2"))
    with open(os.path.join(base, "a.txt"), "w") as f:
        f.write("hello")  # 5 bytes
    with open(os.path.join(base, "b.mp4"), "wb") as f:
        f.write(b"\x00" * 1024)  # 1024 bytes
    with open(os.path.join(base, "sub1", "c.py"), "w") as f:
        f.write("print('hi')")  # 11 bytes
    with open(os.path.join(base, "sub2", "d.jpg"), "wb") as f:
        f.write(b"\x00" * 512)  # 512 bytes


def test_scan_directory_finds_all_files():
    with tempfile.TemporaryDirectory() as tmp:
        _create_test_tree(tmp)
        result = scan_directory(tmp)
        assert isinstance(result, ScanResult)
        assert len(result.files) == 4


def test_scan_directory_calculates_total_size():
    with tempfile.TemporaryDirectory() as tmp:
        _create_test_tree(tmp)
        result = scan_directory(tmp)
        assert result.total_size == 5 + 1024 + 11 + 512


def test_scan_directory_populates_type_stats():
    with tempfile.TemporaryDirectory() as tmp:
        _create_test_tree(tmp)
        result = scan_directory(tmp)
        assert ".txt" in result.type_stats
        assert ".mp4" in result.type_stats
        assert result.type_stats[".mp4"] == 1024


def test_scan_directory_populates_dirs():
    with tempfile.TemporaryDirectory() as tmp:
        _create_test_tree(tmp)
        result = scan_directory(tmp)
        dir_names = {d.name for d in result.dirs}
        assert "sub1" in dir_names
        assert "sub2" in dir_names


def test_scan_empty_directory():
    with tempfile.TemporaryDirectory() as tmp:
        result = scan_directory(tmp)
        assert len(result.files) == 0
        assert result.total_size == 0


def test_scan_nonexistent_path():
    result = scan_directory("/nonexistent/path/that/does/not/exist")
    assert len(result.files) == 0
    assert result.skipped_count == 0
