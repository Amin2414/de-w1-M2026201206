# REPORT.md — Həftə 1: Mühit, formatlar və böyük fayllar

**Tələbə ID:** `M2026201206` · **Qrup:** M656a · **Tarix:** 2026-12-07  
**Data faylı:** `data/sales_2026201206.csv` · **Sətir sayı:** 950,314 · **Ölçü:** 38.98 MB

**Ölçmə mühiti:** Windows-11-10.0.26300-SP0 · Python 3.12.10 · pandas 3.1.2 · pyarrow 26.0.1 · duckdb 2.0.1

## (a) Hansı format ən səmərəlidir? (rəqəmlərlə)

| Format | Fayl ölçüsü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız `amount` (s) |
|---|---:|---:|---:|---:|
| csv | 38.98 | — (giriş faylı) | 0.042 | 0.097 |
| jsonl | 92.00 | 3.512 | 1.779 | 1.682 |
| parquet-snappy | 7.30 | 0.182 | 0.125 | 0.004 |
| parquet-zstd | 4.50 | 0.194 | 0.040 | 0.005 |

Hər müddət **3 ölçmənin ortasıdır**. JSON Lines faylı 92.00 MB-dır — CSV-dən **2.36 dəfə böyük**, çünki hər sətirdə sütun adları təkrarlanır. Parquet isə sütunlu və sıxışdırılmış formatdır: **snappy 7.30 MB**, **zstd 4.50 MB** — yəni zstd CSV-dən **8.7 dəfə kiçikdir**.

Yalnız `amount` sütununun oxunması: **parquet-snappy** ən sürətlidir (0.004 s), JSON Lines isə 1.682 s — yəni **420 dəfə yavaş**, çünki JSON-da sütun seçimi mümkün deyil, hər sətir tam parse olunur. Tam oxumada ən sürətli format **parquet-zstd** (0.040 s) oldu.

**Nəticə:** saxlanma ölçüsü və `amount` sorğusu baxımından ən səmərəli format **Parquet (zstd)**-dir (4.50 MB, 0.005 s). JSON Lines yalnız sətir-sətir ötürmə (streaming) lazım olanda məntiqlidir; analitik sorğular üçün Parquet seçilməlidir.

## (b) `store` sütununda vergül necə saxlanılıb və niyə sütunlar sürüşməyib?

`store` dəyərlərindən biri `Bakı, Nərimanov`-dur və içində CSV ayırıcısı olan vergül var. `csv.writer` belə sahəni avtomatik **ikiqat dırnaq** içinə alır:

```text
2,kitab,"Bakı, Nərimanov",1.67,2026-01-11
```

Buna görə faylda sətir `... ,"Bakı, Nərimanov", ...` kimi görünür. Oxuyarkən `csv.reader`, `pyarrow.csv.read_csv` və DuckDB-nin `read_csv` funksiyası RFC 4180 qaydasına uyğun olaraq dırnaq içindəki vergülü ayırıcı saymır — sahə bütöv qalır. Sütunlar yalnız sadə `line.split(",")` istifadə edildikdə sürüşərdi; mən `csv` modulundan istifadə etdiyim üçün bu baş vermir. `amount` sütunundakı vergüllü onluqlar da (`12,34`) eyni səbəbdən dırnaq içində saxlanılır.

## (c) Ədədə çevrilməyən sətirlər: emal və təsir

Generator sətirlərin təxminən 0.3%-də onluq ayırıcını nöqtə əvəzinə vergüllə yazır. Mənim datamda **2,840 sətir** (0.2988%) belədir; nümunələr: `38,42`, `12,01`, `7,3`. Bu sətirlərdə `float("12,34")` `ValueError` verir.

**Emal:** hər sətri `float()` ilə yoxlayıram; uğursuz olduqda `raw.replace(",", ".")` edib yenidən çevirirəm və sətri `bad_rows` sayğıcında qeyd edirəm (səbəb: onluq ayırıcı vergüldür). Belə sətirlər **atılmır**, çünki dəyər itkisi olardı.

**Təsir:** bu sətirlərin cəmi **95,061.19**-dir və ümumi cəmin **0.3019%**-ni təşkil edir. Onları sıfırlasaydım, ümumi cəm 31,486,743.37 əvəzinə 31,391,682.18 olardı. Yəni təsir kiçikdir, lakin sıfır deyil və hesabatda görünməlidir.

## Üç metodun müqayisəsi

| Metod | Vaxt (s) | Peak RSS (MB) | `tracemalloc` (MB) | `bad_rows` | Ümumi cəm |
|---|---:|---:|---:|---:|---:|
| pure-python-stream | 12.073 | 20.20 | 0.08 | 2,840 | 31,486,743.37 |
| pandas-chunksize | 0.911 | 151.29 | — (C tərəfi) | 2,840 | 31,486,743.37 |
| duckdb-sql | 0.124 | 99.03 | — (C tərəfi) | 2,840 | 31,486,743.37 |

Üç metodun nəticələri **eynidir**: maksimum mütləq fərq 1.56e-08, maksimum nisbi fərq 1.20e-14. Fərq yalnız `float` toplama sırasından qaynaqlanan yuvarlaqlaşdırma səhvidir; qrupların sayı 24, sətir sayları və `bad_rows` sayları üst-üstə düşür.

Ən sürətli metod **DuckDB**-dir (0.124 s) — o, CSV-ni paralel oxuyur və aqreqasiyanı C++ tərəfdə aparır. Ən az yaddaş istifadə edən **saf Python stream**-dir (RSS 20.20 MB), çünki fayl heç vaxt tam yaddaşa yüklənmir. pandas isə orta yoldadır: sürətli, lakin chunk-lar və DataFrame obyektləri hesabına daha çox yaddaş tələb edir.
