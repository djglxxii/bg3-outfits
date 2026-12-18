"""Dojo Outfit: the blind tailor dress's panels as the game's simulated cloth (build sheet version 5, approved by the
user 2026-12-16: "approved. go ahead"). Run after tools/dojo_bring_in.py and tools/create_dojo_dress_blind.py (which
leaves the panels out of DJ_Dress), before tools/skin_dojo_dress.py:

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/create_dojo_panels.py -- [hold=.97] [ease=.25] [drawn_mm=8] [proxy_mm=16] [--save]

The panels as draped (the front panel and the two back halves sewn at centre back), cut from the bodice at the waist
seam, which the obi covers. The recipe is the close skirt's (references/cloth.md §1, §3, §5, §6; the Kunoichi
half-skirt and the Mulhorandi wrap, passed in game): held from the waist seam to HOLD, graded to free over EASE below.
- DJ_Panels, the drawn mesh: one layer of the drape re-meshed at about DRAWN_MM (the shape kept: a collapse
  decimation of MD's own triangles, no smoothing), drawn two-sided in game (`two_sided_suffix`, its name ends in
  _Skirt at export), with a rolled hem (a tube HEM_R round) on every edge below the obi, joined to it (cloth.md §5).
  COLOR_0 red 0 above the hold, 1 below where the proxy's grade reaches .25 (§4).
- DJ_Panels_Proxy: the same drape at about PROXY_MM, red graded 0 at HOLD to 1 EASE below. Hidden; exported last.
Heights are above the sole. Reports, as cloth.md §3 and §9 ask, how deep the proxy's free and graded particles and the
two rings of held ones round them lie inside the body's cloth colliders at rest, by height.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import anim_poses as ap  # noqa: E402
import cloth_colliders as cc  # noqa: E402
from cloth_cover import margin  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a and not a.startswith("--"))
TAG = OPT.get("tag", "bench-ctl")
HOLD = float(OPT.get("hold", .93))           # above the sole: at .97 (the Kunoichi half-skirt's and Mulhorandi wrap's) the last held rows lay 40.5 mm inside the colliders, at .93 23.9 (Kunoichi passed with 23.3), at .90 21.0 [measured 2026-12-16; cloth.md §3]
EASE = float(OPT.get("ease", .25))           # graded to free over this [example: the Mulhorandi wrap's rear, passed]
DRAWN_MM = float(OPT.get("drawn_mm", 8))     # [mine, build sheet v5 open point 15]
PROXY_MM = float(OPT.get("proxy_mm", 16))    # [mine, build sheet v5 open point 15]
HEM_R = float(OPT.get("hem_r", 1.0)) / 1000  # the rolled hem's radius: 2 mm across [mine]
HEM_BELOW = float(OPT.get("hem_below", 1.16))  # the hem runs on the edges below this (absolute z): the obi covers the top
PANELS = ("FrontPanel", "BackPanel")
MD = ROOT / "projects/dojo/md"
REPORT = ROOT / "projects/dojo-clothes/review/stage8-panels.json"
COLL = "DJ_Dress"


def out(*a):
    print("OUT", *a, flush=True)


if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
SOLE = min((body.matrix_world @ v.co).z for v in body.data.vertices)
BANK = ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans/[PAK]_Female_Body/_merged.lsx"
skel = ap.Skeleton("HUM_F")
sph = cc.read_bank(BANK)["36550e8b-4302-b290-954d-626f53ee7c91"]["spheres"]
at = {q["name"]: ((skel.bind[q["bone"]] @ np.array([*q["position"], 1]))[:3], q["radius"]) for q in sph}
CAPS = [(at[a["name"]], at[(b or a)["name"]]) for a, b in cc.capsules(sph)]


def in_colliders(P):
    P = np.asarray(P, float)
    return margin(np.c_[P[:, 0], P[:, 2], -P[:, 1]], CAPS)


def paint(o, red, physics):
    red = np.asarray(red, float)
    while len(o.data.color_attributes):
        o.data.color_attributes.remove(o.data.color_attributes[0])
    cols = np.zeros((len(o.data.loops), 4), np.float32)
    vi = np.empty(len(o.data.loops), np.int32)
    o.data.loops.foreach_get("vertex_index", vi)
    cols[:, 0], cols[:, 3] = red[vi], 1
    ca = o.data.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    o.data.color_attributes.active_color = ca
    o.data.color_attributes.render_color_index = o.data.color_attributes.find(ca.name)
    o.data.ls_properties.cloth = True
    o.data.ls_properties.cloth_physics = physics
    a = o.data.attributes.get("DJ_ClothFree") or o.data.attributes.new("DJ_ClothFree", "FLOAT", "POINT")
    a.data.foreach_set("value", red.astype(np.float32))


def verts(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


# the panel faces of the brought-in sheet
sheet = [tuple(float(t) for t in ln.split()[1:4]) for ln in open(MD / f"dress-{TAG}-sheet.obj") if ln.startswith("v ")]
faces = [[int(x) - 1 for x in ln.split()[1:]] for ln in open(MD / f"dress-{TAG}-sheet.obj") if ln.startswith("f ")]
fown = json.loads((MD / f"dress-{TAG}-face-owners.json").read_text())
pf = [f for f, n in zip(faces, fown) if n.startswith(PANELS)]
used = sorted({i for f in pf for i in f})
ix = {o: k for k, o in enumerate(used)}
PV = [sheet[i] for i in used]
PF = [[ix[i] for i in f] for f in pf]
EL = np.median([math.dist(PV[f[k]], PV[f[(k + 1) % 3]]) for f in PF[::7] for k in range(3)])

coll = bpy.data.collections.get(COLL)


def sheet_object(name, target_mm):
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(name)
    me.from_pydata(PV, [], PF)
    me.update()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    ratio = min(1.0, (EL * 1000 / target_mm) ** 2)
    if ratio < 1:
        mod = o.modifiers.new("dec", "DECIMATE")
        mod.decimate_type, mod.ratio = "COLLAPSE", ratio
        mod.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="dec")
    for p in o.data.polygons:
        p.use_smooth = True
    return o


dr = sheet_object("DJ_Panels", DRAWN_MM)
px = sheet_object("DJ_Panels_Proxy", PROXY_MM)
px.hide_render = True
px.hide_set(True)


def edge_len(o):
    P = verts(o)
    return float(np.median([np.linalg.norm(P[e.vertices[0]] - P[e.vertices[1]]) for e in o.data.edges]))


# the rolled hem on the drawn mesh: a tube round each open edge chain below the obi
bm = bmesh.new()
bm.from_mesh(dr.data)
bm.verts.ensure_lookup_table()
bn = {}
for e in bm.edges:
    if e.is_boundary and all(v.co.z < HEM_BELOW for v in e.verts):
        a, b = (v.index for v in e.verts)
        bn.setdefault(a, []).append(b)
        bn.setdefault(b, []).append(a)
VN = {v.index: v.normal.copy() for v in bm.verts}
CO = {v.index: np.array(v.co) for v in bm.verts}
bm.free()
chains, seen = [], set()
for s in [i for i, n in bn.items() if len(n) == 1] + list(bn):
    if s in seen:
        continue
    ch, prev, cur = [s], None, s
    seen.add(s)
    while True:
        nxt = [x for x in bn[cur] if x != prev and x not in seen]
        if not nxt:
            break
        prev, cur = cur, nxt[0]
        ch.append(cur)
        seen.add(cur)
    closed = len(ch) > 2 and ch[0] in bn[ch[-1]] and len(bn[ch[0]]) == 2
    if len(ch) > 1:
        chains.append((ch, closed))
TV, TF, SIDES = [], [], 6
for ch, closed in chains:
    pts = np.array([CO[i] for i in ch])
    base = len(TV)
    L = len(ch)
    for j, i in enumerate(ch):
        t = pts[min(j + 1, L - 1)] - pts[max(j - 1, 0)]
        if closed:
            t = pts[(j + 1) % L] - pts[j - 1]
        t /= np.linalg.norm(t)
        nn = np.array(VN[i])
        nn -= t * (nn @ t)
        nn /= np.linalg.norm(nn)
        b = np.cross(t, nn)
        for q in range(SIDES):
            f = 2 * math.pi * q / SIDES
            TV.append(tuple(pts[j] + HEM_R * (math.cos(f) * nn + math.sin(f) * b)))
    segs = L if closed else L - 1
    for j in range(segs):
        j2 = (j + 1) % L
        for q in range(SIDES):
            TF.append((base + j * SIDES + q, base + j2 * SIDES + q, base + j2 * SIDES + (q + 1) % SIDES,
                       base + j * SIDES + (q + 1) % SIDES))
    if not closed:                                           # cap the two ends
        TF.append(tuple(base + q for q in range(SIDES))[::-1])
        TF.append(tuple(base + (L - 1) * SIDES + q for q in range(SIDES)))
tube_me = bpy.data.meshes.new("DJ_Panels_Hem")
tube_me.from_pydata(TV, [], TF)
tube_me.update()
for p in tube_me.polygons:
    p.use_smooth = True
tube = bpy.data.objects.new("DJ_Panels_Hem", tube_me)
coll.objects.link(tube)
for o in bpy.context.view_layer.objects:
    o.select_set(o in (dr, tube))
bpy.context.view_layer.objects.active = dr
bpy.ops.object.join()
dr = bpy.data.objects["DJ_Panels"]
mat = bpy.data.materials.get("DJ_Dress")
for o in (dr, px):
    o.data.materials.clear()
    if mat:
        o.data.materials.append(mat)
    tags = o.data.attributes.get("DJ_Region") or o.data.attributes.new("DJ_Region", "INT", "FACE")
    tags.data.foreach_set("value", np.ones(len(o.data.polygons), np.int32))
dr["dj_stage"], px["dj_stage"] = "8", "8"
dr["dj_two_sided"] = True                     # exported under a name ending in the item's two_sided_suffix

# the cloth paint
P = verts(dr)
grade = np.clip((HOLD - (P[:, 2] - SOLE)) / EASE, 0, 1)
paint(dr, (grade >= .25).astype(float), False)
PP = verts(px)
pg = np.clip((HOLD - (PP[:, 2] - SOLE)) / EASE, 0, 1)
paint(px, pg, True)

# at rest: the free and graded cloth and two rings round it against the colliders (cloth.md §3, §9)
deep = in_colliders(PP)
ring = pg > 0
for _ in range(2):
    nb = ring.copy()
    for e in px.data.edges:
        a, b = e.vertices
        if ring[a] or ring[b]:
            nb[a] = nb[b] = True
    ring = nb
held_ring = ring & (pg == 0)
rep = dict(hold=HOLD, ease=EASE, sole=round(SOLE, 4), drawn=dict(vertices=len(P), tris=sum(len(p.vertices) - 2 for p in dr.data.polygons),
           edge_mm=round(1000 * edge_len(dr), 1), red=int((grade >= .25).sum()), hem_chains=len(chains)),
           proxy=dict(particles=len(PP), edge_mm=round(1000 * edge_len(px), 1), free=int((pg >= 1).sum()),
                      graded=int(((pg > 0) & (pg < 1)).sum())),
           inside_colliders=dict(free_graded=int((deep[pg > 0] > 0).sum()), free_graded_deepest_mm=round(1000 * max(deep[pg > 0].max(), 0), 1),
                                 held_rings=int((deep[held_ring] > 0).sum()),
                                 held_rings_deepest_mm=round(1000 * max(deep[held_ring].max() if held_ring.any() else 0, 0), 1)),
           by_height={})
for zc in (95, 90, 85, 80, 75, 70, 65, 60):
    m = np.abs(PP[:, 2] - SOLE - zc / 100) < .025
    if m.any():
        rep["by_height"][zc] = dict(inside=int((deep[m] > 0).sum()), of=int(m.sum()), deepest_mm=round(1000 * max(deep[m].max(), 0), 1),
                                    outside_median_mm=round(-1000 * float(np.median(deep[m])), 1))
out(json.dumps(rep))
REPORT.write_text(json.dumps(rep, indent=1) + "\n")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
