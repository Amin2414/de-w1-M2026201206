"""Task 3 - streaming aggregation with a plain Python generator (no pandas).

Reads the CSV row by row, fixes amounts that use a comma as the decimal
separator, aggregates amount by category x store and measures memory with
tracemalloc (plus peak RSS for cross-method comparison).
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import PeakRSS, data_path, normalize_id, rss_mb, write_json  # noqa: E402

EXPECTED_HEADER = ["id", "category", "store", "amount", "sold_at"]


def iter_sales(path: Path):
    """Yield one CSV row at a time; the file is never fully loaded."""
    with open(path, encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        if header != EXPECTED_HEADER:
            raise ValueError(f"Unexpected header: {header!r}")
        for row in reader:
            yield row


def parse_amount(raw: str) -> tuple[float, bool]:
    """Return (value, clean). A few rows use a comma decimal separator."""
    try:
        return float(raw), True
    except ValueError:
        return float(raw.replace(",", ".")), False


def run(path: Path) -> dict:
    totals: dict[tuple[str, str], float] = defaultdict(float)
    counts: dict[tuple[str, str], int] = defaultdict(int)
    bad_rows = 0
    bad_total = 0.0
    bad_examples: list[dict] = []
    rows = 0

    baseline = rss_mb()
    tracemalloc.start()
    with PeakRSS() as rss:
        t0 = time.perf_counter()
        for row in iter_sales(path):
            rows += 1
            category, store, raw_amount = row[1], row[2], row[3]
            value, clean = parse_amount(raw_amount)
            if not clean:
                bad_rows += 1
                bad_total += value
                if len(bad_examples) < 5:
                    bad_examples.append({"id": row[0], "raw_amount": raw_amount})
            totals[(category, store)] += value
            counts[(category, store)] += 1
        elapsed = time.perf_counter() - t0
        _, traced_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "method": "pure-python-stream",
        "rows": rows,
        "seconds": round(elapsed, 3),
        "tracemalloc_peak_mb": round(traced_peak / (1024 * 1024), 2),
        "rss_baseline_mb": baseline,
        "rss_peak_mb": rss.peak_mb,
        "rss_delta_mb": round(rss.peak_mb - baseline, 2),
        "bad_rows": bad_rows,
        "bad_total": bad_total,
        "bad_pct": round(100 * bad_rows / rows, 4) if rows else 0.0,
        "bad_reason": (
            "amount uses ',' as the decimal separator (e.g. '12,34'); "
            "float() raises ValueError, fixed with str.replace(',', '.')"
        ),
        "bad_examples": bad_examples,
        "totals": [
            {
                "category": category,
                "store": store,
                "total": total,
                "rows": counts[(category, store)],
            }
            for (category, store), total in sorted(totals.items())
        ],
        "grand_total": sum(totals.values()),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--id", type=str, required=True, help="student ID (e.g. M2026201206)")
    args = ap.parse_args()
    path = data_path(normalize_id(args.id))
    if not path.exists():
        sys.exit(f"Data file not found: {path}")

    payload = run(path)
    payload["sid"] = args.id
    payload["data_file"] = path.name
    payload["data_mb"] = round(path.stat().st_size / (1024 * 1024), 2)
    out = write_json("stream.json", payload)
    print(
        f"[stream] rows={payload['rows']:,} seconds={payload['seconds']} "
        f"tracemalloc_peak={payload['tracemalloc_peak_mb']} MB "
        f"bad_rows={payload['bad_rows']} -> {out}"
    )


if __name__ == "__main__":
    main()
