"""Run the whole pipeline: three aggregation methods + format benchmark,
then verify that all three methods agree.

Usage:
    python src/run_all.py --id <ID>
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, data_path, normalize_id, read_json, write_json  # noqa: E402

STEPS = [
    ("aggregate_stream.py", "stream.json"),
    ("aggregate_pandas.py", "pandas.json"),
    ("aggregate_duckdb.py", "duckdb.json"),
    ("convert_formats.py", "formats.json"),
]


def totals_map(payload: dict) -> dict[tuple[str, str], float]:
    return {
        (item["category"], item["store"]): item["total"]
        for item in payload["totals"]
    }


def compare(stream: dict, pandas_payload: dict, duckdb_payload: dict) -> dict:
    maps = {
        "stream": totals_map(stream),
        "pandas": totals_map(pandas_payload),
        "duckdb": totals_map(duckdb_payload),
    }
    keys = [set(m) for m in maps.values()]
    same_keys = keys[0] == keys[1] == keys[2]

    diffs = []
    for key in keys[0]:
        values = [maps[name].get(key, 0.0) for name in maps]
        diffs.append(max(values) - min(values))

    max_abs = max(diffs) if diffs else 0.0
    max_rel = max(
        (
            abs(max(values) - min(values)) / max(abs(max(values)), 1e-12)
            for values in (
                [maps[name].get(key, 0.0) for name in maps] for key in keys[0]
            )
        ),
        default=0.0,
    )

    return {
        "same_keys": same_keys,
        "groups": len(keys[0]),
        "rows_match": stream["rows"] == pandas_payload["rows"] == duckdb_payload["rows"],
        "bad_rows_match": (
            stream["bad_rows"] == pandas_payload["bad_rows"] == duckdb_payload["bad_rows"]
        ),
        "max_abs_diff": max_abs,
        "max_rel_diff": max_rel,
        "identical_within_0.01": max_abs < 0.01,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--id", type=str, required=True, help="student ID (e.g. M2026201206)")
    args = ap.parse_args()

    path = data_path(normalize_id(args.id))
    if not path.exists():
        sys.exit(
            f"Data file not found: {path}\n"
            f"Create it first:  cd data && python ../gen_w1.py {args.id}"
        )

    for script, _ in STEPS:
        print(f"\n== {script} ==")
        subprocess.run(
            [sys.executable, str(ROOT / "src" / script), "--id", args.id],
            check=True,
            cwd=ROOT,
        )

    stream = read_json("stream.json")
    pandas_payload = read_json("pandas.json")
    duckdb_payload = read_json("duckdb.json")
    formats = read_json("formats.json")

    consistency = compare(stream, pandas_payload, duckdb_payload)
    methods = []
    for payload in (stream, pandas_payload, duckdb_payload):
        methods.append(
            {
                "method": payload["method"],
                "seconds": payload["seconds"],
                "rss_peak_mb": payload["rss_peak_mb"],
                "rss_delta_mb": payload["rss_delta_mb"],
                "tracemalloc_peak_mb": payload.get("tracemalloc_peak_mb"),
                "bad_rows": payload["bad_rows"],
                "grand_total": round(payload["grand_total"], 2),
            }
        )

    summary = {
        "sid": args.id,
        "rows": stream["rows"],
        "bad_rows": stream["bad_rows"],
        "bad_pct": stream["bad_pct"],
        "data_mb": stream.get("data_mb"),
        "methods": methods,
        "consistency": consistency,
        "formats": {
            "csv": formats["csv"],
            "formats": formats["formats"],
            "repeat": formats["repeat"],
        },
    }
    out = write_json("summary.json", summary)

    print("\n== consistency ==")
    for key, value in consistency.items():
        print(f"  {key}: {value}")
    print("\n== methods ==")
    for item in methods:
        print(
            f"  {item['method']:<22} {item['seconds']:>7} s  "
            f"rss_peak={item['rss_peak_mb']:>7} MB  total={item['grand_total']}"
        )
    print(f"\nSummary written to {out}")

    subprocess.run(
        [sys.executable, str(ROOT / "src" / "make_report.py"), "--id", args.id],
        check=True,
        cwd=ROOT,
    )


if __name__ == "__main__":
    main()
