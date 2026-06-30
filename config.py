FILE_TYPE_CATEGORIES: dict[str, list[str]] = {
    "视频": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
    "文档": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md"],
    "代码": [".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".go", ".rs", ".html", ".css"],
    "音频": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
    "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "其他": [],
}

# Reverse lookup: ext -> category name
_EXT_TO_CATEGORY: dict[str, str] = {}
for _cat, _exts in FILE_TYPE_CATEGORIES.items():
    for _ext in _exts:
        _EXT_TO_CATEGORY[_ext] = _cat

TOP_N_CHART = 15
TOP_N_TABLE = 100
BATCH_LOAD_SIZE = 1000


def get_category_for_ext(ext: str) -> str:
    """Return category name for a file extension, or '其他' if unknown."""
    return _EXT_TO_CATEGORY.get(ext.lower(), "其他")


def format_size(size_bytes: int) -> str:
    """Format byte count to human-readable string."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / 1024**2:.1f} MB"
    elif size_bytes < 1024 ** 4:
        return f"{size_bytes / 1024**3:.1f} GB"
    else:
        return f"{size_bytes / 1024**4:.1f} TB"
