"""Pull Larian's Body Type 2 (HUM_M) candidate garments for the Kunoichi Body Type 2 intake and convert them to GLB.

  python tools/kunoichi_bt2_candidates.py
Writes reference/game/kunoichi-bt2/candidates/<name>.glb (ignored: Larian's meshes).
"""
import re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools" / "catalog"))
from bg3outfits.tools import divine
import vanilla, convert

NAMES = ["HUM_M_CLT_Tunic_C", "HUM_M_ARM_Monk_A_Body", "HUM_M_ARM_Magic_Monk_B_Body", "HUM_M_ARM_Magic_Monk_Body",
         "HUM_M_ARM_Jaheira_Robe", "HUM_M_ARM_Robe_A_Body",
         "HUM_M_ARM_Magic_Monk_Pants", "HUM_M_ARM_Monk_A_Pants", "HUM_M_CLT_Camp_Minsc_Pants_A",
         "HUM_M_ARM_Magic_Monk_Pants_Scarf",
         "HUM_M_CLT_Camp_Deva_A_Footwear", "HUM_M_ARM_Camp_Footwear_Sandals_A_1", "HUM_M_ARM_Camp_Footwear_Sandals_B_1",
         "HUM_M_ARM_Camp_Footwear_Sandals_C_1"]
OUT = ROOT / "reference/game/kunoichi-bt2/candidates"
listing = {}
for lst in sorted((ROOT / "reference/game").glob("*.listing.txt")):
    for line in lst.read_text(encoding="utf-8", errors="replace").splitlines():
        p = line.split("\t", 1)[0].strip()
        m = re.search(r"_Male/Resources/(HUM_M_[^/]+)\.GR2$", p)
        if m and m.group(1) in NAMES:
            listing.setdefault(m.group(1), p)
by_pak = defaultdict(list)
for n, p in listing.items():
    if not vanilla.F.find_case_insensitive(vanilla.CACHE, p):
        by_pak[vanilla.pak_of(p)].append(p)
for pak, paths in by_pak.items():
    print("extract", len(paths), "from", pak)
    rx = "^(" + "|".join(re.escape(p) for p in paths) + ")$"
    divine("-a", "extract-package", "-s", (vanilla.game_data() / f"{pak}.pak").resolve(), "-d",
           vanilla.CACHE.resolve(), "-x", rx, "--use-regex")
OUT.mkdir(parents=True, exist_ok=True)
for n in NAMES:
    p = listing.get(n)
    src = p and vanilla.F.find_case_insensitive(vanilla.CACHE, p)
    if not src:
        print("MISSING", n); continue
    ok, msg = convert.divine_convert(Path(src), OUT / f"{n}.glb")
    print("OK " if ok else "FAIL", n, "" if ok else msg[:200])
