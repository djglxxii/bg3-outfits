"""Aerobics Instructor Outfit, stage 5: the UV gate for the Headband and Wristbands item's one 2048 set (plan §13,
§14, §16).

The UVs come from the bands' own grid in tools/create_aerobics_sweatbands.py, so nothing is unwrapped here:
- u runs round each band at TEXELS (3,300) per metre of its outer face's middle row; v runs round the
  cross-section (inner face, rounded edge, outer face, rounded edge) by arc length at the same density.
- seams: the headband's ring is cut at the back of the head, the wristbands' on the palm side of the wrist; the
  cross-section's at the middle of the inner face, against the skin or the hair.
- the headband is one strip along the top of the map; the wristbands share one block below it (meshlib.pair order:
  the left band's faces, then the same faces mirrored), as the plan has them.
This script tags each face's group in the face attribute AER_UVGroup (GROUPS order) for the texture stage: the
outer face, the rounded edges and the inner face. Each row of the grid (one step round the cross-section, all the
way round the band) takes the group most of its faces get from their normal against the direction out from the
band's axis (the headband's vertical axis through the middle of its outline, the wristband's forearm axis): the
headband rises and falls round the head, so face by face the threshold misread some edge faces. Then it runs
the gate (uvlib.uv_report) on the left faces and checks the mirrored right band copies them, measures the margins
between the blocks and the map's edges, and writes the layout for drawing.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/uv_aerobics_sweatbands.py -- [--save] [--report=<json>] [--layout=<json>]
  python tools/uv_aerobics_sweatbands.py --draw <layout.json> <png>     (the faces coloured by group)

Changes only the AER_UVGroup attribute; weights, geometry and UVs are untouched. --save saves the workbench.
"""
import json
import sys
from pathlib import Path

GROUPS = ["outer", "edge", "inner"]
GROUP_COLOURS = {"outer": (226, 72, 140), "edge": (240, 150, 190), "inner": (70, 110, 200)}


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
from mathutils import Vector  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
COLUMNS = {"AER_Headband": 96, "AER_Wristband": 48}  # segments round each band (create_aerobics_sweatbands.py)
SIZE, MARGIN_PX = 2048, 8                      # plan §13.3 (one 2048 set); margin [mine, the leotard's]
DENSITY = dict(outer=1.0, edge=1.0, inner=1.0)  # one strip per band at one density (stage 3)
PIECES = ["AER_Headband", "AER_Wristband"]
REPORT = Path(OPT.get("report", ROOT / "projects/aerobics-sweatbands/review/stage5-uv.json"))
LAYOUT = Path(OPT.get("layout", ROOT / "reference/game/workbench/build-aerobics-sweatbands/layout.json"))

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects["Armature"]
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for o in bpy.data.collections["AER_Sweatbands"].objects if o.type == "MESH"}
assert coll == set(PIECES), f"piece list and collection differ: {sorted(coll ^ set(PIECES))}"


def head(bone):
    return rig.matrix_world @ rig.data.bones[bone].head_local


def outward_fn(o):
    """Per face centre (world), the unit direction out from the band's axis."""
    if o.name == "AER_Headband":
        V = [o.matrix_world @ v.co for v in o.data.vertices]
        cx = (min(p.x for p in V) + max(p.x for p in V)) / 2
        cy = (min(p.y for p in V) + max(p.y for p in V)) / 2
        return lambda c: Vector((c.x - cx, c.y - cy, 0)).normalized()
    axes = {s: (head(f"Wrist_{s}"), (head(f"Wrist_{s}") - head(f"Elbow_{s}")).normalized()) for s in "LR"}

    def out(c):
        w, a = axes["L" if c.x > 0 else "R"]
        d = c - w
        return (d - a * d.dot(a)).normalized()
    return out


SPEC, FACE_GROUP, INFO = {}, {}, {}
for o in objs:
    me = o.data
    n = len(me.polygons)
    SPEC[o.name] = n // 2 if o.name == "AER_Wristband" else n
    out = outward_fn(o)
    N = o.matrix_world.to_3x3().inverted().transposed()
    ni = COLUMNS[o.name]
    sides = 2 if o.name == "AER_Wristband" else 1
    assert n % (ni * sides) == 0, f"{o.name}: {n} faces is not {sides} x {ni} columns of rows"
    nj = n // (ni * sides)                           # faces are side * ni * nj + i * nj + j (assign_uvs's order)
    votes = [[0, 0, 0] for _ in range(nj)]
    for p in me.polygons:
        c = o.matrix_world @ p.center
        d = (N @ p.normal).normalized().dot(out(c))
        votes[p.index % nj][0 if d > 0.7 else 2 if d < -0.7 else 1] += 1
    row = [max(range(3), key=lambda k: v[k]) for v in votes]
    vals = [row[p.index % nj] for p in me.polygons]
    INFO[o.name] = {"rows": nj, "row_groups": "".join("oei"[g] for g in row),
                    "row_vote_unanimous": sum(1 for v in votes if max(v) == sum(v))}
    attr = me.attributes.get("AER_UVGroup") or me.attributes.new("AER_UVGroup", "INT", "FACE")
    attr.data.foreach_set("value", vals)
    FACE_GROUP[o.name] = {i: GROUPS[vals[i]] for i in range(SPEC[o.name])}
    INFO[o.name].update({"faces": n, "laid": SPEC[o.name],
                         "by_group": {g: vals.count(k) for k, g in enumerate(GROUPS)}})

    uv = me.uv_layers.active.data                    # each block's bounds in pixels, laid faces only
    us = [uv[li].uv.x for p in me.polygons[:SPEC[o.name]] for li in p.loop_indices]
    vs = [uv[li].uv.y for p in me.polygons[:SPEC[o.name]] for li in p.loop_indices]
    INFO[o.name]["block_px"] = [round(min(us) * SIZE, 1), round(min(vs) * SIZE, 1), round(max(us) * SIZE, 1),
                                round(max(vs) * SIZE, 1)]
    if o.name == "AER_Wristband":                    # the right band's UVs are the left's, face for face
        nl = SPEC[o.name]
        worst = 0.0
        for k in range(nl):
            a = sorted(tuple(uv[li].uv) for li in me.polygons[k].loop_indices)
            b = sorted(tuple(uv[li].uv) for li in me.polygons[nl + k].loop_indices)
            worst = max(worst, max(abs(x - y) for pa, pb in zip(a, b) for x, y in zip(pa, pb)))
        INFO[o.name]["right_copies_left_max_px"] = round(worst * SIZE, 4)

report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda n: n[4:])
hb, wb = INFO["AER_Headband"]["block_px"], INFO["AER_Wristband"]["block_px"]
report["gaps_px"] = {"headband_to_map_edges": [round(hb[0], 1), round(hb[1], 1), round(SIZE - hb[2], 1),
                                               round(SIZE - hb[3], 1)],
                     "wristbands_to_map_edges": [round(wb[0], 1), round(wb[1], 1), round(SIZE - wb[2], 1),
                                                 round(SIZE - wb[3], 1)],
                     "between_blocks_vertically": round(max(hb[1] - wb[3], wb[1] - hb[3]), 1)}
print("OUT gate", json.dumps({k: v for k, v in report.items() if k not in ("pieces", "overlap_pairs")}))
for name, info in INFO.items():
    print("OUT", name, json.dumps(info))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
LAYOUT.parent.mkdir(parents=True, exist_ok=True)
LAYOUT.write_text(json.dumps(layout), encoding="utf-8")
print("OUT report", REPORT, "layout", LAYOUT)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
