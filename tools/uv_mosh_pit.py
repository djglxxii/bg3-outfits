"""Mosh Pit stage 5 (rebuilt 2026-11-29): the texture layout of one item, each piece cut where the real thing is sewn.

One item is one atlas (references/uv-layout.md). Every face is laid out on its own: nothing is mirrored yet, so a mark
drawn on one side never shows on the other [mine; mirrored boots would double their density].
Seams, per piece:
- the shorts: between their four sewing panels (MP_Panel, from the shell's own columns: centre front and back, side
  seams, inseams), and round their turned edges;
- the crop top: front from back along the side and shoulder (the tube's own columns), and round its turned edge;
- a boot's upper: the shaft from the foot at 12.5 cm, the foot's front from its back at the sides, the shaft up its
  back, and round the turned top, the inside and the tongue;
- the glove: the forearm up its inner line; the hand in pieces by angle (to cut properly later);
- everything else: along its sharp edges (a strap's faces from its sides), then whatever is still not a flat disc is
  opened along its back.
Groups set how many texels a face gets against the visible cloth [all mine]: main 1.0, art (the emblems' faces) 1.5,
trim 0.8, metal 0.6, threads 0.7, inner (turned edges, insides, undersides, walls) 0.4.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/uv_mosh_pit.py -- --item=top|wraps|boots [--size=4096] [--save]
  python tools/uv_mosh_pit_draw.py <item>      (the atlas picture, with the system Python)
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
ITEM, SIZE, SAVE = opt.get("item", "top"), int(opt.get("size", "4096")), "--save" in ARGS
MARGIN = 8
T0 = time.time()
H0 = 0.0068
COLL = dict(top="MP_Top", wraps="MP_Wraps", boots="MP_Boots")[ITEM]
objs = list(bpy.data.collections[COLL].objects)
rig = bpy.data.objects["Armature"]
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
DENSITY = dict(main=1.0, art=1.5, trim=0.8, metal=0.6, threads=0.7, inner=0.4)
SHARP = math.radians(55.0)
# Long straps, cut across about every 24 cm: faces per length. A strap's faces are stored station by station along it
# (4 across its face and its 2 side walls), 4 mm a station for the wraps and 5 mm for the belt. Uncut, the two wound
# strips (1.3 and 1.2 m) lay corner to corner and left most of the wraps' atlas empty.
LONG = {"MP_ArmWrapDark": 360, "MP_ArmWrapLight": 360, "MP_CrossWrap": 360, "MP_ThighTapes": 360, "MP_Belt": 288}

# which group a face is in: by piece, then by its region tag
PIECE = {"MP_Buckle": "metal", "MP_ArmBuckle": "metal", "MP_BootBuckles": "metal", "MP_Bangles": "metal",
         "MP_TopThreads": "threads", "MP_Fringe": "threads", "MP_RipThreads": "threads",
         "MP_Yoke": "trim", "MP_PocketEdges": "trim", "MP_CoinPocket": "trim", "MP_Fly": "trim", "MP_Loops": "trim"}
INNER_TAGS = {4, 5, 23, 41, 81, 82, 84}                          # turned edges, insides, the tread
WALL_TAGS = {11, 13, 15, 17, 19, 31, 51, 52}                     # side walls of raised pieces, an emblem's rim and back
ART_TAGS = {50}


def group_of(name, t):
    if t in ART_TAGS:
        return "art"
    if t in INNER_TAGS or t in WALL_TAGS:
        return "inner"
    return PIECE.get(name, "main")


def sharp_seams(faces):
    fs = set(faces)
    out = set()
    for e in {e for f in faces for e in f.edges}:
        lf = [f for f in e.link_faces if f in fs]
        if len(lf) == 2 and lf[0].normal.angle(lf[1].normal, 0.0) > SHARP:
            out.add(e)
    return out


def between(faces, part):
    """Edges between faces whose `part` differs."""
    fs = set(faces)
    val = {f: part(f) for f in faces}
    return {e for f in faces for e in f.edges if len([g for g in e.link_faces if g in fs]) == 2
            and len({val[g] for g in e.link_faces if g in fs}) == 2}


def layout_for(name):
    def fn(bm, faces, co, tag):
        t = (lambda f: f[tag]) if tag is not None else (lambda f: 0)
        groups = {f.index: group_of(name, t(f)) for f in faces}
        seams = between(faces, lambda f: (groups[f.index], t(f)))
        smart = []
        if name == "MP_Cutoffs":
            pan = bm.faces.layers.int["MP_Panel"]
            seams |= between(faces, lambda f: f[pan] if groups[f.index] == "main" else -1)
        elif name == "MP_CropTop":
            seams |= between(faces, lambda f: (f.calc_center_median().y > -0.012) if groups[f.index] == "main" else None)
        elif name == "MP_BootUpper":
            def part(f):
                if groups[f.index] != "main":
                    return None
                c = f.calc_center_median()
                if c.z + H0 > 0.125:
                    return "shaft"
                return "vamp" if c.y > -0.02 else "counter"
            seams |= between(faces, part)
        elif name == "MP_Glove":
            e_, w_ = J("Elbow_R"), J("Wrist_R")
            ax = (w_ - e_)
            smart = [f for f in faces if (f.calc_center_median() - e_).dot(ax) / ax.dot(ax) > 0.97]
        else:
            seams |= sharp_seams(faces)
            if name in LONG:                                     # a strap over a metre long sets the whole atlas's scale:
                seams |= between(faces, lambda f: f.index // LONG[name])   # cut it across into lengths that pack
        rest = [f for f in faces if f not in set(smart)]
        cuts, odd = ul.cut_each(rest, seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
        return groups, seams, smart, dict(still_not_discs=len(odd), straight=[22, 44])    # thread cards: laid as straight strips
    return fn


laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "MP_Region", DENSITY)
ul.pack_item(objs, laid, SIZE, MARGIN)
unflipped = {}
for o in objs:                                                   # a quad or a clipped cell that is concave in UV exports a
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)     # flipped triangle: move its reflex corner (uvlib.unflip)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)   # (0, 0): every face unique
out = ROOT / "projects/mosh-pit/review"
out.mkdir(parents=True, exist_ok=True)
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
(ROOT / f"reference/game/workbench/build-mosh-pit-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
gate = {k: report.get(k) for k in ("left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left",
                                   "flipped_right", "loops_outside_0_1")}
print("OUT gate", json.dumps(gate, default=str))
print("OUT stretched_islands", json.dumps(report.get("stretched_islands"), default=str)[:600])
print("OUT groups", json.dumps(report.get("groups"), default=str)[:900])
print("OUT pieces", json.dumps({n: (v.get("islands"), v.get("still_not_discs"), v.get("smart_faces")) for n, v in info.items()}, default=str))
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
