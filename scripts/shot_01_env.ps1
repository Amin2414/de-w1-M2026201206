. "$PSScriptRoot\shot_common.ps1"
try { $Host.UI.RawUI.WindowTitle = "SHOT_01_ENV" } catch {}
Set-Location $RepoRoot

Show-Proof
Write-Host "PS> python --version" -ForegroundColor Yellow
& .\.venv\Scripts\python.exe --version
Write-Host ""
Write-Host "PS> pip list | Select-Object -First 12" -ForegroundColor Yellow
& .\.venv\Scripts\python.exe -m pip list | Select-Object -First 12
Complete-Shot "01_env"
