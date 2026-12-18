"""System information and hardware diagnostics helpers."""

from __future__ import annotations

import platform
import time
from typing import Any

import psutil


_START_TIME = time.time()


def get_cpu_usage() -> float:
    """Return current system CPU usage percentage."""
    try:
        return float(psutil.cpu_percent(interval=None))
    except Exception:
        return 0.0


def get_memory_usage_mb() -> float:
    """Return current process RSS memory usage in MB."""
    try:
        proc = psutil.Process()
        return round(proc.memory_info().rss / (1024 * 1024), 1)
    except Exception:
        return 0.0


def get_uptime_seconds() -> int:
    """Return application uptime in seconds."""
    return int(time.time() - _START_TIME)


def format_uptime(seconds: int) -> str:
    """Format seconds into HH:MM:SS."""
    hrs, rem = divmod(max(0, seconds), 3600)
    mins, secs = divmod(rem, 60)
    return f"{hrs:02d}:{mins:02d}:{secs:02d}"


def get_system_summary() -> dict[str, Any]:
    """Return basic Windows system information."""
    return {
        "os": f"{platform.system()} {platform.release()}",
        "version": platform.version(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "cpu_count": psutil.cpu_count(logical=True) or 1,
    }
