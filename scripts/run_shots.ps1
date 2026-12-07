param([string[]]$Only = @())

$root = Split-Path $PSScriptRoot -Parent
$shots = @(
    @{ Name = "01_env";     Title = "SHOT_01_ENV";     Script = "shot_01_env.ps1";     Out = "01_env.png";     Timeout = 90 },
    @{ Name = "02_data";    Title = "SHOT_02_DATA";    Script = "shot_02_data.ps1";    Out = "02_data.png";    Timeout = 180 },
    @{ Name = "03_stream";  Title = "SHOT_03_STREAM";  Script = "shot_03_stream.ps1";  Out = "03_stream.png";  Timeout = 150 },
    @{ Name = "04_formats"; Title = "SHOT_04_FORMATS"; Script = "shot_04_formats.ps1"; Out = "04_formats.png"; Timeout = 150 },
    @{ Name = "05_methods"; Title = "SHOT_05_METHODS"; Script = "shot_05_methods.ps1"; Out = "05_methods.png"; Timeout = 180 },
    @{ Name = "06_git";     Title = "SHOT_06_GIT";     Script = "shot_06_git.ps1";     Out = "06_git.png";     Timeout = 90 }
)

foreach ($shot in $shots) {
    if ($Only.Count -gt 0 -and $Only -notcontains $shot.Name) { continue }

    $done = Join-Path $env:TEMP "opencode-shots\$($shot.Name).done"
    Remove-Item $done -ErrorAction SilentlyContinue

    $scriptPath = Join-Path $root "scripts\$($shot.Script)"
    $proc = Start-Process powershell -ArgumentList @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $scriptPath
    ) -WorkingDirectory $root -PassThru

    $deadline = (Get-Date).AddSeconds($shot.Timeout)
    while (-not (Test-Path $done) -and (Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 500
    }
    if (-not (Test-Path $done)) {
        Write-Warning "Timeout while waiting for $($shot.Name)"
    }

    $outPath = Join-Path $root "screenshots\$($shot.Out)"
    powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root "scripts\capture.ps1") `
        -Match $shot.Title -Out $outPath -Height 1000

    Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
    Start-Sleep -Milliseconds 1000
}
