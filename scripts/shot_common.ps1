$OutputEncoding = [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$script:RepoRoot = Split-Path $PSScriptRoot -Parent
$script:ProofId = "M2026201206"

function Show-Proof {
    Write-Host "================ PROOF ================" -ForegroundColor Cyan
    Write-Host ("whoami : " + (whoami))
    Write-Host ("date   : " + (Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"))
    Write-Host ("ID     : " + $script:ProofId)
    Write-Host "=======================================" -ForegroundColor Cyan
    Write-Host ""
}

function Complete-Shot {
    param([string]$Name)
    $dir = Join-Path $env:TEMP "opencode-shots"
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    New-Item -ItemType File -Force -Path (Join-Path $dir "$Name.done") | Out-Null
    Write-Host ""
    Write-Host "Screenshot ready." -ForegroundColor Green
    Start-Sleep -Seconds 600
}
