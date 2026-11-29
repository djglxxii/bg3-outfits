"""Mosh Pit Buckle Boots, stage 5: UVs for the boots' one texture set (HUM_F, camp boots, projects/mosh-pit-boots).

Plan 5.5 (agreed 2026-11-27): "one 4096 set, as Derethee's boots. Left and right share UVs, mirrored, as vanilla footwear
does." Each piece lays out its left half (faces 0..nl-1: tools/create_mosh_pit_boots.py and create_mosh_pit_boot_straps.py
build left first and meshlib.pair mirrors) and the right half copies those UVs face for face (uvlib.mirror_uvs). The
buckles are on the outer side of both boots, so nothing is one-sided.

Seams, as the boot is made (references/uv-layout.md):
- upper: one leather shell from the sole line to the rolled rim, the roll with it (the rim is the shaft's leather turned
  over); the facing turned in under the rim (lining, the collar's first row) apart along the roll's inner edge. Both cut
  at the centre back, where a boot's back seam runs (the shell's back line; the facing at its rearmost point). The facing
  is one row of quads round the opening: laid straight.
- sole: the welt, midsole and the outsole's wall (one strip per side) apart from the footbed and the lugged underside;
  the side cut at the back of the heel and the tip of the toe along one station column (two half rings, as the Sock Hop,
  Aerobics and Dorothy soles).
- straps: each strap's top, side walls and end caps are already apart (hard edges); the tops and walls laid straight.
- buckles: smart projection (a frame ring and a prong; metal).

Relative texel density per group [mine]: the leather shell, the straps and the sole's side 1.0; the facing 0.5 (inside the
rim; the Sock Hop shoe's); the lugged underside 0.4 (the Sock Hop shoe's tread); the buckles 0.6 (Dorothy's metal); the
footbed 0.1 (never seen). 4096 with a 16 px margin (8 px per 2048, the Aerobics footwear's).

The face attribute MP_UVGroup records each face's group (GROUPS order) for the texture stage: leather is the upper
(Leather_Primary), strap the straps and tails (Leather_Secondary), sole the side strip and tread the underside (rubber,
Cloth_Primary), lining the facing (Cloth_Secondary), metal the buckles (Metal_Primary); plan 5.3. Changes only the UV
map, seams and that attribute; weights and geometry are untouched. Rerun after the create and skin scripts.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/uv_mosh_pit_boots.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>]
  blender.cmd ... --python tools/uv_mosh_pit_boots.py -- --check [--report=<json>]   (the gate on the saved UVs)
  python tools/uv_mosh_pit_boots.py --draw <layout.json> <png>     (the islands coloured by group)

--preview saves a copy of the laid-out scene (uv-layout.md: copy it over the workbench on approval).
"""
import json
import sys
from pathlib import Path

GROUPS = ["leather", "strap", "lining", "sole", "tread", "metal", "hidden"]
GROUP_COLOURS = {"leather": (60, 60, 70), "strap": (110, 80, 140), "lining": (150, 120, 90), "sole": (120, 160, 200),
                 "tread": (70, 100, 140), "metal": (220, 180, 80), "hidden": (90, 200, 120)}


def draw(layout_path, out):
    """The atlas: each laid-out face filled with its group's colour, outlined darker (scripts/uvdraw.py)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
    import uvdraw
    uvdraw.draw(layout_path, out, GROUP_COLOURS)


if "--draw" in sys.argv:
    i = sys.argv.index("--draw")
    draw(sys.argv[i + 1], sys.argv[i + 2])
    sys.exit(0)

import bpy  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE = 4096                                    # plan 5.5
MARGIN_PX = 8 * SIZE // 2048                   # the Aerobics footwear's 8 px at 2048 [mine]
DENSITY = dict(leather=1.0, strap=1.0, lining=0.5, sole=1.0, tread=0.4, metal=0.6, hidden=0.1)   # [mine]
SEAM_PEN = 30                                  # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
REPORT = Path(OPT.get("report", ROOT / "projects/mosh-pit-boots/review/stage5-uv.json"))
REGIONS = dict(upper=60, collar=61, welt=62, midsole=63, outsole=64, footbed=65, strap=66, tail=67, buckle=68, prong=69)
SOLE_BANDS = ["welt"] * 5 + ["midsole"] * 3 + ["outsole"] * 3   # create_mosh_pit_boots.py's BANDS: the profile's spans
PIECES = ["MP_BootUpper", "MP_BootSole", "MP_BootStraps", "MP_BootBuckles"]
COLL, TAG, ATTR = "MP_Boots", "MP_Region", "MP_UVGroup"


# ----------------------------------------------------------------------------------- per piece
def upper_layout(bm, laid, co, tag):
    """The facing: the collar's row along the opening's free edge inside (shoelib.build_upper's first row, turned in
    COLLAR_FACING under the rim)."""
    laid_set = set(laid)
    facing = {f for f in laid if f[tag] == REGIONS["collar"]
              and any(len([g for g in e.link_faces if g in laid_set]) == 1 for e in f.edges)}
    groups = {f.index: "lining" if f in facing else "leather" for f in laid}
    seams = ul.group_seams(laid, groups, tag, joined=[(REGIONS["upper"], REGIONS["collar"])])
    n_rim = len(seams)
    shell = [f for f in laid if f not in facing]
    facing = [f for f in laid if f in facing]
    cut_f, odd_f = ul.disc_cuts(facing, seams, ul.seam_cost(co, ul.point_pen(facing), SEAM_PEN))
    seams |= cut_f
    cut_s, odd_s = ul.disc_cuts(shell, seams, ul.seam_cost(co, ul.line_pen(shell), SEAM_PEN))
    seams |= cut_s
    odd = odd_f + odd_s
    return groups, seams, {f for comp in odd for f in comp}, dict(
        facing_faces=len(facing), rim_edges=n_rim, facing_cut_edges=len(cut_f), facing_cut_x_mm=ul.cut_x_mm(co, cut_f),
        back_cut_edges=len(cut_s), back_cut_x_mm=ul.cut_x_mm(co, cut_s), not_discs=len(odd),
        straight_faces={f.index for f in facing})


def sole_layout(bm, laid, co, tag):
    """The sweep's side first, station by station (SOLE_BANDS per station), then the footbed and the underside caps
    (shoelib.build_sole)."""
    side, cols, si = ul.sole_ring_cuts(laid, tag, [REGIONS[b] for b in SOLE_BANDS], span=3)
    groups = {}
    for i, f in enumerate(laid):
        t = f[tag]
        if i < side:
            groups[f.index] = "sole"
        elif t == REGIONS["footbed"]:
            groups[f.index] = "hidden"
        elif t == REGIONS["outsole"]:
            groups[f.index] = "tread"
        else:
            raise AssertionError(f"sole face {i}: region {t}")
    seams = ul.group_seams(laid, groups, tag, joined=[(REGIONS["welt"], REGIONS["midsole"]),
                                                      (REGIONS["midsole"], REGIONS["outsole"])])
    seams |= cols
    cut, odd = ul.cut_each(laid, seams, co, weight=SEAM_PEN)
    seams |= cut
    return groups, seams, {f for comp in odd for f in comp}, dict(si, extra_cuts=len(cut), not_discs=len(odd))


def strap_layout(bm, laid, co, tag):
    groups = {f.index: "strap" for f in laid}
    return groups, set(), set(), dict(components=len(ul.components(laid, set())),
                                      straight=[REGIONS["strap"], REGIONS["tail"]])


def buckle_layout(bm, laid, co, tag):
    return {f.index: "metal" for f in laid}, set(), set(laid), dict(components=len(ul.components(laid, set())))


LAYOUT = {"MP_BootUpper": upper_layout, "MP_BootSole": sole_layout, "MP_BootStraps": strap_layout,
          "MP_BootBuckles": buckle_layout}


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
assert coll == set(PIECES), f"piece list and collection differ: {sorted(coll ^ set(PIECES))}"
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"

SPEC = {o.name: ul.split_spec(o) for o in objs}
LAID = {o.name: list(range(SPEC[o.name])) for o in objs}
FACE_GROUP, INFO = {}, {}
label = lambda name: name[len("MP_Boot"):]      # noqa: E731

if "--check" in ARGS:                            # the gate on the saved UVs, nothing laid out (uv-layout.md: re-gate)
    for o in objs:
        vals = [0] * len(o.data.polygons)
        o.data.attributes[ATTR].data.foreach_get("value", vals)
        FACE_GROUP[o.name] = {i: GROUPS[vals[i]] for i in LAID[o.name]}
    report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=label)
    print("OUT check", json.dumps({k: v for k, v in report.items() if k != "pieces"}))
    if "report" in OPT:
        Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    sys.exit(0)

for o in objs:
    INFO.setdefault(o.name, {})["split"] = SPEC[o.name]
FACE_GROUP, INFO = ul.lay_out(objs, LAID, LAYOUT, TAG, DENSITY, info=INFO)
ul.pack_item(objs, LAID, SIZE, MARGIN_PX)       # every island of the item in one square; leather has no grain
ul.mirror_item(objs, SPEC, FACE_GROUP, GROUPS, ATTR, INFO)   # unflip, the right halves, the group attribute

if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=label)
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
for name, info in report["pieces"].items():
    print("OUT piece", name, info)
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT report written", REPORT)
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
