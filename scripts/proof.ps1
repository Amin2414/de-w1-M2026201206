param(
    [Parameter(Mandatory = $true)]
    [string]$Id
)

# Sübut ekran görüntüsü üçün: whoami, date, ID və versiyalar bir ekranda.
Write-Host "================ PROOF ================"
Write-Host ("whoami : " + (whoami))
Write-Host ("date   : " + (Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"))
Write-Host ("ID     : " + $Id)
Write-Host ("python : " + (python --version 2>&1))
Write-Host "======================================="
Write-Host ""
Write-Host "Bu pəncərənin ekran görüntüsünü screenshots/ qovluğuna saxlayın."
