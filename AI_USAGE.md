# AI_USAGE.md

Tapşırıq hazırlanarkən süni intellekt alətindən istifadə olunub. Qaydalara uyğun olaraq
şəffaf şəkildə qeyd edilir.

## İstifadə olunan alət

- **OpenCode** (agent rejimi, model: DeepSeek V4.1 Flash Free), tarix: 2026-12-07.

## Harada və necə istifadə olunub

1. **Kodun ilkin strukturu** — `src/` altındakı skriptlərin (stream, pandas, DuckDB,
   format çevirmə, `run_all.py`) skeleti və ölçmə məntiqi AI tərəfindən yazılıb,
   sonra lokal olaraq işə salınıb və nəticələr yoxlanılıb.
2. **Sənədləşmə** — `README.md`, `DECISIONS.md`, `REPORT.md` və bu faylın mətni
   AI köməyi ilə hazırlanıb; bütün rəqəmlər isə **lokal icradan** götürülüb
   (`results/*.json`), uydurulmayıb.
3. **Sazlama** — mühitin qurulması (`venv`, `requirements.txt`) və xətaların
   aradan qaldırılması zamanı AI təkliflərindən istifadə olunub.

## Nəyi özüm yoxladım / izah edə bilirəm

- `csv.reader` generatorunun sətir-sətir işləməsi və `tracemalloc` ölçməsi;
- vergüllü `amount` sətirlərinin necə aşkarlanıb düzəldildiyi;
- `store` sütunundakı vergülün CSV-də dırnaqla saxlanması;
- üç metodun nəticələrinin niyə eyni çıxdığı;
- Parquet-in sütun seçimi sayəsində `amount` sorğusunu niyə sürətli apardığı.

Şifahi müdafiədə göstərilən istənilən kiçik dəyişikliyi yerində edib nəticəni
izah edə bilərəm.
