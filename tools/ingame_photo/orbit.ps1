param([string]$Prefix, [string]$Uuid, [string]$Angles = "0,45,90,135,180,225,270,315",
      [double]$Dist = 3.0, [double]$CamH = 1.05, [double]$TgtH = 0.88, [int]$SettleMs = 250)
# Drive the in-game PHOTO controller (Script Extender client Lua) through bg3photo/cmd.txt and capture each view.
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class SS4 {
  public delegate bool P(IntPtr h, IntPtr l);
  [StructLayout(LayoutKind.Sequential)] public struct RC { public int Left, Top, Right, Bottom; }
  [StructLayout(LayoutKind.Sequential)] public struct PT { public int X, Y; }
  [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
  [DllImport("user32.dll")] public static extern bool EnumWindows(P f, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RC r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref PT p);
  public static IntPtr Find(uint want) { IntPtr found = IntPtr.Zero; EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p);
    if (p == want && IsWindowVisible(h)) { var c = new StringBuilder(64); GetClassName(h, c, 64); if (c.ToString() == "SDL_app") { found = h; return false; } } return true; }, IntPtr.Zero); return found; } }
"@
[SS4]::SetProcessDpiAwarenessContext([IntPtr](-4)) | Out-Null
$io = Join-Path $env:LOCALAPPDATA "Larian Studios\Baldur's Gate 3\Script Extender\bg3photo"
$h = [IntPtr]::Zero
foreach ($p in (Get-Process bg3_dx11,bg3 -ErrorAction SilentlyContinue)) { $h = [SS4]::Find([uint32]$p.Id); if ($h -ne [IntPtr]::Zero) { break } }
if ($h -eq [IntPtr]::Zero) { "no game window"; exit 1 }
[SS4]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 400
$r = New-Object SS4+RC; [SS4]::GetClientRect($h, [ref]$r) | Out-Null
$pt = New-Object SS4+PT; [SS4]::ClientToScreen($h, [ref]$pt) | Out-Null
$w = $r.Right - $r.Left; $hgt = $r.Bottom - $r.Top
$inv = [Globalization.CultureInfo]::InvariantCulture
$shots = @()
foreach ($a in ($Angles -split ",")) {
  $seq = [guid]::NewGuid().ToString("N").Substring(0, 8)
  $cmd = "$seq $Uuid $a " + $Dist.ToString($inv) + " " + $CamH.ToString($inv) + " " + $TgtH.ToString($inv)
  [IO.File]::WriteAllText((Join-Path $io "cmd.txt"), $cmd)
  $t0 = Get-Date; $ack = ""
  while (((Get-Date) - $t0).TotalSeconds -lt 10) {
    $f = Join-Path $io "ack.txt"
    if (Test-Path $f) { $ack = [IO.File]::ReadAllText($f); if ($ack.StartsWith($seq)) { break } }
    Start-Sleep -Milliseconds 30
  }
  if (-not $ack.StartsWith($seq)) { "angle $a : no ack"; continue }
  Start-Sleep -Milliseconds $SettleMs
  $bmp = New-Object System.Drawing.Bitmap $w, $hgt
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($pt.X, $pt.Y, 0, 0, (New-Object System.Drawing.Size $w, $hgt))
  $g.Dispose()
  $shots += ,@($a, $bmp, $ack)
}
foreach ($s in $shots) {
  $out = "{0}_{1:D3}.png" -f $Prefix, [int]$s[0]
  $s[1].Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
  "saved $out ${w}x${hgt} ($($s[2]))"
}
