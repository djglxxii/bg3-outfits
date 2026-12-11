"""Gladiatrix drapes as game cloth (user 2026-12-10, test build 1: "they look okay but move with the leg. they should fall
naturally"). Run after tools/cut_gladiatrix_ns_drapes.py and tools/skin_gladiatrix_costume.py.

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/cloth_gladiatrix_drapes.py -- [hold=.97] [ease=.25] [--save]

The recipe is the close skirt's (references/cloth.md §1, §3, §4, §6): a drape hanging close beside the thigh lies inside
the body's leg colliders, so it swings on a graded proxy held at the hip with a weak drive (the Mulhorandi wrap: held at
z .97, graded to free over 25 cm, AnimDriveSpringForce 25, passed in game).
- GX_DrapesNS, the drawn mesh (both of Larian's layers): COLOR_0 red 0 above the hold, 1 below (where the proxy's
  grade reaches .25), nothing between.
- GX_DrapesNS_Proxy: each side's outer layer alone (§5: one proxy moves both layers), its red graded from 0 at HOLD to 1
  EASE below; skinned as the drape. Exported after every drawn mesh.
Reports how deep the free cloth and the two rings round it lie inside the body's colliders at rest (§3).
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import cloth_colliders as cc  # noqa: E402
from cloth_cover import margin  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
HOLD = float(OPT.get("hold", .97))       # above the sole [the Mulhorandi wrap's; the hip plates reach 98 cm]
EASE = float(OPT.get("ease", .25))       # graded to free over this [the Mulhorandi wrap's rear, passed]
NAME, PROXY = "GX_DrapesNS", "GX_DrapesNS_Proxy"


def out(*a):
    print("OUT", *a, flush=True)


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


dr = bpy.data.objects[NAME]
P = np.array([tuple(dr.matrix_world @ v.co) for v in dr.data.vertices])
Z = P[:, 2] - SOLE
grade = np.clip((HOLD - Z) / EASE, 0, 1)
paint(dr, grade >= .25, False)

# the outer layer of each side: of a side's two islands, the one farther from the centre line
bm = bmesh.new(); bm.from_mesh(dr.data); bm.verts.ensure_lookup_table()
isl, lab = np.full(len(P), -1), 0
for v in bm.verts:
    if isl[v.index] >= 0:
        continue
    st = [v]; isl[v.index] = lab
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if isl[y.index] < 0:
                isl[y.index] = lab; st.append(y)
    lab += 1
bm.free()
R = np.hypot(P[:, 0], P[:, 1] - np.median(P[:, 1]))
keep = set()
for side in (1, -1):
    ids = [L for L in range(lab) if np.sign(P[isl == L, 0].mean()) == side]
    keep.add(max(ids, key=lambda L: R[isl == L].mean()))
old = bpy.data.objects.get(PROXY)
if old is not None:
    bpy.data.objects.remove(old, do_unlink=True)
px = dr.copy(); px.data = dr.data.copy(); px.name = px.data.name = PROXY
for c in dr.users_collection:
    c.objects.link(px)
bm = bmesh.new(); bm.from_mesh(px.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if isl[v.index] not in keep], context="VERTS")
bm.to_mesh(px.data); bm.free()
px.hide_render = True
PP = np.array([tuple(px.matrix_world @ v.co) for v in px.data.vertices])
pg = np.clip((HOLD - (PP[:, 2] - SOLE)) / EASE, 0, 1)
paint(px, pg, True)

# at rest: the free cloth and two rings round it against the colliders (§3)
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
out(f"{NAME}: held above {100 * HOLD:.0f} cm, graded to free by {100 * (HOLD - EASE):.0f} cm; drawn red 1 on "
    f"{int((grade >= .25).sum())} of {len(P)}")
out(f"{PROXY}: {len(PP)} particles; inside the body's colliders at rest: free/graded {int((deep[pg > 0] > 0).sum())} "
    f"(deepest {1000 * max(deep[pg > 0].max(), 0):.1f} mm), the held rings {int((deep[held_ring] > 0).sum())} "
    f"(deepest {1000 * max(deep[held_ring].max() if held_ring.any() else 0, 0):.1f} mm)")
for zc in (95, 90, 80, 70, 60, 50, 40, 30):
    m = np.abs(PP[:, 2] - SOLE - zc / 100) < .02
    if m.any():
        out(f"  z {zc}: inside {int((deep[m] > 0).sum())}/{int(m.sum())}, deepest {1000 * max(deep[m].max(), 0):.1f} mm")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
