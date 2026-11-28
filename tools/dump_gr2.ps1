#Requires -Version 7
<#
.SYNOPSIS
Dump GR2 meshes exactly as stored (vertex order, triangle order, Color0), read through LSLib.dll rather than Divine's glTF.

.DESCRIPTION
  pwsh -NoProfile -File tools/dump_gr2.ps1 -Out <folder> <file.GR2 | folder>... [-List <paths.txt>]

Folders are searched for *.GR2 below them; -List adds a text file of GR2 paths, one a line. For each GR2 it writes, in -Out:

  <stem>@<index>@<mesh>.bin, one a mesh, little-endian:
      int32 n; n x float32 (x, y, z, Color0.r); int32 m; m x int32 triangle index; n x float32 (Color0.g, .b, .a)
  <stem>.json, one a GR2: each mesh's index, name, vertex and triangle counts, colour maps, bone weights
      (VertexFormat.HasBoneWeights, NumBoneInfluences), UserMeshProperties.Flags and BoneBindings' bone names.

Positions are the GR2's own (Divine's glTF axes, no basis change). The index in a file name is the mesh's place in the
GR2, the last part of its ObjectID (<GR2>.<mesh>.<index>); mesh names repeat within a file, so pick a mesh by it. The
first part of each .bin, up to the indices, is what the 2026-11-25 cloth study's script wrote. GR2s with the same stem
overwrite each other's files: give them separate -Out folders.

LSLib is the one Divine runs from (tools/external/lslib/Packed/Tools, as in bg3outfits/tools.py). It needs PowerShell 7:
LSLibNative.dll and granny2.dll are loaded first, and the current directory and APP_CONTEXT_BASE_DIRECTORY are that
folder while it reads. Prints "ok <stem> <meshes>" or "FAIL <file> <why>" a GR2, and exits 1 if any failed.
#>
param(
    [Parameter(Position = 0, ValueFromRemainingArguments)] [string[]] $Path = @(),
    [Parameter(Mandatory)] [string] $Out,
    [string] $List
)
$ErrorActionPreference = 'Stop'
$lib = Join-Path $PSScriptRoot 'external\lslib\Packed\Tools'
if (-not (Test-Path -LiteralPath (Join-Path $lib 'LSLib.dll'))) { throw "LSLib is missing from $lib. Run: python outfit.py install" }

$files = [System.Collections.Generic.List[string]]::new()
$seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
$given = @($Path)
if ($List) { $given += Get-Content -LiteralPath $List | ForEach-Object { $_.Trim() } | Where-Object { $_ } }
foreach ($p in $given) {
    $item = Get-Item -LiteralPath $p
    $found = if ($item.PSIsContainer) { (Get-ChildItem -LiteralPath $item.FullName -Recurse -File -Filter *.GR2).FullName } else { $item.FullName }
    foreach ($f in $found) { if ($seen.Add($f)) { $files.Add($f) } }
}
if (-not $files.Count) { throw 'No GR2 given: pass files or folders, or -List <paths.txt>' }
$Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
New-Item -ItemType Directory -Force $Out | Out-Null

$source = @'
using System; using System.IO; using System.Linq; using System.Collections.Generic;
public class Gr2Mesh {
  public int index; public string name; public int vertices; public int triangles; public int colour_maps;
  public bool bone_weights; public int influences; public uint[] flags; public string[] bones;
}
public static class Gr2Dump {
  public static List<Gr2Mesh> Run(string file, string outDir) {
    var root = LSLib.Granny.GR2Utils.LoadModel(file);
    var stem = Path.GetFileNameWithoutExtension(file);
    var info = new List<Gr2Mesh>();
    int k = 0;
    foreach (var m in root.Meshes) {
      var vs = m.PrimaryVertexData.Vertices; var t = m.PrimaryTopology;
      var ix = (t.Indices != null && t.Indices.Count > 0) ? t.Indices
             : (t.Indices16 ?? new List<ushort>()).Select(i => (int)i).ToList();
      using (var fs = File.Create(Path.Combine(outDir, stem + "@" + k + "@" + m.Name + ".bin")))
      using (var bw = new BinaryWriter(fs)) {
        bw.Write(vs.Count);
        foreach (var v in vs) { bw.Write(v.Position.X); bw.Write(v.Position.Y); bw.Write(v.Position.Z); bw.Write(v.Color0.X); }
        bw.Write(ix.Count);
        foreach (var i in ix) bw.Write(i);
        foreach (var v in vs) { bw.Write(v.Color0.Y); bw.Write(v.Color0.Z); bw.Write(v.Color0.W); }
      }
      var props = m.ExtendedData == null ? null : m.ExtendedData.UserMeshProperties;
      info.Add(new Gr2Mesh {
        index = k, name = m.Name, vertices = vs.Count, triangles = ix.Count / 3,
        colour_maps = m.VertexFormat.ColorMaps, bone_weights = m.VertexFormat.HasBoneWeights,
        influences = m.VertexFormat.NumBoneInfluences, flags = props == null ? null : props.Flags,
        bones = m.BoneBindings == null ? new string[0] : m.BoneBindings.Select(b => b.BoneName).ToArray() });
      k++;
    }
    return info;
  }
}
'@

$failed = 0
$here = [Environment]::CurrentDirectory
[Environment]::CurrentDirectory = $lib
[AppContext]::SetData('APP_CONTEXT_BASE_DIRECTORY', "$lib\")
try {
    [System.Runtime.InteropServices.NativeLibrary]::Load((Join-Path $lib 'LSLibNative.dll')) | Out-Null
    [System.Runtime.InteropServices.NativeLibrary]::Load((Join-Path $lib 'granny2.dll')) | Out-Null
    Add-Type -Path (Join-Path $lib 'LSLib.dll')
    if (-not ('Gr2Dump' -as [type])) {
        $ref = @((Join-Path $lib 'LSLib.dll'), (Join-Path $lib 'OpenTK.Mathematics.dll'),
                 'System.Runtime', 'System.Collections', 'System.Linq', 'System.Console', 'netstandard')
        Add-Type -IgnoreWarnings -CompilerOptions '-nowarn:CS1701,CS1702' -ReferencedAssemblies $ref -TypeDefinition $source
    }
    foreach ($f in $files) {
        try {
            $info = [Gr2Dump]::Run($f, $Out)
            $stem = [System.IO.Path]::GetFileNameWithoutExtension($f)
            ConvertTo-Json -InputObject ([object[]]$info) -Depth 3 |
                Set-Content -LiteralPath (Join-Path $Out "$stem.json") -Encoding utf8NoBOM
            "ok $stem $($info.Count)"
        } catch {
            $failed++
            "FAIL $f $($_.Exception.InnerException.Message) $($_.Exception.Message)"
        }
    }
} finally {
    [Environment]::CurrentDirectory = $here
}
if ($failed) { exit 1 }
