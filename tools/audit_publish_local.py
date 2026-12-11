"""Audit the Toolkit's Publish Local pak in the Mods folder against our build (release.md §3, step 3). Read-only.

Extracts both paks to short folders under reference/game/workbench/build-audit/ and compares every file by SHA-256.
Allowed differences: no top-level .loca in the Toolkit's pak, a re-saved GUI/metadata.lsf, and meta.lsx (the next
build number, the pak's MD5, Script entries, PublishHandle). Prints the Toolkit pak's Version64, version, MD5 and
PublishHandle for the profile entry.

  python tools/audit_publish_local.py <bundle or collection slug>
"""
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bg3outfits.tools import divine  # noqa: E402

slug = sys.argv[1]
project = ROOT / "projects" / slug
manifest = next(p for p in (project / "bundle.json", project / "collection.json", project / "outfit.json") if p.exists())
module = json.loads(manifest.read_text(encoding="utf-8"))["module"]
ours = project / "dist" / f"{module}.pak"
mods = Path(json.loads((ROOT / "dirs.json").read_text(encoding="utf-8"))["profile_dir"]).parents[1] / "Mods"
theirs = mods / f"{module}.pak"
work = ROOT / "reference/game/workbench/build-audit" / slug
shutil.rmtree("\\\\?\\" + str(work.resolve()), ignore_errors=True)   # long-path form: plain rmtree left 260+ char icon paths behind
trees = {}


def tree(top: Path) -> dict[str, str]:
    """Every file under top, relative path -> SHA-256. Walks the extended-length form of the path (the \\?\\ prefix),
    because Path.rglob/is_file silently skipped icon paths of 260 characters or more and reported them missing."""
    long = "\\\\?\\" + str(top.resolve())
    out = {}
    for folder, _, files in os.walk(long):
        for name in files:
            full = os.path.join(folder, name)
            with open(full, "rb") as fh:
                out[os.path.relpath(full, long).replace(os.sep, "/")] = hashlib.sha256(fh.read()).hexdigest()
    return out


for tag, pak in (("a", ours), ("b", theirs)):
    dest = work / tag
    dest.mkdir(parents=True)
    divine("-a", "extract-package", "-s", pak.resolve(), "-d", dest.resolve())
    trees[tag] = tree(dest)
a, b = trees["a"], trees["b"]
only_a, only_b = sorted(set(a) - set(b)), sorted(set(b) - set(a))
changed = sorted(k for k in set(a) & set(b) if a[k] != b[k])
ok = lambda k: k.endswith("/meta.lsx") or k.endswith("GUI/metadata.lsf") or (k.startswith("Localization/") and k.endswith(".loca") and k in only_a)   # the Toolkit packs its own copy under Mods/<module>/Localization
print(f"OUT ours {ours.stat().st_size:,} bytes, {len(a)} files; Toolkit's {theirs.stat().st_size:,} bytes, {len(b)} files; same {len(set(a) & set(b)) - len(changed)}")
for label, items in (("only in ours", only_a), ("only in the Toolkit's", only_b), ("changed", changed)):
    for k in items:
        print(f"OUT   {label}: {k}{'' if ok(k) else '   <-- NOT an allowed difference'}")
bad = [k for k in only_a + only_b + changed if not ok(k)]
meta_key = next(k for k in b if k.endswith("/meta.lsx"))
with open("\\\\?\\" + str((work / "b").resolve() / meta_key), encoding="utf-8") as fh:
    meta = fh.read()
info = meta[meta.index('id="ModuleInfo"'):]
get = lambda name: (re.search(rf'id="{name}"[^>]*value="([^"]*)"', info) or [None, None])[1]
v = int(get("Version64"))
print(f"OUT Toolkit pak: Version64 {v} = {v >> 55}.{(v >> 47) & 0xFF}.{(v >> 31) & 0xFFFF}.{v & 0x7FFFFFFF}, MD5 {get('MD5')}, PublishHandle {get('PublishHandle')}")
logo = [k for k in b if k.lower().endswith(("logo.png", "thumbnail.png")) or "mod_publish_logo" in k.lower()]
print("OUT logo files:", [(k, a.get(k) == b[k]) for k in logo])
print("OUT audit", "FAILED" if bad else "passed")
sys.exit(1 if bad else 0)
