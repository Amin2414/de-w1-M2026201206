"""Task 4 - convert the CSV to JSON Lines and Parquet (snappy / zstd)
and benchmark file size, write time, full-read time and amount-only-read time.

Every duration is the mean of three runs on this machine.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import data_path, mean_time, normalize_id, to_mb, write_json  # noqa: E402

REPEAT = 3
HEADER = ["id", "category", "store", "amount", "sold_at"]


# --------------------------------------------------------------------------- #
# JSON Lines
# --------------------------------------------------------------------------- #
def write_jsonl(csv_path: Path, out_path: Path) -> int:
    written = 0
    with (
        open(csv_path, encoding="utf-8", newline="") as fin,
        open(out_path, "w", encoding="utf-8", newline="\n") as fout,
    ):
        reader = csv.reader(fin)
        next(reader)  # header
        for row in reader:
            record = {
                "id": int(row[0]),
                "category": row[1],
                "store": row[2],
                "amount": float(row[3].replace(",", ".")),
                "sold_at": row[4],
            }
            fout.write(json.dumps(record, ensure_ascii=False) + "\n")
            written += 1
    return written


def read_jsonl_full(path: Path) -> int:
    """Decode every field of every record."""
    count = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            record = json.loads(line)
            _ = (record["id"], record["category"], record["store"], record["sold_at"])
            count += 1
    return count


def read_jsonl_amount(path: Path) -> float:
    """Only the amount value is consumed (json still parses the whole line)."""
    total = 0.0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            total += json.loads(line)["amount"]
    return total


# --------------------------------------------------------------------------- #
# Parquet
# --------------------------------------------------------------------------- #
def load_table(csv_path: Path) -> pa.Table:
    """Read the CSV with amount as text, fix comma decimals, cast to double."""
    table = pacsv.read_csv(
        csv_path,
        convert_options=pacsv.ConvertOptions(
            column_types={"amount": pa.string()},
        ),
    )
    fixed = pc.replace_substring(table.column("amount"), pattern=",", replacement=".")
    amount = pc.cast(fixed, pa.float64())
    index = table.schema.get_field_index("amount")
    return table.set_column(index, "amount", amount)


def _jsonable(value):
    """Parquet statistics may be dates/bytes; JSON only needs a readable form."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    return str(value)


def parquet_metadata(path: Path) -> dict:
    meta = pq.ParquetFile(path).metadata
    columns = {}
    if meta.num_row_groups:
        group = meta.row_group(0)
        for i in range(group.num_columns):
            column = group.column(i)
            stats = column.statistics
            has_stats = stats is not None and stats.has_min_max
            columns[column.path_in_schema] = {
                "compression": column.compression,
                "min": _jsonable(stats.min) if has_stats else None,
                "max": _jsonable(stats.max) if has_stats else None,
            }
    return {
        "num_row_groups": meta.num_row_groups,
        "num_rows": meta.num_rows,
        "created_by": meta.created_by,
        "columns": columns,
    }


# --------------------------------------------------------------------------- #
# Benchmark
# --------------------------------------------------------------------------- #
def csv_amount_sum(path: Path) -> float:
    opts = pacsv.ConvertOptions(
        include_columns=["amount"],
        column_types={"amount": pa.string()},
    )
    table = pacsv.read_csv(path, convert_options=opts)
    fixed = pc.replace_substring(table.column("amount"), pattern=",", replacement=".")
    return float(pc.sum(pc.cast(fixed, pa.float64())).as_py())


def run(path: Path) -> dict:
    jsonl_path = path.with_suffix(".jsonl")
    snappy_path = path.with_name(path.stem + "_snappy.parquet")
    zstd_path = path.with_name(path.stem + "_zstd.parquet")

    table = load_table(path)
    rows = table.num_rows

    # CSV baseline (read-only; it is the input format).
    csv_full, _ = mean_time(lambda: pacsv.read_csv(path).num_rows, REPEAT)
    csv_amount, _ = mean_time(lambda: csv_amount_sum(path), REPEAT)
    csv_entry = {
        "format": "csv",
        "file_mb": to_mb(path.stat().st_size),
        "write": None,
        "read_full": csv_full,
        "read_amount": csv_amount,
        "note": "input format; column pruning is not possible without parsing",
    }

    # JSON Lines
    jsonl_write, _ = mean_time(lambda: write_jsonl(path, jsonl_path), REPEAT)
    jsonl_full, _ = mean_time(lambda: read_jsonl_full(jsonl_path), REPEAT)
    jsonl_amount, _ = mean_time(lambda: read_jsonl_amount(jsonl_path), REPEAT)
    jsonl_entry = {
        "format": "jsonl",
        "file_mb": to_mb(jsonl_path.stat().st_size),
        "write": jsonl_write,
        "read_full": jsonl_full,
        "read_amount": jsonl_amount,
        "note": "line-oriented; every field is parsed even when only amount is needed",
    }

    # Parquet snappy
    snappy_write, _ = mean_time(
        lambda: pq.write_table(table, snappy_path, compression="snappy"), REPEAT
    )
    snappy_full, _ = mean_time(lambda: pq.read_table(snappy_path).num_rows, REPEAT)
    snappy_amount, _ = mean_time(
        lambda: pq.read_table(snappy_path, columns=["amount"]).num_rows, REPEAT
    )
    snappy_entry = {
        "format": "parquet-snappy",
        "file_mb": to_mb(snappy_path.stat().st_size),
        "write": snappy_write,
        "read_full": snappy_full,
        "read_amount": snappy_amount,
        "note": "columnar; only the amount column is read for the amount query",
        "metadata": parquet_metadata(snappy_path),
    }

    # Parquet zstd
    zstd_write, _ = mean_time(
        lambda: pq.write_table(table, zstd_path, compression="zstd"), REPEAT
    )
    zstd_full, _ = mean_time(lambda: pq.read_table(zstd_path).num_rows, REPEAT)
    zstd_amount, _ = mean_time(
        lambda: pq.read_table(zstd_path, columns=["amount"]).num_rows, REPEAT
    )
    zstd_entry = {
        "format": "parquet-zstd",
        "file_mb": to_mb(zstd_path.stat().st_size),
        "write": zstd_write,
        "read_full": zstd_full,
        "read_amount": zstd_amount,
        "note": "columnar; only the amount column is read for the amount query",
        "metadata": parquet_metadata(zstd_path),
    }

    return {
        "rows": rows,
        "repeat": REPEAT,
        "csv": csv_entry,
        "formats": [jsonl_entry, snappy_entry, zstd_entry],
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
    out = write_json("formats.json", payload)
    print(f"[formats] rows={payload['rows']:,} -> {out}")
    for entry in [payload["csv"], *payload["formats"]]:
        print(
            f"  {entry['format']:<15} {entry['file_mb']:>7} MB  "
            f"write={entry['write']['mean_s'] if entry['write'] else '-':>6} s  "
            f"read_full={entry['read_full']['mean_s']:>6} s  "
            f"read_amount={entry['read_amount']['mean_s']:>6} s"
        )


if __name__ == "__main__":
    main()
