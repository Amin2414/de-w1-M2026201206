. "$PSScriptRoot\shot_common.ps1"
try { $Host.UI.RawUI.WindowTitle = "SHOT_06_GIT" } catch {}
Set-Location $RepoRoot
$git = "C:\Program Files\Git\cmd\git.exe"

Show-Proof
Write-Host "PS> git log --oneline -8" -ForegroundColor Yellow
& $git log --oneline -8
Write-Host ""
Write-Host "PS> git rev-list --count HEAD" -ForegroundColor Yellow
& $git rev-list --count HEAD
Write-Host ""
Write-Host "PS> git status -sb | Select-Object -First 3" -ForegroundColor Yellow
& $git status -sb | Select-Object -First 3
Write-Host ""
Write-Host "PS> git remote -v" -ForegroundColor Yellow
& $git remote -v
Complete-Shot "06_git"
