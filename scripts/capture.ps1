param(
    [Parameter(Mandatory = $true)][string]$Match,
    [Parameter(Mandatory = $true)][string]$Out,
    [int]$Width = 1240,
    [int]$Height = 900,
    [int]$X = 30,
    [int]$Y = 20
)

Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public class WinCap {
    public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lParam);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder s, int n);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int cmd);
    [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr hWnd, int x, int y, int w, int h, bool repaint);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr hWnd, out RECT r);
    [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr hWnd, ref POINT p);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    public struct RECT { public int Left, Top, Right, Bottom; }
    public struct POINT { public int X, Y; }
}
"@

[void][WinCap]::SetProcessDPIAware()
$script:found = [IntPtr]::Zero
$cb = [WinCap+EnumProc]{
    param($hWnd, $lParam)
    if (-not [WinCap]::IsWindowVisible($hWnd)) { return $true }
    $sb = New-Object System.Text.StringBuilder 512
    [void][WinCap]::GetWindowText($hWnd, $sb, 512)
    if ($sb.ToString() -like "*$Match*") {
        $script:found = $hWnd
        return $false
    }
    return $true
}
[void][WinCap]::EnumWindows($cb, [IntPtr]::Zero)
if ($script:found -eq [IntPtr]::Zero) { throw "Window not found: $Match" }

$h = $script:found
[void][WinCap]::ShowWindow($h, 9)   # SW_RESTORE
[void][WinCap]::MoveWindow($h, $X, $Y, $Width, $Height, $true)
Start-Sleep -Milliseconds 800
[void][WinCap]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 700

$cr = New-Object WinCap+RECT
[void][WinCap]::GetClientRect($h, [ref]$cr)
$pt = New-Object WinCap+POINT
$pt.X = 0
$pt.Y = 0
[void][WinCap]::ClientToScreen($h, [ref]$pt)
$w = $cr.Right - $cr.Left
$ht = $cr.Bottom - $cr.Top
$bmp = New-Object System.Drawing.Bitmap($w, $ht)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($pt.X, $pt.Y, 0, 0, (New-Object System.Drawing.Size($w, $ht)))
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Host "Saved $Out ($w x $ht)"
