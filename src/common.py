"""Shared helpers: paths, timing, memory sampling and JSON results."""
from __future__ import annotations

import json
import os
import statistics
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"


def normalize_id(raw: str) -> int:
    """The generator needs an int; a student ID may look like ``M2026201206``."""
    digits = "".join(ch for ch in str(raw) if ch.isdigit())
    if not digits:
        raise ValueError(f"No digits in student ID: {raw!r}")
    return int(digits)


def data_path(sid: int) -> Path:
    return DATA_DIR / f"sales_{sid}.csv"


def to_mb(num_bytes: float) -> float:
    return round(num_bytes / (1024 * 1024), 2)


def mean_time(fn, repeat: int = 3):
    """Run ``fn`` ``repeat`` times; return (stats, last_result)."""
    samples = []
    result = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = fn()
        samples.append(time.perf_counter() - t0)
    stats = {
        "mean_s": round(statistics.mean(samples), 3),
        "min_s": round(min(samples), 3),
        "samples_s": [round(s, 3) for s in samples],
    }
    return stats, result


def write_json(name: str, payload) -> Path:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / name
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def read_json(name: str):
    return json.loads((RESULTS_DIR / name).read_text(encoding="utf-8"))


def rss_mb() -> float:
    import psutil

    return to_mb(psutil.Process(os.getpid()).memory_info().rss)


class PeakRSS:
    """Sample process RSS in a background thread and keep the maximum."""

    def __init__(self, interval: float = 0.02):
        self.interval = interval
        self.peak = 0
        self._stop = threading.Event()
        self._thread = None

    def _sample(self):
        import psutil

        proc = psutil.Process(os.getpid())
        while not self._stop.is_set():
            try:
                self.peak = max(self.peak, proc.memory_info().rss)
            except psutil.Error:
                pass
            self._stop.wait(self.interval)

    def __enter__(self):
        self._thread = threading.Thread(target=self._sample, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        if self._thread:
            self._thread.join()

    @property
    def peak_mb(self) -> float:
        return to_mb(self.peak)
