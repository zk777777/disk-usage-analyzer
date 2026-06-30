import os
from typing import Callable, Optional
from models.data_types import FileInfo, DirInfo, ScanResult


def scan_directory(
    root_path: str,
    progress_cb: Optional[Callable[[int, int, str], None]] = None,
) -> ScanResult:
    """Recursively scan a directory and return structured results.

    Args:
        root_path: Directory to scan.
        progress_cb: Optional callback(file_count, total_size, current_path).
                     Called periodically to report scanning progress.
    """
    result = ScanResult()

    if not os.path.isdir(root_path):
        return result

    report_interval = 50  # Report every 50 files to avoid flooding UI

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

                # Progress callback (every N files)
                if progress_cb and len(result.files) % report_interval == 0:
                    progress_cb(len(result.files), result.total_size, fpath)

            except (PermissionError, OSError):
                result.skipped_count += 1

        # Record this directory
        di = DirInfo(
            path=dirpath,
            name=os.path.basename(dirpath) or dirpath,
            total_size=dir_total_size,
            file_count=dir_file_count,
        )
        result.dirs.append(di)

    # Final progress callback
    if progress_cb:
        progress_cb(len(result.files), result.total_size, "扫描完成")

    # Sort dirs by total_size descending
    result.dirs.sort(key=lambda d: d.total_size, reverse=True)

    return result
