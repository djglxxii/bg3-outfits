"""Harlequin Outfit, Body Type 2 (HUM_M), build 1.0.0.48: the Whitburn coat's skirts as game cloth (the user, 2026-12-10:
"go with knee length V1 and cloth skirts"). Run after tools/create_harlequin_m_whitburn.py.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/cloth_harlequin_m_whitburn.py -- [--save] [hold=.87] [ease=.20] [particles=700]

The recipe is references/cloth.md's, with Larian's own frock coat as the example: Gortash's coat skirt
(HUM_M_ARM_Gortash_Body_Skirt, read 2026-12-10 from Models.pak, extract in reference/game/vanilla/cloth-coats/):
a 408-particle ClothMesh moving a drawn Skirt_Mesh, red graded on the proxy from 0 at z 1.05 to 1 at 0.78, the drawn
mesh 0 or 1, weights per leg (Hip_Twist_01 at the hip, Hip at mid-thigh, Knee from 0.55 down; the centre back half each),
no colliders of its own; ClothParams spring 125, Damping .015, AngularInertia .7, LinearInertia .6, virtual particles off.

1. Layers on one place (§5). Larian's skirt lining is the shell's faces wound inward at the same places (2,227 vertices
   0.0 mm apart), and the vent's underlap and the long waistcoat's front carry such inner copies too. The game welds a
   cloth mesh by position and the item's shader is two-sided (CHAR_BASE_AlphaTest_2S, shared with Body Type 1), so every
   inner copy moves INSET along its own normal (inward): the skirt's lining 3 mm (§5, Sock Hop's PETTICOAT_INSET, passed),
   the others INSET_RIGID [mine].
2. The skinned shape (§3): every skirt vertex, lining and bindings included, reads one weight field of place (Gortash's
   table above, by height, per leg; the centre back half each over BACK_BLEND), blended from Larian's own weights
   between W_TOP and W_FULL. The long waistcoat's front below the belt reads the same field (the thighs went through it
   up to 100 mm in the mock-up's loops on Larian's weights, reference/game/harlequin-bt2/whitburn-coat/poses-orig.json).
3. Paint (§4): the proxy's red 0 at HOLD, graded to 1 at HOLD - EASE; the drawn shell 1 where the proxy's grade is .25
   or more, else 0. HOLD: the lowest the shape clears the body's colliders (HUM_M_NKD_Body_ClothCollider): at 0.98 the
   rows within two rings of free cloth lie at most a few mm inside them (reported below).
4. The proxy (§5): the shell's outer layer alone below PROXY_TOP, decimated to about `particles` vertices [mine, between
   Gortash's 408 and the drawn rows], skinned from the same field, red graded; it moves the shell, its lining and its
   bindings. Exported after every drawn mesh as <mesh>_Proxy.
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import cloth_colliders as cc  # noqa: E402
from cloth_cover import margin  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
HOLD = float(OPT.get("hold", .87))
EASE = float(OPT.get("ease", .20))               # Gortash: 1.05 -> 0.78 (27 cm); 22 cm [mine]
TARGET = int(OPT.get("particles", 700))
PROXY_TOP = HOLD + 0.10                          # the proxy reaches past the two held rings above the hold [mine]
INSET, INSET_RIGID = .003, .0015                 # cloth.md §5 (3 mm, passed); the rigid inner copies [mine]
W_TOP, W_FULL = 1.12, 1.04                       # Larian's own weights above W_TOP, the field's below W_FULL [mine]
# the back shares both legs only at the vent: half each at x = 0, its own leg alone from BACK1, as Gortash's coat (its
# centre back half each). Spread wider (half each within 8 cm, own leg from 22 cm, as the long backs of Eternal Queen's
# mods, cloth.md §2) the leg going back met the panel: the skinned shape 80 mm into the legs in every walk, run and sprint
# against 3-66 mm with the vent's blend alone, and crossing pairs up to 1,012 against 733 [measured, 2026-12-10]
BACK0, BACK1 = float(OPT.get("back0", 0.0)), float(OPT.get("back1", .05))   # [Gortash's centre back; 5 cm mine]
NAME, PROXY = "HQM_WBShell", "HQM_WBShell_Proxy"
REPORT = ROOT / "reference/game/harlequin-bt2/whitburn-coat/cloth-1050.json"
BANK = ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans/[PAK]_Male_Body/_merged.lsx"
BODY_SET = "593be3fa-3c8c-4d44-9d56-11af86b370b4"   # HUM_M_NKD_Body_ClothCollider
# Gortash's skirt by height (side L; R mirrored): {bone: weight}, read off its ClothMesh and Skirt_Mesh (means of the
# L front and back columns per 10 cm, rounded)
LEG = [(1.05, {"Hip_{s}_Twist_01": .55, "Root_M": .45}),
       (0.95, {"Hip_{s}_Twist_01": .90, "Root_M": .10}),
       (0.85, {"Hip_{s}_Twist_01": 1.0}),
       (0.75, {"Hip_{s}_Twist_01": .63, "Hip_{s}": .37}),
       (0.65, {"Hip_{s}": .85, "Knee_{s}": .08, "Hip_{s}_Twist_01": .07}),
       (0.55, {"Knee_{s}": .65, "Hip_{s}": .35}),
       (0.45, {"Knee_{s}": 1.0})]


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rep = dict(hold=HOLD, ease=EASE, back=[BACK0, BACK1], inset_mm=INSET * 1000, inset_rigid_mm=INSET_RIGID * 1000)
skel = ap.Skeleton("HUM_M")
sph = cc.read_bank(BANK)[BODY_SET]["spheres"]
at = {q["name"]: ((skel.bind[q["bone"]] @ np.array([*q["position"], 1]))[:3], q["radius"]) for q in sph}
CAPS = [(at[a["name"]], at[(b or a)["name"]]) for a, b in cc.capsules(sph)]


def in_colliders(P):
    P = np.asarray(P, float)
    return margin(np.c_[P[:, 0], P[:, 2], -P[:, 1]], CAPS)


def parts_of(o):
    a = np.zeros(len(o.data.vertices), int)
    o.data.attributes["HQM_Part"].data.foreach_get("value", a)
    return np.array(o["part_names"])[a]


def world(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def set_world(o, P):
    inv = o.matrix_world.inverted()
    for v, p in zip(o.data.vertices, P):
        v.co = inv @ Vector(p)
    o.data.update()


def normals(o):
    m3 = o.matrix_world.to_3x3()
    return np.array([tuple((m3 @ v.normal).normalized()) for v in o.data.vertices])


def islands(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    comp, n = {}, 0
    for v in bm.verts:
        if v.index in comp:
            continue
        st = [v]
        comp[v.index] = n
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in comp:
                    comp[y.index] = n
                    st.append(y)
        n += 1
    bm.free()
    return np.array([comp[i] for i in range(len(me.vertices))])


shell, coat = bpy.data.objects[NAME], bpy.data.objects["HQM_WBCoat"]
if shell.get("inset_done"):
    raise SystemExit("cloth_harlequin_m_whitburn.py has run on this workbench already: rerun create_harlequin_m_whitburn.py first")

# ---------------------------------------------------------------- 1. inner copies inset
for o, outer_parts, inner_parts, d in ((shell, ("coat_shell",), ("coat_lining", "coat_vent_underlap"), INSET),
                                       (coat, ("waistcoat",), ("waistcoat",), INSET_RIGID)):
    P, N, pn, isl = world(o), normals(o), parts_of(o), islands(o.data)
    outer = np.flatnonzero(np.isin(pn, outer_parts))
    kd = KDTree(len(outer))
    for k, i in enumerate(outer):
        kd.insert(P[i], k)
    kd.balance()
    moved = np.zeros(len(P), bool)
    cand = np.flatnonzero(np.isin(pn, inner_parts))
    for i in cand:
        for _, k, dist in kd.find_range(P[i], 0.0005):
            j = outer[k]
            if isl[j] != isl[i] and N[i] @ N[j] < -0.5:
                moved[i] = True
                break
    # an inner island moves whole once most of it lies on an outer face (its edges that do not, too)
    # ... and only an island that faces the body (its normals point in, toward the hips' axis): the inner copy
    rad = np.c_[P[:, 0], P[:, 1] + .01]
    rad /= np.maximum(np.linalg.norm(rad, axis=1), 1e-6)[:, None]
    facing_in = (N[:, :2] * rad).sum(1)
    whole = [L for L in np.unique(isl[cand]) if moved[isl == L].mean() > 0.5 and facing_in[isl == L].mean() < 0]
    sel = np.isin(isl, whole)
    P[sel] += N[sel] * d
    set_world(o, P)
    rep[f"inset_{o.name}"] = {pn[isl == L][0] + f"#{L}": int((isl == L).sum()) for L in whole}
    out("inset", o.name, f"{d * 1000:.1f} mm:", rep[f"inset_{o.name}"])
# Larian's bindings are two strips laid on one another, wound opposite (every binding vertex has a partner within
# 0.5 mm facing the other way: vent 436 of 456 coincident pairs). Under the item's two-sided shader the strips fight
# for the same depth (dark triangles down the vent in the first clay). Each strip moves BIND_HALF along its own
# normal: a binding 1 mm thick [mine].
BIND_HALF = .0005
for o in (shell, coat):
    P, N, pn, isl = world(o), normals(o), parts_of(o), islands(o.data)
    bind = np.flatnonzero(np.char.endswith(pn.astype(str), "binding") | np.char.endswith(pn.astype(str), "_trim"))
    kd = KDTree(len(bind))
    for k, i in enumerate(bind):
        kd.insert(P[i], k)
    kd.balance()
    sel = [i for i in bind if any(isl[bind[k]] != isl[i] and pn[bind[k]] == pn[i] and N[i] @ N[bind[k]] < -0.5
                                  for _, k, _ in kd.find_range(P[i], 0.0005))]
    P[sel] += N[sel] * BIND_HALF
    set_world(o, P)
    rep[f"bindings_parted_{o.name}"] = len(sel)
    out("bindings parted", o.name, len(sel), "of", len(bind), "binding vertices")
shell["inset_done"] = 1


# ---------------------------------------------------------------- 2. the skinned shape: one field of place
def leg_at(z, s):
    zs = [h for h, _ in LEG]
    if z >= zs[0]:
        a, b, t = LEG[0][1], LEG[0][1], 0.0
    elif z <= zs[-1]:
        a, b, t = LEG[-1][1], LEG[-1][1], 0.0
    else:
        k = next(i for i in range(len(zs) - 1) if zs[i] >= z >= zs[i + 1])
        a, b, t = LEG[k][1], LEG[k + 1][1], (zs[k] - z) / (zs[k] - zs[k + 1])
    w = {}
    for src, f in ((a, 1 - t), (b, t)):
        for g, x in src.items():
            g = g.format(s=s)
            w[g] = w.get(g, 0) + x * f
    return w


def field(p):
    x, y, z = p
    own = "L" if x > 0 else "R"
    other = "R" if own == "L" else "L"
    share = 0.0
    if y < 0:                                         # the back: half each near x = 0, own leg at the sides
        share = 0.5 * (1 - sstep((abs(x) - BACK0) / (BACK1 - BACK0)))
    w = {}
    for s, f in ((own, 1 - share), (other, share)):
        for g, v in leg_at(z, s).items():
            w[g] = w.get(g, 0) + v * f
    return w


def sstep(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def reweight(o, parts, below=W_TOP):
    gn = {g.index: g.name for g in o.vertex_groups}
    groups = {g.name: g for g in o.vertex_groups}
    P, pn = world(o), parts_of(o)
    changed = 0
    for v in o.data.vertices:
        p = P[v.index]
        if pn[v.index] not in parts or p[2] >= below:
            continue
        q = sstep((W_TOP - p[2]) / (W_TOP - W_FULL))
        own = {gn[g.group]: g.weight for g in v.groups if g.weight > 0}
        fw = field(p)
        w = {g: own.get(g, 0) * (1 - q) + fw.get(g, 0) * q for g in set(own) | set(fw)}
        items = sorted(((g, x) for g, x in w.items() if x >= 0.01), key=lambda gx: -gx[1])[:4]
        tot = sum(x for _, x in items)
        for g in list(own):
            groups[g].remove([v.index])
        for g, x in items:
            if g not in groups:
                groups[g] = o.vertex_groups.new(name=g)
            groups[g].add([v.index], x / tot, "REPLACE")
        changed += 1
    return changed


SKIRT = {"coat_shell", "coat_vent_underlap", "coat_lining", "front_edge_binding", "side_slit_binding", "hem_binding",
         "vent_binding"}
rep["reweighted"] = {NAME: reweight(shell, SKIRT),
                     "HQM_WBCoat": reweight(coat, {"waistcoat", "waistcoat_binding", "waistcoat_button"})}
out("reweighted from the field:", rep["reweighted"])

# ---------------------------------------------------------------- 2b. the rest shape out of the colliders
# What the game simulates (the red and two rings round it) must lie outside the body's colliders at rest or the game
# shoves it out on the first frame (cloth.md §3). Larian's coat sits up to 18 mm inside the pelvis capsule at the hips
# and the lengthened skirt up to 9 mm inside the thigh capsules. The outer shell moves out along the colliders' outward
# direction to PUSH_CLEAR past them, the move smoothed over PUSH_SMOOTH so it bridges rather than dents, fading out
# above PUSH_TOP; every other skirt part (lining, underlap, bindings) takes its nearest shell vertex's move [mine].
PUSH_CLEAR, PUSH_SMOOTH, PUSH_TOP, PUSH_FADE = .003, .04, HOLD + .09, .05
P, pn = world(shell), parts_of(shell)
shi_ = np.flatnonzero(pn == "coat_shell")
S = P[shi_].copy()


def outward(X, eps=1e-3):
    g = np.zeros_like(X)
    for ax in range(3):
        d = np.zeros(3)
        d[ax] = eps
        g[:, ax] = in_colliders(X - d) - in_colliders(X + d)
    return g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]


kd_s = KDTree(len(S))
for k, p in enumerate(S):
    kd_s.insert(p, k)
kd_s.balance()
nbr = [[k for _, k, _ in kd_s.find_range(p, PUSH_SMOOTH)] for p in S]
fade = np.clip((PUSH_TOP - S[:, 2]) / PUSH_FADE, 0, 1)
fade = fade * fade * (3 - 2 * fade)
disp = np.zeros_like(S)
for it in range(6):
    X = S + disp
    need = np.clip(in_colliders(X) + PUSH_CLEAR, 0, None)
    if not (need * fade > 2e-4).any():
        break
    region = np.array([need[n].max() for n in nbr])     # each vertex moves as far as the worst within reach
    disp += outward(X) * region[:, None] * fade[:, None]
for it in range(3):                                    # smooth the whole move once it is out
    disp = np.array([disp[n].mean(0) for n in nbr]) * fade[:, None]
    X = S + disp
    need = np.clip(in_colliders(X) + PUSH_CLEAR, 0, None)
    disp += outward(X) * need[:, None] * fade[:, None]
# the trousers' belt and waistband are fuller than Whitburn's waist: they came through the coat under its belt at the
# back (white shards in the fresh-eyes review's piece view, 1.0.0.48). The shell clears them by BELT_CLEAR too.
from mathutils.bvhtree import BVHTree  # noqa: E402
BELT_CLEAR = .002                                      # [mine]
LV, LT = [], []
for nm_ in ("HQM_Belt", "HQM_Waistband", "HQM_Trousers"):
    ob = bpy.data.objects[nm_]
    ob.data.calc_loop_triangles()
    off = len(LV)
    LV += [ob.matrix_world @ v.co for v in ob.data.vertices]
    LT += [tuple(off + k for k in t.vertices) for t in ob.data.loop_triangles]
ptree = BVHTree.FromPolygons(LV, LT, all_triangles=True)
# both ways: shell vertices inside the belt, and belt vertices outside the shell (Larian's waist triangles are large,
# the belt's corners come through between their vertices): the shell triangle's three vertices move out
sidx = {int(i): k for k, i in enumerate(shi_)}
shell.data.calc_loop_triangles()
s_tris = [tuple(sidx[i] for i in t.vertices) for t in shell.data.loop_triangles if all(int(i) in sidx for i in t.vertices)]
moved_total = np.zeros(len(S))
for _round in range(3):
    belt_need = np.zeros(len(S))
    belt_dir = np.zeros_like(S)
    X = S + disp
    for k in np.flatnonzero((S[:, 2] > 1.04) & (S[:, 2] < 1.24)):
        q, nrm, _, d = ptree.find_nearest(Vector(X[k]), 0.03)
        if q is None:
            continue
        s_ = (Vector(X[k]) - q).dot(nrm)
        if s_ < BELT_CLEAR and abs(s_) > 0.5 * d and BELT_CLEAR - s_ > belt_need[k]:
            belt_need[k], belt_dir[k] = BELT_CLEAR - s_, np.array(nrm)
    stree = BVHTree.FromPolygons([Vector(x) for x in X], s_tris, all_triangles=True)
    for pv in LV:
        if not 1.04 < pv.z < 1.24:
            continue
        q, nrm, ti, d = stree.find_nearest(pv, 0.03)
        if q is None:
            continue
        s_ = (pv - q).dot(nrm)                         # the belt vertex above the shell's surface
        if s_ > -BELT_CLEAR and abs(s_) > 0.5 * d:
            for k in s_tris[ti]:
                if s_ + BELT_CLEAR > belt_need[k]:
                    belt_need[k], belt_dir[k] = s_ + BELT_CLEAR, np.array(nrm)
    if not (belt_need > 1e-4).any():
        break
    reach = np.array([belt_need[n].max() for n in nbr])
    dirs = np.array([belt_dir[n][np.argmax(belt_need[n])] for n in nbr])
    disp += dirs * reach[:, None]
    moved_total += reach
reach = moved_total
rep["cleared_trouser_belt"] = dict(vertices=int((reach > 0).sum()), max_mm=round(1000 * float(reach.max()), 1))
out("shell cleared over the trousers' belt and waistband:", rep["cleared_trouser_belt"])
kd_all = np.array([kd_s.find(p)[1] for p in P])
skirt_parts = np.isin(pn, list(SKIRT))
P[skirt_parts] += disp[kd_all[skirt_parts]]
# the lining and underlap took their nearest shell vertex's move; where the move changes fast (under the belt, where it
# fades) they came through the shell (dark shards under the belt at the back, the fresh-eyes review of 1.0.0.48). Each
# inner vertex that is not at least half the inset inside the outer shell goes back to the full inset under it.
from mathutils.bvhtree import BVHTree  # noqa: E402
me_ = shell.data
me_.calc_loop_triangles()
outer_t = [tuple(t.vertices) for t in me_.loop_triangles if pn[t.vertices[0]] == "coat_shell"]
Pv = [Vector(p) for p in P]
bvh = BVHTree.FromPolygons(Pv, outer_t, all_triangles=True)
fixed = 0
for i in np.flatnonzero(np.isin(pn, ["coat_lining", "coat_vent_underlap"])):
    q, nrm, _, d = bvh.find_nearest(Pv[i], 0.03)
    if q is None:
        continue
    s = (Pv[i] - q).dot(nrm)
    if s > -INSET / 2 and abs(s) > 0.5 * d:
        P[i] = np.array(q - nrm * INSET)
        fixed += 1
set_world(shell, P)
rep["inner_layers_reseated"] = fixed
# Whitburn's own belt, its loops and buckle (rigid, in HQM_WBCoat) ride on the coat: with the shell eased over the
# trousers' belt they must come out with it. Each belt vertex's need to clear the shell by WB_BELT_CLEAR, the largest
# within WB_BELT_REACH, moves it out along the shell's normal: the band moves as one [mine].
WB_BELT_CLEAR, WB_BELT_REACH = .0015, .04
Pc, pnc = world(coat), parts_of(coat)
bsel = np.flatnonzero(np.isin(pnc, ["belt", "belt_loop"]))           # the buckle sits over the opening: it stays
shell_out = BVHTree.FromPolygons([Vector(p) for p in P], outer_t, all_triangles=True)
need = np.zeros(len(bsel))
ndir = np.zeros((len(bsel), 3))
for k, i in enumerate(bsel):
    q, nrm, _, d = shell_out.find_nearest(Vector(Pc[i]), 0.02)       # only where the shell lies under the belt
    if q is None:
        continue
    s_ = (Vector(Pc[i]) - q).dot(nrm)
    if s_ < WB_BELT_CLEAR and abs(s_) > 0.5 * d:
        need[k], ndir[k] = WB_BELT_CLEAR - s_, np.array(nrm)
kdb = KDTree(len(bsel))
for k, i in enumerate(bsel):
    kdb.insert(Pc[i], k)
kdb.balance()
mv = np.zeros((len(bsel), 3))
for k, i in enumerate(bsel):
    nb_ = [j for _, j, _ in kdb.find_range(Pc[i], WB_BELT_REACH)]
    j = nb_[int(np.argmax(need[nb_]))]
    if need[j] > 0:
        hdir = np.array([ndir[j][0], ndir[j][1], 0.0])
        hdir /= max(np.linalg.norm(hdir), 1e-9)
        mv[k] = hdir * need[j]
Pc[bsel] += mv
set_world(coat, Pc)
rep["wb_belt_eased"] = dict(vertices=int((np.linalg.norm(mv, axis=1) > 1e-4).sum()),
                            max_mm=round(1000 * float(np.linalg.norm(mv, axis=1).max()), 1))
out("Whitburn's belt eased over the shell:", rep["wb_belt_eased"])
out("inner layers put back under the shell:", fixed, "vertices")
rep["pushed_out"] = dict(shell_vertices_moved=int((np.linalg.norm(disp, axis=1) > 2e-4).sum()),
                         max_mm=round(1000 * float(np.linalg.norm(disp, axis=1).max()), 1),
                         left_inside_mm=round(1000 * float(np.clip(in_colliders(S + disp)[fade > .99], 0, None).max()), 1))
out("pushed out of the colliders:", rep["pushed_out"])

# ---------------------------------------------------------------- 3. the colliders at rest, the paint
P, pn = world(shell), parts_of(shell)
deep = in_colliders(P)
sh = pn == "coat_shell"
by_z = {}
for zc in np.arange(1.10, 0.49, -0.04):
    m = sh & (np.abs(P[:, 2] - zc) < .02)
    if m.any():
        by_z[f"{zc:.2f}"] = round(1000 * float(deep[m].max()), 1)
rep["shell_deepest_inside_colliders_mm_by_z"] = by_z
grade_drawn = np.clip((HOLD - P[:, 2]) / EASE, 0, 1)


def paint(o, red, physics):
    red = np.asarray(red, float)
    me = o.data
    while len(me.color_attributes):
        me.color_attributes.remove(me.color_attributes[0])
    cols = np.zeros((len(me.loops), 4), np.float32)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    cols[:, 0], cols[:, 3] = red[vi], 1
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
    me.ls_properties.cloth = True
    me.ls_properties.cloth_physics = physics


red_drawn = (grade_drawn >= .25).astype(float)
paint(shell, red_drawn, False)

# ---------------------------------------------------------------- 4. the proxy
old = bpy.data.objects.get(PROXY)
if old is not None:
    bpy.data.objects.remove(old, do_unlink=True)
px = shell.copy()
px.data = shell.data.copy()
px.name = px.data.name = PROXY
for c in shell.users_collection:
    c.objects.link(px)
bm = bmesh.new()
bm.from_mesh(px.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if pn[v.index] != "coat_shell" or P[v.index][2] > PROXY_TOP], context="VERTS")
bm.to_mesh(px.data)
bm.free()
n0 = len(px.data.vertices)
mod = px.modifiers.new("dec", "DECIMATE")
mod.ratio = min(1.0, TARGET / n0)
mod.use_collapse_triangulate = True
for m in list(px.modifiers):                       # the decimation on the rest shape, not the posed one
    if m.type == "ARMATURE":
        px.modifiers.remove(m)
dg = bpy.context.evaluated_depsgraph_get()
me2 = bpy.data.meshes.new_from_object(px.evaluated_get(dg))
px.modifiers.remove(mod)
old_me = px.data
px.data = me2
me2.name = PROXY
bpy.data.meshes.remove(old_me)
px.modifiers.new("Armature", "ARMATURE").object = rig
# its weights: the shell's own at the nearest shell vertex (Larian's above W_TOP, the field below)
gn = {g.index: g.name for g in shell.vertex_groups}
kd = KDTree(int(sh.sum()))
shi = np.flatnonzero(sh)
for k, i in enumerate(shi):
    kd.insert(P[i], k)
kd.balance()
for vg in list(px.vertex_groups):
    px.vertex_groups.remove(vg)
pgroups = {}
Q = world(px)
off = []
for v, q in zip(px.data.vertices, Q):
    hits = kd.find_n(q, 3)
    off.append(hits[0][2])
    acc, tot = {}, 0.0
    for _, k, d in hits:
        f = 1 / max(d, 1e-4) ** 2
        tot += f
        for g in shell.data.vertices[shi[k]].groups:
            acc[gn[g.group]] = acc.get(gn[g.group], 0) + g.weight * f
    items = sorted(((g, x / tot) for g, x in acc.items() if x / tot >= .01), key=lambda gx: -gx[1])[:4]
    s = sum(x for _, x in items)
    for g, x in items:
        if g not in pgroups:
            pgroups[g] = px.vertex_groups.new(name=g)
        pgroups[g].add([v.index], x / s, "REPLACE")
pg = np.clip((HOLD - Q[:, 2]) / EASE, 0, 1)
paint(px, pg, True)
px.hide_render = True
el = np.array([np.linalg.norm(Q[e.vertices[0]] - Q[e.vertices[1]]) for e in px.data.edges])

# the two rings round the free cloth, at rest, against the colliders (§3)
dq = in_colliders(Q)
ring = pg > 0
for _ in range(2):
    nb = ring.copy()
    for e in px.data.edges:
        a, b = e.vertices
        if ring[a] or ring[b]:
            nb[a] = nb[b] = True
    ring = nb
held_ring = ring & (pg == 0)
rep["proxy"] = dict(vertices=len(Q), from_shell_vertices=n0, edge_mm_median=round(1000 * float(np.median(el)), 1),
                    off_shell_mm_median_max=[round(1000 * float(np.median(off)), 1), round(1000 * float(max(off)), 1)],
                    free_or_graded=int((pg > 0).sum()), held_rings=int(held_ring.sum()),
                    graded_inside=int((dq[pg > 0] > 0).sum()),
                    graded_deepest_mm=round(1000 * max(float(dq[pg > 0].max()), 0), 1),
                    held_rings_inside=int((dq[held_ring] > 0).sum()),
                    held_rings_deepest_mm=round(1000 * max(float(dq[held_ring].max()) if held_ring.any() else 0, 0), 1))
rep["drawn"] = dict(vertices=len(P), red_1=int(red_drawn.sum()), red_from_z=round(float(P[red_drawn > 0, 2].max()), 3))
out("colliders at rest, shell's deepest by z (mm):", by_z)
out("proxy:", rep["proxy"])
out("drawn:", rep["drawn"])
REPORT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
