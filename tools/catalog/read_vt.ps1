# Export virtual-texture layers 0-2 (base colour, normal, physical) as DDS through LSLib's .NET API.
# Method: docs/developer-handbook.md 2026-11-20 / 2026-11-22 (companion-promo read_vt.ps1).
# Arguments: a JSON file listing {gts, dir, hash, out} jobs; writes <out>_<layer>.dds, skips existing files.
param([Parameter(Mandatory=$true)][string]$Jobs, [Parameter(Mandatory=$true)][string]$LslibDll)
$ErrorActionPreference = 'Stop'
[void][System.Reflection.Assembly]::LoadFrom($LslibDll)
foreach ($j in (Get-Content -LiteralPath $Jobs -Raw | ConvertFrom-Json)) {
  if ((0..2 | Where-Object { -not (Test-Path -LiteralPath ($j.out + '_' + $_ + '.dds')) }).Count -eq 0) { continue }
  $vt = [LSLib.VirtualTextures.VirtualTileSet]::new($j.gts, $j.dir)
  try {
    $meta = $vt.FourCCMetadata.ExtractTextureMetadata() | Where-Object Name -EQ $j.hash
    if (-not $meta) { Write-Output ('NOMETA ' + $j.hash); continue }
    # each layer at the finest level that has tiles (normal and physical often start at level 1); page files
    # those tiles sit in that are missing on disk: say so and stop (the caller extracts them and reruns)
    $missing = [System.Collections.Generic.HashSet[string]]::new()
    $levels = @{}
    foreach ($layer in 0..2) {
      foreach ($lv in 0..3) {
        $s = [math]::Pow(2, $lv); $ok = 0
        for ($y = [int][math]::Floor($meta.Y / 128 / $s); $y -lt ($meta.Y + $meta.Height) / 128 / $s; $y++) {
          for ($x = [int][math]::Floor($meta.X / 128 / $s); $x -lt ($meta.X + $meta.Width) / 128 / $s; $x++) {
            $tile = [LSLib.VirtualTextures.GTSFlatTileInfo]::new()
            if ($vt.GetTileInfo($lv, $layer, $x, $y, [ref]$tile)) {
              $ok++
              $f = $vt.PageFileInfos[$tile.PageFileIndex].FileName
              if (-not (Test-Path -LiteralPath (Join-Path $j.dir $f))) { [void]$missing.Add($f) }
            }
          }
        }
        if ($ok) { $levels[$layer] = $lv; break }
      }
    }
    if ($missing.Count) { foreach ($f in $missing) { Write-Output ('PAGE ' + $f) }; continue }
    foreach ($layer in 0..2) {
      if (-not $levels.ContainsKey($layer)) { Write-Output ('FAIL ' + $j.hash + ' layer ' + $layer + ': no tiles'); continue }
      try {
        $img = $vt.ExtractTexture($levels[$layer], $layer, $meta)
        $img.SaveDDS($j.out + '_' + $layer + '.dds')
        Set-Content -LiteralPath ($j.out + '_' + $layer + '.level') -Value $levels[$layer]
      } catch { Write-Output ('FAIL ' + $j.hash + ' layer ' + $layer + ': ' + $_.Exception.Message) }
    }
  } finally { $vt.Dispose() }
}
