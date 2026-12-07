. "$PSScriptRoot\shot_common.ps1"
try { $Host.UI.RawUI.WindowTitle = "SHOT_02_DATA" } catch {}
Set-Location (Join-Path $RepoRoot "data")

Show-Proof
Write-Host "PS> python ..\..\gen_w1.py 2026201206" -ForegroundColor Yellow
& (Join-Path $RepoRoot ".venv\Scripts\python.exe") (Join-Path $RepoRoot "..\gen_w1.py") 2026201206
Write-Host ""
Write-Host "PS> (Get-Content sales_2026201206.csv | Measure-Object -Line).Lines" -ForegroundColor Yellow
(Get-Content "sales_2026201206.csv" | Measure-Object -Line).Lines
Write-Host ""
Write-Host "PS> '{0:N2} MB' -f ((Get-Item sales_2026201206.csv).Length / 1MB)" -ForegroundColor Yellow
"{0:N2} MB" -f ((Get-Item "sales_2026201206.csv").Length / 1MB)
Complete-Shot "02_data"
