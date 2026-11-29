"""Sock Hop Outfit, stage 5: UVs for the shoes and socks item's one texture set (HUM_F, projects/sock-hop-shoes).

Both feet share the atlas, as vanilla HUM_F footwear and the Dorothy and Aerobics shoes do: each piece lays out its left half
(faces 0..nl-1: tools/create_sock_hop_shoes.py builds left first and meshlib.pair mirrors) and the right half copies those UVs
face for face (uvlib.mirror_uvs). The buckle is on the outer side of both feet, so nothing is one-sided. The reshaped leg
(SH_Leg_Skin) keeps the body's UVs: it reads the body's maps (material.json skin_suffix).

Seams, as the shoe and sock are made (references/uv-layout.md):
- upper: one patent shell from the sole line to the bound edge, the edge's bead with it (one surface, as a bound edge is
  turned over the cut); the facing turned in under it (lining) apart along the rim; both cut at the centre back, where a
  Mary Jane's quarters are sewn. The facing is a two-row grid: laid straight.
- sole: the platform's welt and sidewall (one moulding) apart from the footbed and the outsole; the side cut at the back of
  the heel seat and the tip of the toe along one station column of the sweep (two half rings, as the Aerobics and Dorothy
  soles). The block heel's sides apart from its top (pressed under the sole: hidden) and its top-lift (side band and
  tread), the sides cut down the middle of the breast, which faces the arch's shadow.
- strap: its top, side walls and end caps are already apart (hard edges); the top and walls laid straight.
- buckle: smart projection (a frame with two openings; metal).
- sock: the foot, the folded cuff and the lace ruffle, each a knitted or lace tube, cut at the centre back; the cuff and the
  ruffle are grids, laid straight, so ribs and scallops run square. The ruffle is lace gathered at its top: laid at its hem's
  length (uvlib.straighten fit="longest"), so the scallops along the hem stay round and the top edge takes the gathering. Their islands turn so the vertical runs up the map
  (uvlib.orient_islands) and keep that angle in the pack.

Relative texel density per group [mine]: patent upper and strap, sole and heel sides, the sock's knit 1.0; the lace 1.5 (its
holes and scallops are alpha cut-outs, which need sharp edges); the facing 0.5 (inside the bound edge); the outsole and the
heel's tread 0.4 (Dorothy's underside 0.5); the buckle 0.6 (Dorothy's metal); the footbed and the heel's top 0.1 (never seen).
The map size and margin are set by --size (2048 default, 8 px; 4096 takes 16 px).

The face attribute SH_UVGroup records each face's group (GROUPS order) for the texture stage. Changes only the UV map,
seams and that attribute; weights and geometry are untouched. Rerun after the create and skin scripts.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/uv_sock_hop_shoes.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>] [--size=2048]
  blender.cmd ... --python tools/uv_sock_hop_shoes.py -- --check [--report=<json>]   (the gate on the saved UVs)
  python tools/uv_sock_hop_shoes.py --draw <layout.json> <png>     (the islands coloured by group)

--preview saves a copy of the laid-out scene (uv-layout.md: copy it over the workbench on approval).
"""
import json
import sys
from pathlib import Path

GROUPS = ["patent", "lining", "sole", "tread", "metal", "knit", "lace", "hidden"]
GROUP_COLOURS = {"patent": (60, 60, 70), "lining": (150, 120, 90), "sole": (120, 160, 200), "tread": (70, 100, 140),
                 "metal": (220, 180, 80), "knit": (235, 235, 240), "lace": (240, 120, 170), "hidden": (90, 200, 120)}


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
SIZE = int(OPT.get("size", 2048))
MARGIN_PX = 8 * SIZE // 2048                   # the Aerobics footwear's 8 px at 2048 [mine]
DENSITY = dict(patent=1.0, lining=0.5, sole=1.0, tread=0.4, metal=0.6, knit=1.0, lace=1.5, hidden=0.1)   # [mine]
SEAM_PEN = 30                                  # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
Z_BIN = 0.002
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-shoes/review/stage5-uv.json"))
REGIONS = dict(upper=90, collar=91, facing=92, edge=93, footbed=94, outsole=95, heel=96, toplift=97, strap=98, buckle=99,
               sock=100, cuff=101, lace=102, welt=103, keeper=104, sidewall=105)   # create_sock_hop_shoes.py's
SOLE_BANDS = ["welt"] * 3 + ["sidewall"] * 6   # create_sock_hop_shoes.py: the sole's profile spans
PIECES = ["SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"]
COLL, SKIN = "SH_ShoesItem", "SH_Leg_Skin"
GRAIN = {"SH_Sock"}                            # islands keep the knit's and the lace's vertical up the map


# ----------------------------------------------------------------------------------- per piece
def upper_layout(bm, laid, co, tag):
    groups = {f.index: "lining" if f[tag] == REGIONS["facing"] else "patent" for f in laid}
    seams = ul.group_seams(laid, groups, tag, joined=[(REGIONS["upper"], REGIONS["collar"])])
    n_rim = len(seams)
    cut, odd = ul.cut_each(laid, seams, co, by_point=(tag, {REGIONS["facing"]}), weight=SEAM_PEN, z_bin=Z_BIN)
    seams |= cut
    return groups, seams, {f for comp in odd for f in comp}, dict(rim_edges=n_rim, back_cut_edges=len(cut),
                                                                  back_cut_x_mm=ul.cut_x_mm(co, cut), not_discs=len(odd),
                                                                  straight=[REGIONS["facing"]])


def sole_layout(bm, laid, co, tag):
    """The sweep's side first, station by station (SOLE_BANDS per station), then the footbed and the underside caps, then
    the block heel (shoelib.build_heel, as create_sock_hop_shoes.py calls it: its side rings, its top cap, the top-lift's fan)."""
    side, cols, si = ul.sole_ring_cuts(laid, tag, [REGIONS[b] for b in SOLE_BANDS], span=4)
    groups = {}
    heel_faces = []
    for i, f in enumerate(laid):
        t = f[tag]
        if i < side:
            groups[f.index] = "sole"
        elif t == REGIONS["footbed"]:
            groups[f.index] = "hidden"
        elif t == REGIONS["outsole"]:
            groups[f.index] = "tread"
        elif t == REGIONS["heel"]:
            heel_faces.append(f)
            groups[f.index] = "hidden" if f.normal.z > 0.5 else "sole"         # its top cap, pressed under the sole
        elif t == REGIONS["toplift"]:
            heel_faces.append(f)
            groups[f.index] = "sole" if abs(f.normal.z) < 0.5 else "tread"    # the top-lift's side band, its tread
        else:
            raise AssertionError(f"sole face {i}: region {t}")
    seams = ul.group_seams(laid, groups, tag, joined=[(REGIONS["welt"], REGIONS["sidewall"])])
    seams |= cols
    sole_faces = [f for f in laid if f not in set(heel_faces)]
    cut_s, odd_s = ul.cut_each(sole_faces, seams, co, weight=SEAM_PEN, z_bin=Z_BIN)
    seams |= cut_s
    cut_h, odd_h = ul.cut_each(heel_faces, seams, co, front=True, weight=SEAM_PEN, z_bin=Z_BIN)
    seams |= cut_h
    odd = odd_s + odd_h
    return groups, seams, {f for comp in odd for f in comp}, dict(
        si, sole_extra_cuts=len(cut_s), heel_breast_cut_edges=len(cut_h),
        heel_breast_cut_x_mm=ul.cut_x_mm(co, cut_h), not_discs=len(odd))


def strap_layout(bm, laid, co, tag):
    groups = {f.index: "patent" for f in laid}
    return groups, set(), set(), dict(components=len(ul.components(laid, set())), straight=[REGIONS["strap"]])


def buckle_layout(bm, laid, co, tag):
    return {f.index: "metal" for f in laid}, set(), set(laid), {}


def sock_layout(bm, laid, co, tag):
    groups = {f.index: "lace" if f[tag] == REGIONS["lace"] else "knit" for f in laid}
    seams = ul.group_seams(laid, groups, tag)
    cut, odd = ul.cut_each(laid, seams, co, weight=SEAM_PEN, z_bin=Z_BIN)
    seams |= cut
    return groups, seams, {f for comp in odd for f in comp}, dict(back_cut_edges=len(cut), back_cut_x_mm=ul.cut_x_mm(co, cut),
                                                                  not_discs=len(odd),
                                                                  straight=[REGIONS["cuff"], REGIONS["lace"]])


LAYOUT = {"SH_ShoeUpper": upper_layout, "SH_ShoeSole": sole_layout, "SH_ShoeStrap": strap_layout,
          "SH_ShoeBuckle": buckle_layout, "SH_Sock": sock_layout}


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
assert coll == set(PIECES) | {SKIN}, f"piece list and collection differ: {sorted(coll ^ (set(PIECES) | {SKIN}))}"
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"

SPEC = {o.name: ul.split_spec(o) for o in objs}
LAID = {o.name: list(range(SPEC[o.name])) for o in objs}
FACE_GROUP, INFO = {}, {}

if "--check" in ARGS:                            # the gate on the saved UVs, nothing laid out (uv-layout.md: re-gate)
    for o in objs:
        vals = [0] * len(o.data.polygons)
        o.data.attributes["SH_UVGroup"].data.foreach_get("value", vals)
        FACE_GROUP[o.name] = {i: GROUPS[vals[i]] for i in LAID[o.name]}
    report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda n: n[3:])
    print("OUT check", json.dumps({k: v for k, v in report.items() if k != "pieces"}))
    if "report" in OPT:
        Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    sys.exit(0)

for o in objs:
    INFO.setdefault(o.name, {})["split"] = SPEC[o.name]
FACE_GROUP, INFO = ul.lay_out(objs, LAID, LAYOUT, "SH_Region", DENSITY, grain=GRAIN, info=INFO,
                              straight_fit=lambda region: "longest" if region == REGIONS["lace"] else "mean")
ul.pack_item(objs, LAID, SIZE, MARGIN_PX)       # every island of the item in one square; the sock's may not rotate
ul.mirror_item(objs, SPEC, FACE_GROUP, GROUPS, "SH_UVGroup", INFO)   # unflip, the right halves, the group attribute

if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[3:])
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
for name, info in report["pieces"].items():
    print("OUT piece", name, info)
REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT report written", REPORT)
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
