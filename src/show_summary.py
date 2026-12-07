"""Print a compact summary of results/summary.json (used by screenshot 05)."""
from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    data = json.loads(Path("results/summary.json").read_text(encoding="utf-8"))
    print(
        f"ID: {data['sid']}   rows: {data['rows']:,}   "
        f"bad_rows: {data['bad_rows']:,} ({data['bad_pct']}%)   "
        f"data: {data['data_mb']} MB"
    )
    print()
    print(f"{'method':<22}{'seconds':>9}{'rss_peak_MB':>13}{'tracemalloc':>13}{'total':>17}")
    print("-" * 76)
    for item in data["methods"]:
        traced = item["tracemalloc_peak_mb"]
        traced_text = f"{traced:.2f}" if traced is not None else "-"
        print(
            f"{item['method']:<22}{item['seconds']:>9.3f}"
            f"{item['rss_peak_mb']:>13.2f}{traced_text:>13}"
            f"{item['grand_total']:>17,.2f}"
        )
    print()
    consistency = data["consistency"]
    print("consistency:")
    for key in (
        "same_keys",
        "groups",
        "rows_match",
        "bad_rows_match",
        "max_abs_diff",
        "max_rel_diff",
        "identical_within_0.01",
    ):
        print(f"  {key:<22} {consistency[key]}")


if __name__ == "__main__":
    main()
