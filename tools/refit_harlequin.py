"""Harlequin Outfit on another body: carry the finished Body Type 1 pieces through the body map, ride the straps on
their rings, put the stocking back with its boot and weight the boots (gnome plan, projects/harlequin/review/
gnome-plan.md, stages B-C, 2026-12-17).

Writes reference/game/workbench/harlequin-<suffix>.blend (backed up first); harlequin.blend is never saved.
- tools/harlequin_refit/prep.py: the stocking in its own collection, carried first, so the boot's --foot-clear push
  reads it; the leg form (not exported) and the choker (made again at her neck) dropped.
- the refit: Larian's heights for the heels (x0.6, the user's pick), one scale per piece (--rigid-scale=piece), the
  bodysuit and the garter untangled (the garter's strap, doubled through its slide, crossed itself in 32 pairs).
- tools/seat_hardware_clusters.py --keep --ride: each strap moves with the ring it loops round (200 crossing pairs
  with the rings, 64 of its own, to 0); the garter's loop the same, its fade kept to 15 mm so it stops short of the
  slide (at 30 mm it crossed itself again, 14 pairs).
- the glove carried as Mosh Pit's arm wraps (field 8 mm); its top and knuckle openings came out 2.3 and 2.6 mm off a
  plane (Body Type 1: 0.3, 0.6), so tools/recut_openings_to_plane.py puts them back on their planes (0.4, 0.5), then
  keeps the hem its 0.25 mm off the skin.
- tools/harlequin_refit/post.py, then tools/skin_harlequin_boots.py --body=<body>.
- the choker is made again at her neck: tools/create_harlequin_choker.py --body=<body> (stage D).
- weights: tools/skin_harlequin_motley.py and tools/skin_harlequin_glove.py --body=<body> (stage E).

  python tools/refit_harlequin.py [GNO_F]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BODY = sys.argv[1] if len(sys.argv) > 1 else "GNO_F"
SUFFIX = {"GNO_F": "gno"}[BODY]
WB = ROOT / "reference/game/workbench"
SRC, OUT = WB / "harlequin.blend", WB / f"harlequin-{SUFFIX}.blend"
BLENDER = [str(ROOT / "tools/bin/blender.cmd"), "--background"]
HEEL = {"GNO_F": "0.6"}[BODY]


def run(blend, script, *args):
    subprocess.run(BLENDER + [str(blend), "--python-exit-code", "1"] + script + ["--"] + list(args), check=True)


run(SRC, ["--python", str(ROOT / "tools/harlequin_refit/prep.py"), "--python", str(ROOT / "tools/refit_to_body.py")],
    f"--map={ROOT / 'reference/game/bodies' / f'map_HUM_F_{BODY}.npz'}",
    f"--target={ROOT / 'reference/game/bodies' / BODY / f'{BODY}_reference.blend'}", f"--body={BODY}",
    "--collections=HQ_StockingItem,HQ_BootsItem,HQ_Motley,HQ_GloveItem",
    "--rigid=HQ_BootBuckle,HQ_BootZip,HQ_Hardware,HQ_Garter:11+14", "--ribbons=HQ_Straps,HQ_Garter:10",
    "--spatial=HQ_StockingItem:0.008,HQ_Motley:0.016,HQ_GloveItem:0.008", "--body-clear=HQ_StockingItem,HQ_Motley,HQ_GloveItem",
    "--carriers=HQ_BootStrap:HQ_BootUpper,HQ_BootBuckle:HQ_BootStrap,HQ_BootZip:HQ_BootUpper,HQ_Piping:HQ_Motley",
    "--untangle=HQ_Motley,HQ_Garter", "--foot=HQ_StockingItem:HQ_BootSole,HQ_BootsItem:HQ_BootSole",
    "--foot-blend=0.16,0.26", f"--foot-height={HEEL}", "--foot-clear=HQ_BootsItem:HQ_Stocking", "--rigid-scale=piece",
    "--drop=HQ_FormDrop", f"--out={OUT}",
    f"--report={ROOT / 'projects/harlequin/review' / SUFFIX.replace('gno', 'gnome') / 'stageC-refit.json'}")
SEAT = ["--python", str(ROOT / "tools/seat_hardware_clusters.py")]
for ride in ("HQ_Straps:0.003,0.030", "HQ_Garter:0.003,0.015"):
    run(OUT, SEAT, f"--source={SRC}", "--parts=HQ_Hardware", "--on=HQ_Straps", "--clear=HQ_Straps,HQ_Garter,HQ_Motley",
        "--keep", f"--ride={ride}", "--save")
run(OUT, ["--python", str(ROOT / "tools/recut_openings_to_plane.py")], "--piece=HQ_Glove", "--floor=0.00025", "--save")
run(OUT, ["--python", str(ROOT / "tools/harlequin_refit/split_flat_uv_quads.py")], "--piece=HQ_Glove", "--save")
run(OUT, ["--python", str(ROOT / "tools/harlequin_refit/post.py")])
# tools/harlequin_refit/carry_gusset.py (stage F, 2026-12-17): tried, the tongue stayed; not run
if BODY == "GNO_F":                     # stockings cut shorter, suspender lowered with them (gnome plan §12, the user)
    run(OUT, ["--python", str(ROOT / "tools/harlequin_refit/lower_suspender.py")], f"--body={BODY}", "--save")
run(OUT, ["--python", str(ROOT / "tools/skin_harlequin_boots.py")], f"--body={BODY}", "--save")
NECK = {"GNO_F": ("reference/game/workbench/build-harlequin-gno/neck.npz", "1.062")}[BODY]   # stage A, gnome plan §8
run(OUT, ["--python", str(ROOT / "tools/create_harlequin_choker.py")], f"--body={BODY}", f"--neck={NECK[0]}",
    f"--band-z={NECK[1]}", "--oval=1", f"--report=projects/harlequin/review/{SUFFIX.replace('gno', 'gnome')}/stageD-choker.json", "--save")
run(OUT, ["--python", str(ROOT / "tools/harlequin_refit/choker_uvs.py")], "--save")   # Body Type 1's UVs (stage F)
run(OUT, ["--python", str(ROOT / "tools/skin_harlequin_motley.py")], f"--body={BODY}",
    f"--report=projects/harlequin/review/{SUFFIX.replace('gno', 'gnome')}/stageE-motley-skin.json", "--save")
run(OUT, ["--python", str(ROOT / "tools/skin_harlequin_glove.py")], f"--body={BODY}", "--save")
