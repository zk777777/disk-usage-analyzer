from config import FILE_TYPE_CATEGORIES, get_category_for_ext, format_size


def test_categories_exist():
    assert "视频" in FILE_TYPE_CATEGORIES
    assert "图片" in FILE_TYPE_CATEGORIES
    assert "文档" in FILE_TYPE_CATEGORIES
    assert "代码" in FILE_TYPE_CATEGORIES
    assert "音频" in FILE_TYPE_CATEGORIES
    assert "压缩包" in FILE_TYPE_CATEGORIES
    assert "其他" in FILE_TYPE_CATEGORIES


def test_get_category_for_known_ext():
    assert get_category_for_ext(".mp4") == "视频"
    assert get_category_for_ext(".jpg") == "图片"
    assert get_category_for_ext(".py") == "代码"


def test_get_category_for_unknown_ext():
    assert get_category_for_ext(".xyz") == "其他"


def test_format_size_bytes():
    assert format_size(500) == "500 B"


def test_format_size_kb():
    assert format_size(1536) == "1.5 KB"


def test_format_size_mb():
    assert format_size(1572864) == "1.5 MB"


def test_format_size_gb():
    assert format_size(1610612736) == "1.5 GB"


def test_format_size_tb():
    assert format_size(1649267441664) == "1.5 TB"
