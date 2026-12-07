. "$PSScriptRoot\shot_common.ps1"
try { $Host.UI.RawUI.WindowTitle = "SHOT_05_METHODS" } catch {}
Set-Location $RepoRoot

Write-Host "PS> python src\run_all.py --id M2026201206" -ForegroundColor Yellow
& .\.venv\Scripts\python.exe src\run_all.py --id M2026201206 | Out-Null

Clear-Host
Show-Proof
Write-Host "PS> python src\show_summary.py   (results/summary.json)" -ForegroundColor Yellow
& .\.venv\Scripts\python.exe src\show_summary.py
Complete-Shot "05_methods"
