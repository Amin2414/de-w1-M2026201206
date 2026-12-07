"""Task 5b - the same aggregation with DuckDB SQL."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import PeakRSS, data_path, normalize_id, rss_mb, write_json  # noqa: E402

SQL = """
SELECT
    category,
    store,
    SUM(TRY_CAST(replace(amount, ',', '.') AS DOUBLE)) AS total,
    COUNT(*) AS rows,
    COUNT(*) FILTER (WHERE TRY_CAST(amount AS DOUBLE) IS NULL) AS bad_rows
FROM read_csv('{csv}', header = true, all_varchar = true)
GROUP BY category, store
ORDER BY category, store
"""


def run(path: Path) -> dict:
    con = duckdb.connect()
    sql = SQL.format(csv=path.as_posix().replace("'", "''"))
    baseline = rss_mb()

    with PeakRSS() as rss:
        t0 = time.perf_counter()
        result = con.execute(sql).fetchall()
        elapsed = time.perf_counter() - t0

    totals = [
        {
            "category": category,
            "store": store,
            "total": float(total),
            "rows": int(rows),
        }
        for category, store, total, rows, _bad in result
    ]
    rows = sum(item["rows"] for item in totals)
    bad_rows = sum(int(row[4]) for row in result)
    con.close()

    return {
        "method": "duckdb-sql",
        "rows": rows,
        "seconds": round(elapsed, 3),
        "rss_baseline_mb": baseline,
        "rss_peak_mb": rss.peak_mb,
        "rss_delta_mb": round(rss.peak_mb - baseline, 2),
        "bad_rows": bad_rows,
        "bad_pct": round(100 * bad_rows / rows, 4) if rows else 0.0,
        "totals": totals,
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
    out = write_json("duckdb.json", payload)
    print(
        f"[duckdb] rows={payload['rows']:,} seconds={payload['seconds']} "
        f"rss_peak={payload['rss_peak_mb']} MB "
        f"bad_rows={payload['bad_rows']} -> {out}"
    )


if __name__ == "__main__":
    main()
