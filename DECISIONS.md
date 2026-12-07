# DECISIONS.md — qərar jurnalı

Hər qərar: **nə seçildi**, **hansı alternativ rədd edildi**, **niyə** — öz datama istinadla.

---

## 1. CSV-ni pandas-sız, `csv` modulu + generator ilə oxumaq

- **Seçim:** `src/aggregate_stream.py` faylı `csv.reader` üzərində generator qurur və
  sətirləri bir-bir emal edir.
- **Rədd edilən alternativ:** `pandas.read_csv()` ilə bütün faylı bir dəfəyə yaddaşa yükləmək.
- **Səbəb:** tapşırığın 3-cü bəndi məhz pandas-sız, sətir-sətir emal tələb edir; bundan əlavə,
  fayl `data/sales_<ID>.csv` ölçüsündədir və tam yükləmə peak RSS-i xeyli artırır.
  Ölçmə: bax `results/stream.json` → `rss_peak_mb`, `tracemalloc_peak_mb`.
- **Nəticə:** stream metodu ən az yaddaşla işləyir (RSS **20.20 MB**), lakin ən yavaş
  metoddur (**12.073 s**). pandas 0.911 s / 151.29 MB, DuckDB 0.124 s / 99.03 MB
  (`results/summary.json` → `methods`).

## 2. Vergüllü `amount` dəyərlərini silmək yox, düzəltmək

- **Seçim:** `float(raw)` uğursuz olduqda `raw.replace(",", ".")` ilə çevirmək və belə
  sətirləri ayrıca **saymaq**.
- **Rədd edilən alternativ:** `errors="coerce"` / `try_cast(...) IS NULL` ilə həmin sətirləri
  sadəcə atmaq və ya sıfırla əvəz etmək.
- **Səbəb:** generatorun `rnd.random() < 0.003` şərti təxminən hər 1000 sətirdən 3-də onluq
  ayırıcını vergül kimi yazır (məs. `12,34`). Bu, dəyərin özüdür — data itkisi deyil.
  Atmaq aqreqasiyanı aşağı salardı. Düzəltməklə həm dəqiq cəm alınır, həm də
  `bad_rows` sayı ilə təsir ölçülür.
- **Nəticə:** datamda **2,840 sətir** (0.2988%) belədir; onların cəmi
  **95,061.19** və ümumi cəmin **0.3019%**-i (`results/stream.json` → `bad_rows`,
  `bad_total`, `bad_examples`).

## 3. Format seçimi: Parquet (zstd) — sıxışdırma vs oxuma sürəti

- **Seçim:** hesabatda əsas format kimi **Parquet (zstd)** təklif olunur, saxlanma üçün isə
  snappy/zstd fərqi rəqəmlərlə göstərilir.
- **Rədd edilən alternativ:** JSON Lines-ı əsas format kimi saxlamaq.
- **Səbəb:** JSON Lines hər sətri tam parse edir və sütun seçimi (column pruning) mümkün
  deyil; `amount` sorğusu üçün belə bütün sətir oxunur. Parquet isə yalnız `amount`
  sütununu oxuyur. Datamda JSON Lines **92.00 MB**, zstd Parquet **4.50 MB**;
  `amount` oxuması JSON-da **1.682 s**, zstd Parquet-də **0.005 s**
  (`results/formats.json` → `file_mb`, `read_full`, `read_amount`).
- **Nəticə:** `REPORT.md` (a) bəndində öz ölçmələrimlə əsaslandırılıb.

## 4. DuckDB-də `all_varchar = true` ilə oxumaq

- **Seçim:** `read_csv(..., all_varchar = true)` və `TRY_CAST(replace(amount, ',', '.') AS DOUBLE)`.
- **Rədd edilən alternativ:** tip avtomatik təyini (`read_csv_auto`) və ya `decimal=','`.
- **Səbəb:** sütunda həm `12.34`, həm `12,34` formaları var; avtomatik təyin `amount`-u
  VARCHAR kimi qəbul edir və ya səssizcə NULL verir. `all_varchar` ilə bütün dəyərlər mətn
  kimi oxunur, sonra tək qayda ilə çevrilir — üç metodun nəticəsi eyni olur:
  maksimum mütləq fərq **1.56e-08** (`results/summary.json` → `consistency`).

## 5. Yaddaşın iki üsulla ölçülməsi

- **Seçim:** 3-cü bənddə `tracemalloc` (tələb olunur), müqayisə üçün əlavə olaraq
  `psutil` ilə peak RSS.
- **Rədd edilən alternativ:** yalnız `tracemalloc` ilə kifayətlənmək.
- **Səbəb:** `tracemalloc` yalnız Python allocator-unu görür; pandas/NumPy və DuckDB
  yaddaşı C/C++ tərəfdədir və ona görə görünmür. Peak RSS isə prosesin bütün yaddaşını
  əks etdirir. Datamda stream metodu üçün `tracemalloc` pik **0.08 MB**, peak RSS isə
  **20.20 MB** göstərir — fərq məhz ölçmə üsulundadır. Ona görə hər iki rəqəm
  `results/`-də saxlanılır.
