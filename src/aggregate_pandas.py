"""Task 5a - the same aggregation with pandas in chunks."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import PeakRSS, data_path, normalize_id, rss_mb, write_json  # noqa: E402

CHUNK_SIZE = 200_000
DTYPES = {
    "category": "string",
    "store": "string",
    "amount": "string",
    "sold_at": "string",
}


def run(path: Path) -> dict:
    agg = None
    rows = 0
    bad_rows = 0
    baseline = rss_mb()

    with PeakRSS() as rss:
        t0 = time.perf_counter()
        for chunk in pd.read_csv(
            path,
            chunksize=CHUNK_SIZE,
            dtype=DTYPES,
            keep_default_na=False,
        ):
            rows += len(chunk)
            # Count rows that float() cannot parse as-is (comma decimals).
            raw_numeric = pd.to_numeric(chunk["amount"], errors="coerce")
            bad_rows += int(raw_numeric.isna().sum())
            numeric = pd.to_numeric(
                chunk["amount"].str.replace(",", ".", regex=False),
                errors="coerce",
            )
            chunk = chunk.assign(amount_value=numeric)
            part = chunk.groupby(["category", "store"], observed=True)["amount_value"].sum()
            agg = part if agg is None else agg.add(part, fill_value=0)
        elapsed = time.perf_counter() - t0

    totals = [
        {
            "category": str(category),
            "store": str(store),
            "total": float(total),
            "rows": 0,  # filled from the counting pass below
        }
        for (category, store), total in agg.items()
    ]

    # A second cheap pass for per-group row counts (kept out of the timed block).
    counts = {}
    for chunk in pd.read_csv(
        path,
        chunksize=CHUNK_SIZE,
        usecols=["category", "store"],
        dtype={"category": "string", "store": "string"},
        keep_default_na=False,
    ):
        part = chunk.groupby(["category", "store"], observed=True).size()
        for key, value in part.items():
            counts[key] = counts.get(key, 0) + int(value)

    for item in totals:
        item["rows"] = counts.get((item["category"], item["store"]), 0)

    return {
        "method": "pandas-chunksize",
        "chunk_size": CHUNK_SIZE,
        "rows": rows,
        "seconds": round(elapsed, 3),
        "rss_baseline_mb": baseline,
        "rss_peak_mb": rss.peak_mb,
        "rss_delta_mb": round(rss.peak_mb - baseline, 2),
        "bad_rows": bad_rows,
        "bad_pct": round(100 * bad_rows / rows, 4) if rows else 0.0,
        "totals": sorted(totals, key=lambda item: (item["category"], item["store"])),
        "grand_total": sum(item["total"] for item in totals),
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
    out = write_json("pandas.json", payload)
    print(
        f"[pandas] rows={payload['rows']:,} seconds={payload['seconds']} "
        f"rss_peak={payload['rss_peak_mb']} MB "
        f"bad_rows={payload['bad_rows']} -> {out}"
    )


if __name__ == "__main__":
    main()
