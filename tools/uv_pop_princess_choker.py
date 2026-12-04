"""Pop Princess Outfit, stage 5: UVs for the Choker and Navel Bar item's one atlas (HUM_F).

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/uv_pop_princess_choker.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>]
  python tools/uv_pop_princess_choker.py --draw <layout.json> <png>     (the islands coloured by group)

Run after tools/create_pop_princess_choker.py and tools/skin_pop_princess_choker.py. Changes the UV maps of PP_Choker and
PP_NavelBar and their face attribute PP_UVGroup (GROUPS order) only.

- PP_Choker is a grid (create script: N columns round from the throat toward the wearer's left, ROWS rows bottom to top),
  so nothing is unwrapped: u runs round the band by the arc length of its middle row, v up it by its mean height, both at
  D texels a millimetre. The band is cut into STRIPS strips of equal arc length, the first centred on the throat, so the
  throat and the nape carry no seam. The lace is drawn at stage 6 by arc length from the throat (each strip's `s0` in the
  report), past each strip's ends into the margin, so the pattern runs on across the cuts.
- PP_NavelBar (two balls, the bar and the stub) is plain metal: smart-projected and packed into the room under the strips at
  METAL_D of the band's density.
- Map: 2048, one set [mine]. A photo-mode close-up of the neck shows about 10 texels a millimetre on a 1080p screen
  [mine, a 100 mm neck across the screen's height]; 23.5 is about twice that, and four strips fill the width.
"""
import json
import math
import sys
from pathlib import Path

GROUPS = ["lace", "metal"]
GROUP_COLOURS = {"lace": (60, 60, 70), "metal": (190, 190, 200)}

if "--draw" in sys.argv:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
    import uvdraw
    i = sys.argv.index("--draw")
    uvdraw.draw(sys.argv[i + 1], sys.argv[i + 2], GROUP_COLOURS)
    sys.exit(0)

import bpy  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SIZE = int(OPT.get("size", 2048))
MARGIN_PX = int(OPT.get("margin", 8))          # [mine; the Aerobics bands']
D = float(OPT.get("density", 23.5))            # texels a millimetre on the band [mine, see above]
METAL_D = float(OPT.get("metal", 0.35))        # the bar's density against the band's [mine: plain silver, no detail; 8 a mm, a 6 mm ball 150 round]
STRIPS = int(OPT.get("strips", 4))
N, ROWS = 192, 7                               # tools/create_pop_princess_choker.py
CHOKER, BAR = "PP_Choker", "PP_NavelBar"
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess-choker/review/stage5-uv.json"))
LAYOUT = Path(OPT.get("layout", ROOT / "reference/game/workbench/build-pop-princess-choker/layout.json"))

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
ch, nb = bpy.data.objects[CHOKER], bpy.data.objects[BAR]
cm = ch.data
assert len(cm.vertices) == N * ROWS and len(cm.polygons) == N * (ROWS - 1), "PP_Choker is not the create script's grid"
P = np.array([tuple(ch.matrix_world @ v.co) for v in cm.vertices]).reshape(N, ROWS, 3)


def attribute(me, name):
    return me.attributes.get(name) or me.attributes.new(name, "INT", "FACE")


# ------------------------------------------------------------------------------------------------ the band
mid = P[:, ROWS // 2]
step = np.linalg.norm(np.roll(mid, -1, 0) - mid, axis=1)          # column i to i + 1
s = np.concatenate([[0.0], np.cumsum(step)])                      # arc from the throat (column 0), s[N] = all round
L = float(s[-1])
H = float(np.mean([np.linalg.norm(np.diff(P[i], axis=0), axis=1).sum() for i in range(N)]))
cuts = [int(np.argmin(np.abs(s[:N] - L * (2 * k + 1) / (2 * STRIPS)))) for k in range(STRIPS)]
starts = [cuts[-1] - N] + cuts[:-1]                               # strip k runs from column starts[k] to cuts[k]


def col_arc(c):
    """Arc of column c (may be negative or >= N), from the throat, continuous."""
    return s[c % N] + L * math.floor(c / N)


strips = [dict(first=starts[k], last=cuts[k], s0=float(col_arc(starts[k])),
               length=float(col_arc(cuts[k]) - col_arc(starts[k]))) for k in range(STRIPS)]
for f, poly in enumerate(cm.polygons):                             # the create script's face order
    i = f // (ROWS - 1)
    assert {v // ROWS for v in poly.vertices} == {i, (i + 1) % N}, f"face {f} is not column {i}'s"


# the faces of each strip: face f joins column i (= f // (ROWS - 1)) to i + 1 and row j to j + 1
uvd = cm.uv_layers.active.data

y = MARGIN_PX
for k, st in enumerate(strips):
    a, b = st["first"], st["last"]
    faces = []
    for c in range(a, b):
        i = c % N
        faces += [i * (ROWS - 1) + j for j in range(ROWS - 1)]
    st["faces"] = faces
    st["at"] = (MARGIN_PX, y)
    st["px"] = (math.ceil(st["length"] * 1000 * D), math.ceil(H * 1000 * D))
    y += st["px"][1] + MARGIN_PX
for st in strips:
    a, b = st["first"], st["last"]
    x0, y0 = st["at"]
    for f in st["faces"]:
        poly = cm.polygons[f]
        i = f // (ROWS - 1)
        c_lo = next(c for c in range(a, b) if c % N == i)              # this face's column in the strip's own numbering
        for li in poly.loop_indices:
            vi = cm.loops[li].vertex_index
            ci, j = divmod(vi, ROWS)
            c = c_lo if ci == i else c_lo + 1
            u = (col_arc(c) - st["s0"]) * 1000 * D
            v = j / (ROWS - 1) * H * 1000 * D
            uvd[li].uv = ((x0 + u) / SIZE, (y0 + v) / SIZE)


def wind(me, fi, uvdata):
    p = [uvdata[li].uv for li in me.polygons[fi].loop_indices]
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))


flip = wind(cm, strips[0]["faces"][0], uvd) < 0
if flip:                                                           # the faces wind the other way: run u right to left
    for st in strips:
        x0, _ = st["at"]
        w = st["length"] * 1000 * D
        for f in st["faces"]:
            for li in cm.polygons[f].loop_indices:
                q = uvd[li].uv
                q.x = (x0 + w - (q.x * SIZE - x0)) / SIZE
band_bottom = y                                                    # px from the bottom of the map
assert band_bottom <= SIZE, f"the strips need {band_bottom} px"
attribute(cm, "PP_UVGroup").data.foreach_set("value", [GROUPS.index("lace")] * len(cm.polygons))

# ------------------------------------------------------------------------------------------------ the bar
bm_ = nb.data
bpy.context.scene.tool_settings.use_uv_select_sync = True
for o in bpy.context.view_layer.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = nb
nb.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.02, shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
nb.select_set(False)
# the packed islands fill 0..1; scale them to METAL_D of the band's density and put them under the strips
area3 = sum(p.area for p in bm_.polygons)
buv = bm_.uv_layers.active.data
areauv = sum(abs(0.5 * sum(buv[l0].uv[0] * buv[l1].uv[1] - buv[l1].uv[0] * buv[l0].uv[1]
                           for l0, l1 in zip(p.loop_indices, list(p.loop_indices[1:]) + [p.loop_indices[0]])))
             for p in bm_.polygons)
scale_px = METAL_D * D * 1000 * math.sqrt(area3 / areauv)          # px per UV unit of the packed square
room = SIZE - band_bottom - MARGIN_PX
assert scale_px <= room, f"the bar's square needs {scale_px:.0f} px, {room} left"
bx, by = MARGIN_PX, band_bottom
for l in buv:
    l.uv = ((bx + l.uv[0] * scale_px) / SIZE, (by + l.uv[1] * scale_px) / SIZE)
attribute(bm_, "PP_UVGroup").data.foreach_set("value", [GROUPS.index("metal")] * len(bm_.polygons))

# ------------------------------------------------------------------------------------------------ the gate
info = {CHOKER: {"strips": [dict(first_column=st["first"], last_column=st["last"], s0_mm=round(st["s0"] * 1000, 2),
                                 length_mm=round(st["length"] * 1000, 2), at_px=list(st["at"]), size_px=list(st["px"]))
                            for st in strips],
                 "round_mm": round(L * 1000, 2), "height_mm": round(H * 1000, 2), "u_runs": "-s" if flip else "+s",
                 "texels_per_mm": D},
        BAR: {"square_px": round(scale_px, 1), "at_px": [bx, by], "texels_per_mm": round(METAL_D * D, 2)}}
rep, layout = ul.uv_report([ch, nb], {CHOKER: len(cm.polygons), BAR: len(bm_.polygons)},
                           {CHOKER: {i: "lace" for i in range(len(cm.polygons))}, BAR: {i: "metal" for i in range(len(bm_.polygons))}},
                           SIZE, MARGIN_PX, {"lace": 1.0, "metal": METAL_D}, info=info,
                           label=lambda n: {CHOKER: "choker", BAR: "navel bar"}[n])
keys = ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left", "flipped_right",
        "loops_outside_0_1", "stretched_islands")
print("OUT report", json.dumps({k: rep.get(k) for k in keys}))
print("OUT groups", json.dumps(rep["groups"]))
print("OUT strips", json.dumps(info[CHOKER]))
print("OUT bar", json.dumps(info[BAR]))
GATE = ("left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left", "loops_outside_0_1")
winds = {o.name: ul.uv_winding(o, side=lambda c: True) for o in (ch, nb)}
print("OUT winding against the majority", winds)
print("OUT gate", "FAIL" if any(rep[k] for k in GATE) or any(winds.values()) else "pass")
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
LAYOUT.parent.mkdir(parents=True, exist_ok=True)
LAYOUT.write_text(json.dumps(layout), encoding="utf-8")
if "preview" in OPT:
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
