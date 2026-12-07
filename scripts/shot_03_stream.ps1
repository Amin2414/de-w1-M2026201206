. "$PSScriptRoot\shot_common.ps1"
try { $Host.UI.RawUI.WindowTitle = "SHOT_03_STREAM" } catch {}
Set-Location $RepoRoot

Show-Proof
Write-Host "PS> python src\aggregate_stream.py --id M2026201206" -ForegroundColor Yellow
& .\.venv\Scripts\python.exe src\aggregate_stream.py --id M2026201206
Write-Host ""
Write-Host "PS> Get-Content results\stream.json -TotalCount 14" -ForegroundColor Yellow
Get-Content "results\stream.json" -TotalCount 14
Complete-Shot "03_stream"
