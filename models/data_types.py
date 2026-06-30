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
