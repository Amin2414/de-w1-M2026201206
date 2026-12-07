# de-w1-M2026201206 — Həftə 1 fərdi tapşırıq

Python ilə Data Mühəndisliyi · AzTU · Magistratura
Mövzu: **mühit, formatlar və böyük fayllar**

## Nə edir?

1. `gen_w1.py <ID>` ilə fərdi `sales_<ID>.csv` datası yaradılır.
2. Eyni aqreqasiya (**category × store üzrə amount cəmi**) üç üsulla hesablanır:
   - `src/aggregate_stream.py` — pandas-sız, Python generatoru + `csv` modulu, `tracemalloc`;
   - `src/aggregate_pandas.py` — pandas `chunksize=200_000`;
   - `src/aggregate_duckdb.py` — DuckDB SQL.
3. `src/convert_formats.py` — CSV → JSON Lines, Parquet (snappy), Parquet (zstd);
   ölçülür: fayl ölçüsü, yazma, tam oxuma, yalnız `amount` oxuma (hər biri 3 ölçmənin ortası).
4. `src/run_all.py` — hamısını işə salır, üç nəticənin eyniliyini yoxlayır və
   `results/summary.json` yazır.

## Quraşdırma

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Data yaratma

```powershell
cd data
python ..\..\gen_w1.py 2026201206   # gen_w1.py yalnız rəqəm hissəsini qəbul edir
cd ..
```

Tam ID (məs. `M2026201206`) skriptlərə olduğu kimi verilir; rəqəm hissəsi
fayl adı üçün avtomatik çıxarılır:

```powershell
python src\run_all.py --id M2026201206
```

`gen_w1.py` başqa yerdədirsə, tam yolu verin:

```powershell
cd data
python "D:\Lectures\SQL\Tapşırıq\gen_w1.py" 2026201206
cd ..
```

Generator faylı işə saldığınız qovluğa yazır — ona görə `data/` içində işlədin.

## İşə salma

```powershell
python src\run_all.py --id M2026201206
```

Nəticələr `results/` qovluğunda: `stream.json`, `pandas.json`, `duckdb.json`,
`formats.json`, `summary.json`.

## Struktur

```
src/            kod
results/        ölçmə nəticələri (JSON)
screenshots/    sübut ekran görüntüləri
REPORT.md       1 səhifəlik hesabat
DECISIONS.md    qərar jurnalı (≥3 qərar)
AI_USAGE.md     AI istifadəsi
```

Data faylları (`data/`, `sales_*.csv`, `*.parquet`, `*.jsonl`) repoya yüklənmir.
