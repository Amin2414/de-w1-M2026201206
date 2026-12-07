# screenshots/

Tapşırığın 3-cü qaydası: **hər ekran görüntüsündə** terminalda `whoami`, `date`
nəticələri və tələbə **ID-si** görünməlidir.

## Necə çəkmək

1. PowerShell açın və venv-i aktivləşdirin:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. Sübut sətrini çap edin:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\proof.ps1 -Id M2026201206
   ```
   (`ExecutionPolicy` xətası versə, `-ExecutionPolicy Bypass` məhz buna görədir.)
   Eyni çıxışın mətni `screenshots/proof_output.txt` faylında da saxlanılıb.
3. Eyni pəncərədə müvafiq əmri işə salın və nəticə ilə birlikdə ekran görüntüsü götürün.

## Tövsiyə olunan görüntülər

| Fayl | Nə göstərilir |
|---|---|
| `01_env.png` | `python --version`, `pip list`, `whoami`, `date`, ID |
| `02_data.png` | generatorun çıxışı, `wc -l` / sətir sayı, fayl ölçüsü |
| `03_stream.png` | `run_all.py` və ya `aggregate_stream.py` çıxışı (bad_rows, yaddaş) |
| `04_formats.png` | `convert_formats.py` cədvəli |
| `05_methods.png` | üç metodun nəticələri + `consistency` bloku |
| `06_git.png` | `git log --oneline` (≥5 commit) |

> Qeyd: `01_env.png` … `06_git.png` şəkilləri artıq bu qovluqdadır. Onları
> `scripts/run_shots.ps1` skripti real terminal pəncərələrindən avtomatik çəkir
> (hər pəncərədə `whoami`, `date` və ID başlığı var):
> ```powershell
> powershell -NoProfile -ExecutionPolicy Bypass -Command "& '.\scripts\run_shots.ps1'"
> ```
