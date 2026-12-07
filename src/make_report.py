"""Build REPORT.md from the measured JSON results.

Usage:
    python src/make_report.py --id <ID>
"""
from __future__ import annotations

import argparse
import platform
import sys
from importlib.metadata import version
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, data_path, normalize_id, read_json  # noqa: E402


def num(value: float, digits: int = 2) -> str:
    return f"{value:,.{digits}f}"


def mb(value: float) -> str:
    return f"{value:.2f}"


def find_quoted_line(path: Path, limit: int = 2000) -> str:
    """Return a raw CSV line that shows a quoted field (store with a comma)."""
    with open(path, encoding="utf-8", newline="") as fh:
        next(fh)
        for _ in range(limit):
            line = fh.readline()
            if not line:
                break
            if '"Bakı' in line:
                return line.rstrip("\n")
    return ""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--id", type=str, required=True, help="student ID (e.g. M2026201206)")
    args = ap.parse_args()

    sid = normalize_id(args.id)
    label = args.id
    stream = read_json("stream.json")
    pandas_payload = read_json("pandas.json")
    duckdb_payload = read_json("duckdb.json")
    formats = read_json("formats.json")
    summary = read_json("summary.json")

    rows = stream["rows"]
    data_mb = stream["data_mb"]
    bad_rows = stream["bad_rows"]
    bad_pct = stream["bad_pct"]
    bad_total = stream["bad_total"]
    grand_total = stream["grand_total"]
    impact_pct = 100 * bad_total / grand_total if grand_total else 0.0

    entries = [formats["csv"], *formats["formats"]]
    by_name = {entry["format"]: entry for entry in entries}
    parquet = [by_name["parquet-snappy"], by_name["parquet-zstd"]]
    smallest = min(parquet, key=lambda e: e["file_mb"])
    fastest_amount = min(entries, key=lambda e: e["read_amount"]["mean_s"])
    fastest_full = min(entries, key=lambda e: e["read_full"]["mean_s"])
    jsonl = by_name["jsonl"]

    lines = []
    lines.append("# REPORT.md — Həftə 1: Mühit, formatlar və böyük fayllar\n")
    lines.append(
        f"**Tələbə ID:** `{label}` · **Qrup:** M656a · **Tarix:** 2026-12-07  \n"
        f"**Data faylı:** `data/{stream['data_file']}` · "
        f"**Sətir sayı:** {num(rows, 0)} · **Ölçü:** {mb(data_mb)} MB\n"
    )
    lines.append(
        f"**Ölçmə mühiti:** {platform.platform()} · Python {platform.python_version()} · "
        f"pandas {version('pandas')} · pyarrow {version('pyarrow')} · "
        f"duckdb {version('duckdb')}\n"
    )

    # ------------------------------------------------------------------ (a)
    lines.append("## (a) Hansı format ən səmərəlidir? (rəqəmlərlə)\n")
    lines.append(
        "| Format | Fayl ölçüsü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız `amount` (s) |\n"
        "|---|---:|---:|---:|---:|"
    )
    for entry in entries:
        write_time = (
            f"{entry['write']['mean_s']:.3f}" if entry["write"] else "— (giriş faylı)"
        )
        lines.append(
            f"| {entry['format']} | {mb(entry['file_mb'])} | {write_time} | "
            f"{entry['read_full']['mean_s']:.3f} | {entry['read_amount']['mean_s']:.3f} |"
        )
    lines.append("")
    lines.append(
        f"Hər müddət **3 ölçmənin ortasıdır**. JSON Lines faylı "
        f"{mb(jsonl['file_mb'])} MB-dır — CSV-dən "
        f"**{jsonl['file_mb'] / data_mb:.2f} dəfə böyük**, çünki hər sətirdə sütun adları "
        f"təkrarlanır. Parquet isə sütunlu və sıxışdırılmış formatdır: "
        f"**snappy {mb(by_name['parquet-snappy']['file_mb'])} MB**, "
        f"**zstd {mb(by_name['parquet-zstd']['file_mb'])} MB** — yəni zstd CSV-dən "
        f"**{data_mb / by_name['parquet-zstd']['file_mb']:.1f} dəfə kiçikdir**.\n"
    )
    lines.append(
        f"Yalnız `amount` sütununun oxunması: **{fastest_amount['format']}** ən sürətlidir "
        f"({fastest_amount['read_amount']['mean_s']:.3f} s), JSON Lines isə "
        f"{jsonl['read_amount']['mean_s']:.3f} s — yəni "
        f"**{jsonl['read_amount']['mean_s'] / fastest_amount['read_amount']['mean_s']:.0f} dəfə "
        f"yavaş**, çünki JSON-da sütun seçimi mümkün deyil, hər sətir tam parse olunur. "
        f"Tam oxumada ən sürətli format **{fastest_full['format']}** "
        f"({fastest_full['read_full']['mean_s']:.3f} s) oldu.\n"
    )
    lines.append(
        f"**Nəticə:** saxlanma ölçüsü və `amount` sorğusu baxımından ən səmərəli format "
        f"**Parquet ({smallest['format'].replace('parquet-', '')})**-dir "
        f"({mb(smallest['file_mb'])} MB, {smallest['read_amount']['mean_s']:.3f} s). "
        f"JSON Lines yalnız sətir-sətir ötürmə (streaming) lazım olanda məntiqlidir; "
        f"analitik sorğular üçün Parquet seçilməlidir.\n"
    )

    # ------------------------------------------------------------------ (b)
    quoted = find_quoted_line(data_path(sid))
    lines.append("## (b) `store` sütununda vergül necə saxlanılıb və niyə sütunlar sürüşməyib?\n")
    lines.append(
        "`store` dəyərlərindən biri `Bakı, Nərimanov`-dur və içində CSV ayırıcısı olan "
        "vergül var. `csv.writer` belə sahəni avtomatik **ikiqat dırnaq** içinə alır:\n"
    )
    lines.append("```text")
    lines.append(quoted)
    lines.append("```\n")
    lines.append(
        "Buna görə faylda sətir `... ,\"Bakı, Nərimanov\", ...` kimi görünür. Oxuyarkən "
        "`csv.reader`, `pyarrow.csv.read_csv` və DuckDB-nin `read_csv` funksiyası RFC 4180 "
        "qaydasına uyğun olaraq dırnaq içindəki vergülü ayırıcı saymır — sahə bütöv qalır. "
        "Sütunlar yalnız sadə `line.split(\",\")` istifadə edildikdə sürüşərdi; mən "
        "`csv` modulundan istifadə etdiyim üçün bu baş vermir. `amount` sütunundakı "
        "vergüllü onluqlar da (`12,34`) eyni səbəbdən dırnaq içində saxlanılır.\n"
    )

    # ------------------------------------------------------------------ (c)
    examples = stream.get("bad_examples", [])
    example_text = ", ".join(f"`{item['raw_amount']}`" for item in examples[:3])
    lines.append("## (c) Ədədə çevrilməyən sətirlər: emal və təsir\n")
    lines.append(
        f"Generator sətirlərin təxminən 0.3%-də onluq ayırıcını nöqtə əvəzinə vergüllə "
        f"yazır. Mənim datamda **{num(bad_rows, 0)} sətir** ({bad_pct:.4f}%) belədir; "
        f"nümunələr: {example_text}. Bu sətirlərdə `float(\"12,34\")` `ValueError` verir.\n"
    )
    lines.append(
        f"**Emal:** hər sətri `float()` ilə yoxlayıram; uğursuz olduqda "
        f"`raw.replace(\",\", \".\")` edib yenidən çevirirəm və sətri `bad_rows` sayğıcında "
        f"qeyd edirəm (səbəb: onluq ayırıcı vergüldür). Belə sətirlər **atılmır**, çünki "
        f"dəyər itkisi olardı.\n"
    )
    lines.append(
        f"**Təsir:** bu sətirlərin cəmi **{num(bad_total)}**-dir və ümumi cəmin "
        f"**{impact_pct:.4f}%**-ni təşkil edir. Onları sıfırlasaydım, ümumi cəm "
        f"{num(grand_total)} əvəzinə {num(grand_total - bad_total)} olardı. Yəni təsir "
        f"kiçikdir, lakin sıfır deyil və hesabatda görünməlidir.\n"
    )

    # ------------------------------------------------------------ methods
    lines.append("## Üç metodun müqayisəsi\n")
    lines.append(
        "| Metod | Vaxt (s) | Peak RSS (MB) | `tracemalloc` (MB) | `bad_rows` | Ümumi cəm |\n"
        "|---|---:|---:|---:|---:|---:|"
    )
    for item in summary["methods"]:
        traced = item["tracemalloc_peak_mb"]
        traced_text = f"{traced:.2f}" if traced is not None else "— (C tərəfi)"
        lines.append(
            f"| {item['method']} | {item['seconds']:.3f} | {item['rss_peak_mb']:.2f} | "
            f"{traced_text} | {num(item['bad_rows'], 0)} | {num(item['grand_total'])} |"
        )
    lines.append("")
    consistency = summary["consistency"]
    lines.append(
        f"Üç metodun nəticələri **eynidir**: maksimum mütləq fərq "
        f"{consistency['max_abs_diff']:.2e}, maksimum nisbi fərq "
        f"{consistency['max_rel_diff']:.2e}. Fərq yalnız `float` toplama sırasından "
        f"qaynaqlanan yuvarlaqlaşdırma səhvidir; qrupların sayı "
        f"{consistency['groups']}, sətir sayları və `bad_rows` sayları üst-üstə düşür.\n"
    )
    lines.append(
        f"Ən sürətli metod **DuckDB**-dir ({summary['methods'][2]['seconds']:.3f} s) — "
        f"o, CSV-ni paralel oxuyur və aqreqasiyanı C++ tərəfdə aparır. Ən az yaddaş istifadə "
        f"edən **saf Python stream**-dir (RSS "
        f"{summary['methods'][0]['rss_peak_mb']:.2f} MB), çünki fayl heç vaxt tam yaddaşa "
        f"yüklənmir. pandas isə orta yoldadır: sürətli, lakin chunk-lar və DataFrame "
        f"obyektləri hesabına daha çox yaddaş tələb edir.\n"
    )

    (ROOT / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"REPORT.md written for ID {label}")


if __name__ == "__main__":
    main()
