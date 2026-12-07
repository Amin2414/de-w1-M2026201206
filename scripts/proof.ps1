param(
    [Parameter(Mandatory = $true)]
    [string]$Id
)

# Sübut ekran görüntüsü üçün: whoami, date, ID, python və pip.
$OutputEncoding = [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) { $python = "python" }

Write-Host "================ PROOF ================"
Write-Host ("whoami : " + (whoami))
Write-Host ("date   : " + (Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"))
Write-Host ("ID     : " + $Id)
Write-Host ("python : " + (& $python --version 2>&1))
Write-Host "---------------- pip list ----------------"
& $python -m pip list 2>&1 | Select-Object -First 10
Write-Host "======================================="
Write-Host ""
Write-Host "Save a screenshot of this window into the screenshots/ folder."
