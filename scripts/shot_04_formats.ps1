. "$PSScriptRoot\shot_common.ps1"
try { $Host.UI.RawUI.WindowTitle = "SHOT_04_FORMATS" } catch {}
Set-Location $RepoRoot

Show-Proof
Write-Host "PS> python src\convert_formats.py --id M2026201206" -ForegroundColor Yellow
& .\.venv\Scripts\python.exe src\convert_formats.py --id M2026201206
Complete-Shot "04_formats"
