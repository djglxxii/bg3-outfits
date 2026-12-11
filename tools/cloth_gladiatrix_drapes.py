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

fit=1, first tries (kept for the record, see the handbook) (user 2026-12-10, 1.0.0.3: "change the drapes to be cloth ... they are sticking to the leg movement"): Larian's
verbatim drapes hang up to 72 mm inside the leg colliders, deeper than any close cloth passed (Mulhorandi 53 mm), and
the game would push them out at the first frame (the L of cloth.md §1). As cloth.md §3 does for a close panel that
never clears them, the drawn shape moves instead of the paint: the outer layer is pushed out horizontally to CLEAR
outside the colliders, the push smoothed over the mesh and faded in below the mini's hem (FADE_TOP, over FADE_LEN);
the inner layer takes its nearest outer point's push, so the two layers stay together. Then the proxy as above.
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
FIT = OPT.get("fit", "0") == "1"
# coarse=1 (user 2026-12-10, after 1.0.0.4 distorted: "look at the Nightsong Dress from the Queen's Garments Chest"):
# Skirbie's dress (HUM_F_Queen_Lingerie_Physics_Nightsong, the same Larian drapes) swings on Body.Nightsong.Skirt.cloth,
# 822 particles for 9,880 drawn vertices: a coarse copy of every layer (edges ~27 mm, median 6 mm off the drawn
# drape), neither smoothed nor pushed out of the colliders; red graded 0 at 1.00 m to 1 by about 0.82 m on the drawn
# mesh and the proxy alike. Studied only: none of Skirbie's mesh is used.
COARSE = OPT.get("coarse", "0") == "1"
if COARSE:
    HOLD, EASE = float(OPT.get("hold", 1.00)), float(OPT.get("ease", .18))
PUSH_MAX = .08                           # [mine: the leg colliders stand 4-6 cm off the thigh, the drapes 72 mm in at most]
SMOOTH, TARGET = int(OPT.get("smooth", 40)), int(OPT.get("particles", 200))   # [mine; Larian's skirt proxy has 126]
PFADE_TOP, PFADE_LEN = float(OPT.get("pfadetop", 1.0)), float(OPT.get("pfadelen", .06))   # [Larian's: red 0 at 100 cm]
CLEAR = .003                             # outside the colliders [cloth.md §3, Kunoichi D: 3 mm]
FADE_TOP, FADE_LEN = float(OPT.get("fadetop", .95)), float(OPT.get("fadelen", .08))   # [mine: from under the mini's hem]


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
def push_out(P, fade):
    """One smooth outward push per side, a field of (height, angle round her): returns P moved to CLEAR outside
    the colliders wherever fade > 0."""
    # one smooth outward push per side as a field of (height, angle round her), the same for both layers and every flute
    # (a per-point push crossed Larian's flutes: 5,062 self-crossings at rest)
    sl0 = [body.matrix_world @ v.co for v in body.data.vertices]
    s1 = [q for q in sl0 if abs(q.z - SOLE - 1.0) < .01 and abs(q.x) < .12]
    CY = (max(q.y for q in s1) + min(q.y for q in s1)) / 2
    S = np.sign(P[:, 0]).astype(int)
    Zr = P[:, 2] - SOLE
    Ang = np.degrees(np.arctan2(P[:, 1] - CY, np.abs(P[:, 0])))
    U = np.c_[P[:, 0], P[:, 1] - CY, np.zeros(len(P))]
    U /= np.linalg.norm(U, axis=1)[:, None]
    pass
    zg = np.arange(0, 1.2, .02); ag = np.arange(-90, 91, 5.0)
    F = {1: np.zeros((len(zg), len(ag))), -1: np.zeros((len(zg), len(ag)))}
    iz = np.clip(np.round(Zr / .02).astype(int), 0, len(zg) - 1); ia = np.clip(np.round((Ang + 90) / 5).astype(int), 0, len(ag) - 1)

    def field_at(s, z, a):
        zf = np.clip(z / .02, 0, len(zg) - 1.001); af = np.clip((a + 90) / 5, 0, len(ag) - 1.001)
        z0, a0 = zf.astype(int), af.astype(int); fz, fa = zf - z0, af - a0
        G_ = F[s]
        return (G_[z0, a0] * (1 - fz) * (1 - fa) + G_[z0 + 1, a0] * fz * (1 - fa) + G_[z0, a0 + 1] * (1 - fz) * fa
                + G_[z0 + 1, a0 + 1] * fz * fa)

    def placed():
        r = np.zeros(len(P))
        for s in (1, -1):
            m = S == s
            r[m] = field_at(s, Zr[m], Ang[m])
        return P + U * (r * fade)[:, None]

    d0 = margin(np.c_[P[:, 0], P[:, 2], -P[:, 1]], CAPS)
    for it in range(30):
        Q = placed()
        need = (margin(np.c_[Q[:, 0], Q[:, 2], -Q[:, 1]], CAPS) + CLEAR) * (fade > 0)
        if need.max() <= 2e-4:
            break
        for s in (1, -1):
            add = np.zeros_like(F[s])
            m = (S == s) & (need > 0)
            np.maximum.at(add, (iz[m], ia[m]), need[m] / np.maximum(fade[m], .6))
            for _ in range(2):                                    # dilate, then blur
                add = np.maximum.reduce([np.roll(np.roll(add, dz, 0), da, 1) for dz in (-1, 0, 1) for da in (-1, 0, 1)])
            for ax, sg in ((0, 1.5), (1, 1.5)):
                kk = np.exp(-.5 * (np.arange(-6, 7) / sg) ** 2); kk /= kk.sum()
                add = np.apply_along_axis(lambda r_: np.convolve(np.pad(r_, 6, mode="edge"), kk, mode="valid"), ax, add)
            F[s] = np.minimum(F[s] + add, PUSH_MAX)
    P2 = placed()
    return P2

Z = P[:, 2] - SOLE
grade = np.clip((HOLD - Z) / EASE, 0, 1)
paint(dr, grade if COARSE else grade >= .25, False)
old = bpy.data.objects.get(PROXY)
if old is not None:
    bpy.data.objects.remove(old, do_unlink=True)
px = dr.copy(); px.data = dr.data.copy(); px.name = px.data.name = PROXY
for c in dr.users_collection:
    c.objects.link(px)
bm = bmesh.new(); bm.from_mesh(px.data); bm.verts.ensure_lookup_table()
if not COARSE:
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if isl[v.index] not in keep], context="VERTS")
bm.to_mesh(px.data); bm.free()
px.hide_render = True
if COARSE:
    mod = px.modifiers.new("dec", "DECIMATE")     # the drawn drape's edges are ~20 mm already: a light collapse to ~27
    mod.ratio = float(OPT.get("ratio", .5))
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(px.evaluated_get(dg)); px.modifiers.remove(mod)
    old_me = px.data; px.data = me2; me2.name = PROXY; bpy.data.meshes.remove(old_me)
    Q = np.array([tuple(px.matrix_world @ v.co) for v in px.data.vertices])
    from mathutils.kdtree import KDTree
    kd = KDTree(len(P)); [kd.insert(q, i) for i, q in enumerate(P)]; kd.balance()
    dq = np.array([kd.find(q)[2] for q in Q])
    el = np.array([np.linalg.norm(Q[e.vertices[0]] - Q[e.vertices[1]]) for e in px.data.edges])
    out(f"proxy: every layer decimated to {len(Q)} particles, edges median {1000 * np.median(el):.0f} mm, "
        f"{1000 * np.median(dq):.1f} mm median off the drawn drape (max {1000 * dq.max():.0f})")
elif FIT:
    # Larian's way (HUM_F_ARM_Nightsong_Body: a 126-particle Skirt_Cloth_Mesh hanging 17-64 mm outside the leg colliders
    # moves drawn meshes that lie up to 45 mm inside them): the drawn drapes stay as they are; the proxy is their outer
    # layer smoothed of its flutes, made coarse, and hung CLEAR outside the colliders below the hold
    bm = bmesh.new(); bm.from_mesh(px.data)
    edge = {v for v in bm.verts if v.is_boundary}
    for _ in range(SMOOTH):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v not in edge], factor=.5, use_axis_x=True,
                              use_axis_y=True, use_axis_z=True)
    bm.to_mesh(px.data); bm.free()
    mod = px.modifiers.new("dec", "DECIMATE"); mod.ratio = TARGET / len(px.data.vertices)
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(px.evaluated_get(dg)); px.modifiers.remove(mod)
    old_me = px.data; px.data = me2; me2.name = PROXY; bpy.data.meshes.remove(old_me)
    Q = np.array([tuple(px.matrix_world @ v.co) for v in px.data.vertices])
    Q2 = push_out(Q, np.clip((PFADE_TOP - (Q[:, 2] - SOLE)) / PFADE_LEN, 0, 1))
    inv = px.matrix_world.inverted()
    from mathutils import Vector
    for v, q in zip(px.data.vertices, Q2):
        v.co = inv @ Vector(q)
    px.data.update()
    off = np.linalg.norm(Q2 - Q, axis=1)
    out(f"proxy: smoothed {SMOOTH}x, decimated to {len(Q)} particles, pushed out up to {1000 * off.max():.0f} mm "
        f"(median {1000 * np.median(off):.0f})")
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
