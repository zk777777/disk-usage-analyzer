# Disk Usage Analyzer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a desktop GUI tool that scans a directory and visualizes disk usage with pie charts, bar charts, and a ranking table.

**Architecture:** PySide6 GUI with Matplotlib charts embedded via FigureCanvasQTAgg. Scanner runs in a QThread to keep UI responsive. Data flows: scan → in-memory dataclasses → analyzer aggregates → charts/table render. System theme detected from Windows registry.

**Tech Stack:** Python 3.10+, PySide6>=6.5, matplotlib>=3.7

---

## File Structure

```
SCAN/
├── main.py                      # Entry point: theme detect, QApplication, show window
├── config.py                    # File type categories, constants (TOP_N, colors)
├── requirements.txt             # PySide6, matplotlib
├── README.md                    # Usage instructions
├── models/
│   ├── __init__.py
│   └── data_types.py            # FileInfo, DirInfo, ScanResult dataclasses
├── core/
│   ├── __init__.py
│   ├── scanner.py               # DirScanner: recursive walk, emits progress signals
│   ├── analyzer.py              # Analyzer: aggregate by type, top N files/dirs
│   └── exporter.py              # Export charts (PNG), table (CSV), all (ZIP)
├── ui/
│   ├── __init__.py
│   ├── theme.py                 # detect_system_theme(), apply_theme()
│   ├── main_window.py           # MainWindow: layout, wiring, scan orchestration
│   ├── chart_widgets.py         # PieChartWidget, BarChartWidget (Matplotlib canvases)
│   ├── table_widget.py          # RankTableWidget (QTableWidget with sorting)
│   └── filter_bar.py            # FilterBar: checkboxes for file type categories
└── tests/
    ├── __init__.py
    ├── test_scanner.py          # Unit tests for scanner
    ├── test_analyzer.py         # Unit tests for analyzer
    └── test_exporter.py         # Unit tests for exporter
```

---

### Task 1: Project Setup

**Files:**
- Create: `requirements.txt`
- Create: `README.md`
- Create: `models/__init__.py`
- Create: `core/__init__.py`
- Create: `ui/__init__.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: Create requirements.txt**

```
PySide6>=6.5
matplotlib>=3.7
pytest>=7.0
```

- [ ] **Step 2: Create README.md**

```markdown
# 磁盘空间分析工具

扫描目录，可视化展示磁盘占用。

## 功能

- 饼状图：按文件类型统计占比
- 柱状图：Top N 文件夹/文件大小排行
- 排行表格：详细排名数据
- 文件类型过滤
- 导出 PNG / CSV / ZIP
- 拖拽目录分析
- 跟随系统深浅色主题

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```
```

- [ ] **Step 3: Create package __init__.py files**

Create empty `__init__.py` in `models/`, `core/`, `ui/`, `tests/`.

- [ ] **Step 4: Install dependencies and verify**

```bash
pip install -r requirements.txt
python -c "import PySide6; import matplotlib; print('OK')"
```

Expected: `OK`

- [ ] **Step 5: Commit**

```bash
git add requirements.txt README.md models/__init__.py core/__init__.py ui/__init__.py tests/__init__.py
git commit -m "chore: project setup with requirements and package structure"
```

---

### Task 2: Data Models

**Files:**
- Create: `models/data_types.py`
- Create: `tests/test_data_types.py`

- [ ] **Step 1: Write tests for data types**

```python
# tests/test_data_types.py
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
python -m pytest tests/test_data_types.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'models.data_types'`

- [ ] **Step 3: Implement data types**

```python
# models/data_types.py
from dataclasses import dataclass, field


@dataclass
class FileInfo:
    path: str
    name: str
    size: int
    ext: str


@dataclass
class DirInfo:
    path: str
    name: str
    total_size: int
    file_count: int


@dataclass
class ScanResult:
    files: list[FileInfo] = field(default_factory=list)
    dirs: list[DirInfo] = field(default_factory=list)
    type_stats: dict[str, int] = field(default_factory=dict)
    skipped_count: int = 0
    total_size: int = 0
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_data_types.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add models/data_types.py tests/test_data_types.py
git commit -m "feat: add data models (FileInfo, DirInfo, ScanResult)"
```

---

### Task 3: Configuration

**Files:**
- Create: `config.py`
- Create: `tests/test_config.py`

- [ ] **Step 1: Write tests for config**

```python
# tests/test_config.py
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
python -m pytest tests/test_config.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'config'`

- [ ] **Step 3: Implement config**

```python
# config.py
FILE_TYPE_CATEGORIES: dict[str, list[str]] = {
    "视频": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
    "文档": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md"],
    "代码": [".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".go", ".rs", ".html", ".css"],
    "音频": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
    "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz"],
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_config.py -v
```

Expected: 8 passed

- [ ] **Step 5: Commit**

```bash
git add config.py tests/test_config.py
git commit -m "feat: add config with file type categories and size formatter"
```

---

### Task 4: Scanner Engine

**Files:**
- Create: `core/scanner.py`
- Create: `tests/test_scanner.py`

- [ ] **Step 1: Write tests for scanner**

```python
# tests/test_scanner.py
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
        f.write("print('hi')")  # 12 bytes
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
        assert result.total_size == 5 + 1024 + 12 + 512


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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
python -m pytest tests/test_scanner.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'core.scanner'`

- [ ] **Step 3: Implement scanner**

```python
# core/scanner.py
import os
from models.data_types import FileInfo, DirInfo, ScanResult


def scan_directory(root_path: str) -> ScanResult:
    """Recursively scan a directory and return structured results."""
    result = ScanResult()

    if not os.path.isdir(root_path):
        return result

    for dirpath, dirnames, filenames in os.walk(root_path, followlinks=False):
        # Skip symlinks in dirnames to prevent cycles
        dirnames[:] = [
            d for d in dirnames
            if not os.path.islink(os.path.join(dirpath, d))
        ]

        dir_total_size = 0
        dir_file_count = 0

        for fname in filenames:
            fpath = os.path.join(dirpath, fname)
            try:
                # Skip symlinks
                if os.path.islink(fpath):
                    continue
                size = os.path.getsize(fpath)
                _, ext = os.path.splitext(fname)
                ext = ext.lower()

                fi = FileInfo(path=fpath, name=fname, size=size, ext=ext)
                result.files.append(fi)
                result.type_stats[ext] = result.type_stats.get(ext, 0) + size
                result.total_size += size
                dir_total_size += size
                dir_file_count += 1
            except (PermissionError, OSError):
                result.skipped_count += 1

        # Record this directory
        if dirpath != root_path:
            di = DirInfo(
                path=dirpath,
                name=os.path.basename(dirpath),
                total_size=dir_total_size,
                file_count=dir_file_count,
            )
            result.dirs.append(di)
        else:
            # Root dir: also record as a dir entry
            di = DirInfo(
                path=dirpath,
                name=os.path.basename(dirpath) or dirpath,
                total_size=dir_total_size,
                file_count=dir_file_count,
            )
            result.dirs.append(di)

    # Sort dirs by total_size descending
    result.dirs.sort(key=lambda d: d.total_size, reverse=True)

    return result
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_scanner.py -v
```

Expected: 6 passed

- [ ] **Step 5: Commit**

```bash
git add core/scanner.py tests/test_scanner.py
git commit -m "feat: add directory scanner with recursive walk"
```

---

### Task 5: Analyzer

**Files:**
- Create: `core/analyzer.py`
- Create: `tests/test_analyzer.py`

- [ ] **Step 1: Write tests for analyzer**

```python
# tests/test_analyzer.py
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
            DirInfo("/a", "a", 10000, 5),
            DirInfo("/a/sub", "sub", 3000, 2),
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
python -m pytest tests/test_analyzer.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'core.analyzer'`

- [ ] **Step 3: Implement analyzer**

```python
# core/analyzer.py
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
            if size / total < 0.01:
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_analyzer.py -v
```

Expected: 8 passed

- [ ] **Step 5: Commit**

```bash
git add core/analyzer.py tests/test_analyzer.py
git commit -m "feat: add analyzer with pie/bar/table data aggregation"
```

---

### Task 6: Theme Detection

**Files:**
- Create: `ui/theme.py`
- Create: `tests/test_theme.py`

- [ ] **Step 1: Write tests for theme**

```python
# tests/test_theme.py
from ui.theme import detect_system_theme, LIGHT_THEME, DARK_THEME


def test_detect_theme_returns_string():
    theme = detect_system_theme()
    assert theme in ("light", "dark")


def test_light_theme_has_required_keys():
    for key in ["bg", "text", "table_bg", "header_bg", "accent", "chart_style"]:
        assert key in LIGHT_THEME


def test_dark_theme_has_required_keys():
    for key in ["bg", "text", "table_bg", "header_bg", "accent", "chart_style"]:
        assert key in DARK_THEME
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
python -m pytest tests/test_theme.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'ui.theme'`

- [ ] **Step 3: Implement theme**

```python
# ui/theme.py
import sys

LIGHT_THEME = {
    "bg": "#FFFFFF",
    "text": "#1A1A1A",
    "table_bg": "#F8F8F8",
    "header_bg": "#E8E8E8",
    "accent": "#0078D4",
    "chart_style": "default",
}

DARK_THEME = {
    "bg": "#1E1E1E",
    "text": "#E0E0E0",
    "table_bg": "#2D2D2D",
    "header_bg": "#3A3A3A",
    "accent": "#0078D4",
    "chart_style": "dark_background",
}


def detect_system_theme() -> str:
    """Detect Windows system theme. Returns 'light' or 'dark'."""
    if sys.platform != "win32":
        return "light"

    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        )
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return "light" if value == 1 else "dark"
    except (FileNotFoundError, OSError):
        return "light"


def get_theme_colors(theme: str) -> dict:
    """Return color dict for given theme name."""
    return LIGHT_THEME if theme == "light" else DARK_THEME
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_theme.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add ui/theme.py tests/test_theme.py
git commit -m "feat: add system theme detection and color definitions"
```

---

### Task 7: Pie Chart Widget

**Files:**
- Create: `ui/chart_widgets.py`

- [ ] **Step 1: Implement pie chart widget**

```python
# ui/chart_widgets.py
import matplotlib

matplotlib.use("QtAgg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from PySide6.QtWidgets import QWidget, QVBoxLayout
from config import format_size


class PieChartWidget(QWidget):
    """Pie chart showing file type distribution."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._figure = Figure(figsize=(5, 4), dpi=100)
        self._canvas = FigureCanvas(self._figure)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._canvas)

    def update_chart(self, data: list[tuple[str, int]], style: str = "default"):
        """Update pie chart with (label, size) pairs."""
        self._figure.clear()
        matplotlib.style.use(style)

        if not data:
            ax = self._figure.add_subplot(111)
            ax.text(0.5, 0.5, "无数据", ha="center", va="center", fontsize=14)
            ax.set_axis_off()
            self._canvas.draw()
            return

        ax = self._figure.add_subplot(111)
        labels = [d[0] for d in data]
        sizes = [d[1] for d in data]
        total = sum(sizes)

        def autopct(pct):
            val = int(pct * total / 100)
            return f"{pct:.1f}%\n({format_size(val)})"

        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=labels,
            autopct=autopct,
            startangle=90,
            colormap="tab10",
            textprops={"fontsize": 9},
        )
        for t in autotexts:
            t.set_fontsize(8)
        ax.set_title("文件类型占比", fontsize=14, pad=12)

        self._figure.tight_layout()
        self._canvas.draw()


class BarChartWidget(QWidget):
    """Horizontal bar chart showing top N items by size."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._figure = Figure(figsize=(5, 4), dpi=100)
        self._canvas = FigureCanvas(self._figure)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._canvas)

    def update_chart(
        self, data: list[tuple[str, int]], title: str = "大小排行", style: str = "default"
    ):
        """Update bar chart with (name, size) pairs."""
        self._figure.clear()
        matplotlib.style.use(style)

        if not data:
            ax = self._figure.add_subplot(111)
            ax.text(0.5, 0.5, "无数据", ha="center", va="center", fontsize=14)
            ax.set_axis_off()
            self._canvas.draw()
            return

        ax = self._figure.add_subplot(111)
        # Reverse so largest is at top
        names = [d[0] for d in reversed(data)]
        sizes = [d[1] for d in reversed(data)]

        bars = ax.barh(range(len(names)), sizes, colormap="tab10")
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names, fontsize=9)
        ax.set_xlabel("大小", fontsize=10)
        ax.set_title(title, fontsize=14, pad=12)

        # Add size labels on bars
        for bar, size in zip(bars, sizes):
            ax.text(
                bar.get_width() + max(sizes) * 0.01,
                bar.get_y() + bar.get_height() / 2,
                format_size(size),
                va="center",
                fontsize=8,
            )

        self._figure.tight_layout()
        self._canvas.draw()
```

- [ ] **Step 2: Verify import works**

```bash
python -c "from ui.chart_widgets import PieChartWidget, BarChartWidget; print('OK')"
```

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add ui/chart_widgets.py
git commit -m "feat: add pie chart and bar chart widgets"
```

---

### Task 8: Ranking Table Widget

**Files:**
- Create: `ui/table_widget.py`

- [ ] **Step 1: Implement ranking table**

```python
# ui/table_widget.py
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtCore import Qt


class RankTableWidget(QTableWidget):
    """Table showing ranked files/directories by size."""

    HEADERS = ["#", "名称", "大小", "占比", "类型"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setColumnCount(len(self.HEADERS))
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.setSortingEnabled(True)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.verticalHeader().setVisible(False)

    def update_data(self, rows: list[dict]):
        """Update table with list of dicts: name, size, size_str, percent, type."""
        self.setSortingEnabled(False)
        self.setRowCount(len(rows))
        for i, row in enumerate(rows):
            # Rank number
            rank_item = QTableWidgetItem()
            rank_item.setData(Qt.DisplayRole, i + 1)
            rank_item.setData(Qt.UserRole, i + 1)  # for sorting
            self.setItem(i, 0, rank_item)

            # Name
            name_item = QTableWidgetItem(row["name"])
            self.setItem(i, 1, name_item)

            # Size (store raw bytes for sorting)
            size_item = QTableWidgetItem()
            size_item.setData(Qt.DisplayRole, row["size_str"])
            size_item.setData(Qt.UserRole, row["size"])
            self.setItem(i, 2, size_item)

            # Percent
            pct_item = QTableWidgetItem(row["percent"])
            self.setItem(i, 3, pct_item)

            # Type
            type_item = QTableWidgetItem(row["type"])
            self.setItem(i, 4, type_item)

        self.setSortingEnabled(True)
```

- [ ] **Step 2: Verify import works**

```bash
python -c "from ui.table_widget import RankTableWidget; print('OK')"
```

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add ui/table_widget.py
git commit -m "feat: add ranking table widget"
```

---

### Task 9: Filter Bar

**Files:**
- Create: `ui/filter_bar.py`

- [ ] **Step 1: Implement filter bar**

```python
# ui/filter_bar.py
from PySide6.QtWidgets import QWidget, QHBoxLayout, QCheckBox, QLabel
from PySide6.QtCore import Signal
from config import FILE_TYPE_CATEGORIES


class FilterBar(QWidget):
    """Checkbox bar for filtering file type categories."""

    # Emitted when any checkbox changes; carries set of excluded categories
    filter_changed = Signal(set)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(4, 4, 4, 4)
        self._checkboxes: dict[str, QCheckBox] = {}

        label = QLabel("过滤:")
        self._layout.addWidget(label)

        for category in list(FILE_TYPE_CATEGORIES.keys()) + ["其他"]:
            cb = QCheckBox(category)
            cb.setChecked(True)
            cb.stateChanged.connect(self._on_change)
            self._checkboxes[category] = cb
            self._layout.addWidget(cb)

        self._layout.addStretch()

    def _on_change(self):
        excluded = set()
        for name, cb in self._checkboxes.items():
            if not cb.isChecked():
                excluded.add(name)
        self.filter_changed.emit(excluded)

    def get_excluded_categories(self) -> set[str]:
        """Return currently unchecked category names."""
        return {name for name, cb in self._checkboxes.items() if not cb.isChecked()}
```

- [ ] **Step 2: Verify import works**

```bash
python -c "from ui.filter_bar import FilterBar; print('OK')"
```

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add ui/filter_bar.py
git commit -m "feat: add filter bar with category checkboxes"
```

---

### Task 10: Exporter

**Files:**
- Create: `core/exporter.py`
- Create: `tests/test_exporter.py`

- [ ] **Step 1: Write tests for exporter**

```python
# tests/test_exporter.py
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
        with open(path, encoding="utf-8") as f:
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
python -m pytest tests/test_exporter.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'core.exporter'`

- [ ] **Step 3: Implement exporter**

```python
# core/exporter.py
import csv
import os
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
        import io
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
        import csv
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["#", "名称", "大小", "占比", "类型"])
        for i, row in enumerate(table_rows, 1):
            writer.writerow([i, row["name"], row["size_str"], row["percent"], row["type"]])
        zf.writestr("ranking.csv", buf.getvalue())
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
python -m pytest tests/test_exporter.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add core/exporter.py tests/test_exporter.py
git commit -m "feat: add exporter for PNG, CSV, and ZIP"
```

---

### Task 11: Main Window

**Files:**
- Create: `ui/main_window.py`

- [ ] **Step 1: Implement main window**

```python
# ui/main_window.py
import os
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
from config import TOP_N_CHART, TOP_N_TABLE


class ScanWorker(QThread):
    """Background thread for directory scanning."""
    progress = Signal(int, int)  # file_count, total_size
    finished = Signal(object)    # ScanResult
    error = Signal(str)

    def __init__(self, path: str):
        super().__init__()
        self._path = path

    def run(self):
        try:
            result = scan_directory(self._path)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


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

    def _on_scan_finished(self, result: ScanResult):
        self._progress_bar.setVisible(False)
        self._cancel_btn.setVisible(False)
        self._scan_btn.setEnabled(True)

        if not result.files:
            self._status_label.setText("该目录为空，无数据可展示")
            return

        skipped_msg = f"（跳过了 {result.skipped_count} 个无权限项）" if result.skipped_count else ""
        self._status_label.setText(
            f"扫描完成：{len(result.files)} 个文件，总大小 {self._format_size(result.total_size)} {skipped_msg}"
        )

        self._scan_result = result
        self._analyzer = Analyzer(result)
        self._refresh_views()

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
```

- [ ] **Step 2: Verify import works**

```bash
python -c "from ui.main_window import MainWindow; print('OK')"
```

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add ui/main_window.py
git commit -m "feat: add main window with layout, scan, and export wiring"
```

---

### Task 12: Entry Point

**Files:**
- Create: `main.py`

- [ ] **Step 1: Implement main.py**

```python
# main.py
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from ui.main_window import MainWindow
from ui.theme import detect_system_theme


def main():
    # High DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)

    # Set application-wide font
    from PySide6.QtGui import QFont
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Verify the app launches**

```bash
python main.py
```

Expected: Window appears. Close it manually.

- [ ] **Step 3: Commit**

```bash
git add main.py
git commit -m "feat: add entry point with DPI support and font config"
```

---

### Task 13: Integration Smoke Test

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write integration test**

```python
# tests/test_integration.py
"""Integration test: scan → analyze → export pipeline (no GUI)."""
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
        assert len(table_data) == 3

        # Filter
        filtered = analyzer.get_pie_data(exclude_categories={"视频"})
        labels = [p[0] for p in filtered]
        assert ".mp4" not in labels

        # Export CSV
        csv_path = os.path.join(tmp, "out.csv")
        export_table_csv(table_data, csv_path)
        assert os.path.exists(csv_path)
```

- [ ] **Step 2: Run all tests**

```bash
python -m pytest tests/ -v
```

Expected: All tests pass

- [ ] **Step 3: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add integration smoke test for scan-analyze-export pipeline"
```

---

### Task 14: Final Verification

- [ ] **Step 1: Run the full application**

```bash
python main.py
```

Manually verify:
1. Window appears with correct layout
2. Click "浏览..." → select a directory → path shows in label
3. Click "开始分析" → progress bar and cancel button appear → charts and table populate
4. Click "取消" during scan → scan stops, partial results preserved
5. Toggle filter checkboxes → charts and table update
6. Switch bar chart dropdown → bar chart updates
7. Click "导出图片" → PNG files saved
8. Click "导出CSV" → CSV file saved
9. Click "全部打包" → ZIP file saved
10. Drag a folder onto the window → path updates

- [ ] **Step 2: Run all tests one final time**

```bash
python -m pytest tests/ -v
```

Expected: All tests pass

- [ ] **Step 3: Final commit**

```bash
git add -A
git commit -m "chore: final verification complete"
```
