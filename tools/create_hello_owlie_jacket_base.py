"""Hello Owlie stage 3, item 2, started over (2026-11-30): the padded jacket built on one of Larian's own jackets.

The Marvelous Designer jacket (1.0.0.7) failed in game: crumpled, distorted, a hole in the right sleeve, a crumpled
collar. The user then pointed at FearTaylor's Camp Clothes, whose "Ramona Flintsplitter" is Larian's HUM_F_CLT_Jacket_C:
a long coat worn open, with a collar, lapels and set-in sleeves ("the upper section closely matches what we're trying
to replicate"), and asked for a fresh start ("completely start over with the jacket giving what you've learned"), and:
"keep in mind our jacket is somewhat stuffed, its not a thin layer".

What is kept of Larian's coat: its surface above our hem (smooth, the folds are in a normal map, not modelled), both of
its walls (it is double-walled: an outside and a lining), and its weights (proven in the game's animations). What is ours:
- the coat's buttons removed, the body cut level at the hem (CUT), the torso only (the sleeves hang below it in rest);
- both walls lifted CLEAR off the skin and the crop top where the coat was made for a thinner shirt (the lifts spread
  through space, so the walls keep their spacing);
- the padding: the outside wall moved out along its normals (PAD on the body, PAD_SLEEVE on the sleeves), less where
  something is near, none at the collar's top and tapering into the cuffs and the hem;
- a ribbed hem band from one front edge round the back to the other, made as a strip of its own height and thickness
  and joined to the outside wall's cut edge; its weights are the cut edge's.

Objects (collection HO_Jacket, material HO_Jacket, tags in HO_Region): HO_Jacket (outside 100, lining 101, hem band
103, cuffs 107), HO_JacketMascot (50, rim 51), HO_Zip (tape and teeth 104, pull 105). The Marvelous Designer pieces are kept hidden in collection md_HO_Jacket (prefix md_), the first generated ones in
v1_HO_Jacket.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/create_hello_owlie_jacket_base.py -- [--preview=<folder>] [--save]
"""
import json
import math
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
import mp_objlib as ob  # noqa: E402
import ho_patch  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
T0 = time.time()
MM = 0.001
SRC = ROOT / "reference/game/vanilla/jackets/HUM_F_CLT_Jacket_C.gltf"
SRC_MESH = "HUM_F_CLT_Jacket_C_Mesh"
REVIEW = ROOT / "projects/hello-owlie-jacket/review"

CUT = float(OPT.get("cut", 1.215))          # m: the body's cut, the hem band's top; the band ends at 1.18, as v1's hem
BAND_H = 35.0 * MM                          # the rib band's height [mine]
BAND_T = 7.0 * MM                           # and its least thickness [mine]
CLEAR = float(OPT.get("clear", 4.0)) * MM   # the lining's least distance off the skin and the crop top [mine]
SIGMA = float(OPT.get("sigma", 30.0)) * MM  # how far a lift spreads [mine]
# No padding since 1.0.0.17 (the user on 1.0.0.16: "making the jacket so puffy is causing issues. can we reshape the jack to be
# the thickness of the model we used to reshape the collar?"): the coat keeps Larian's own thickness. It was 8 mm on the
# body and 12 on the sleeves (--pad, --pad-sleeve), after "our jacket is somewhat stuffed" earlier the same day.
PAD = float(OPT.get("pad", 0.0)) * MM       # the padding on the body: the outside wall moved out
PAD_SLEEVE = float(OPT.get("pad-sleeve", 0.0)) * MM
FRONT_SIGMA = float(OPT.get("front-sigma", 20.0)) * MM   # how far the fronts' forward move spreads [mine]
CUFF_CUT = 0.105                            # m along the forearm from the elbow: just short of Larian's turned cuff (0.11)
CUFF_LEN = 0.058                            # the rib cuff's length [mine: about the source's]
CUFF_GAP = 0.010                            # it ends this far short of the wrist joint, before the hand widens
CUFF_R_IN, CUFF_R_OUT = 0.033, 0.041        # the arm there is at most 0.029 from the bone [measured]; 8 mm of rib [mine]
ZIP_TOP = float(OPT.get("zip-top", 1.62))   # m: above the collar, so the zip runs up the opening edge to the collar's end (the user, 1.0.0.8)
ARMPIT = (0.165, 1.405)                     # m: |x| and z of the armpit at rest
ARMPIT_PAD = float(OPT.get("armpit-pad", 0.15))      # the share of the padding left at the armpit [mine]
ARMPIT_R0, ARMPIT_R1 = float(OPT.get("armpit-r0", 0.03)), float(OPT.get("armpit-r1", 0.09))   # m: thin within r0, full by r1 [mine]
COVER = 15.0 * MM                          # a wall with something this near over it is covered [mine]
HEM_PAD = 0.6                              # the share of the padding left at the hem band's top [mine]
ARM = ("Shoulder_", "Elbow_", "Wrist_")     # bone-name starts of the sleeve's bones
report = dict(source=SRC.name, cut_m=CUT, pad_mm=PAD / MM, pad_sleeve_mm=PAD_SLEEVE / MM, clear_mm=CLEAR / MM)

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV, BF = ml.world_mesh(body, True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
TOP = bpy.data.objects["HO_CropTop"]
TV, TF = ml.world_mesh(TOP, True)
TOPT = BVHTree.FromPolygons([tuple(v) for v in TV], TF, all_triangles=True)

# ---- the earlier jackets kept hidden ---------------------------------------------------------------------------
coll = bpy.data.collections["HO_Jacket"]
if "md_HO_Jacket" not in bpy.data.collections:
    md = bpy.data.collections.new("md_HO_Jacket")
    bpy.context.scene.collection.children.link(md)
    for o in list(coll.objects):
        coll.objects.unlink(o)
        md.objects.link(o)
        o.name = "md_" + o.name
        o.data.name = "md_" + o.data.name
    md.hide_render = True
    bpy.context.view_layer.layer_collection.children["md_HO_Jacket"].exclude = True
    report["kept_md"] = sorted(o.name for o in md.objects)
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# ---- Larian's coat ---------------------------------------------------------------------------------------------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(SRC))
new = [o for o in bpy.data.objects if o not in before]
jk = next(o for o in new if o.name == SRC_MESH)
missing = [g.name for g in jk.vertex_groups if g.name not in rig.data.bones]
assert not missing, missing
for o in new:
    if o is not jk:
        bpy.data.objects.remove(o, do_unlink=True)
gnames = [g.name for g in jk.vertex_groups]
arm_groups = {i for i, n in enumerate(gnames) if n.startswith(ARM)}

bm = bmesh.new()
bm.from_mesh(jk.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
dl = bm.verts.layers.deform.verify()

# ---- her right half, mirrored onto her left ---------------------------------------------------------------------------
# Larian's coat is not the same on both sides (it buttons one way; its lapels sat 1.5 cm apart in height), and in game
# the left armpit showed faults the right did not. The user on 1.0.0.17: "the other side looks fine. can you simply copy
# the model's right side onto the left?" Her right is the rig's _R, x < 0 here. The coat is cut at the middle, the left
# half dropped, and the right half copied across with its weights on the opposite bones.
if "--no-mirror" not in ARGS:
    import re as _re
    for v in bm.verts:                                            # a vertex a hair off the middle would leave a sliver there
        if abs(v.co.x) < 0.5 * MM:                                # (the export refused 4 zero-area triangles)
            v.co.x = 0.0
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    _swap = lambda n: _re.sub(r"_(L|R)(?=_|$)", lambda m_: "_R" if m_.group(1) == "L" else "_L", n)
    for n in list(gnames):
        if _swap(n) not in gnames:
            jk.vertex_groups.new(name=_swap(n))
            gnames.append(_swap(n))
    _gi = {n: i for i, n in enumerate(gnames)}
    _other = {i: _gi[_swap(n)] for i, n in enumerate(gnames)}
    _uv = bm.loops.layers.uv.active
    _twin = {}
    for v in list(bm.verts):
        if abs(v.co.x) < 1e-6:
            v.co.x = 0.0
            _twin[v] = v
            w_ = dict(v[dl].items())                      # on the middle: each side's bones share its weight
            v[dl].clear()
            for g, w in w_.items():
                v[dl][g] = v[dl].get(g, 0.0) + w / 2
                v[dl][_other[g]] = v[dl].get(_other[g], 0.0) + w / 2
        else:
            nv = bm.verts.new((-v.co.x, v.co.y, v.co.z))
            for g, w in v[dl].items():
                nv[dl][_other[g]] = w
            _twin[v] = nv
    for f in list(bm.faces):
        try:
            nf = bm.faces.new([_twin[l.vert] for l in reversed(f.loops)])
        except ValueError:
            continue
        for l_new, l_old in zip(nf.loops, reversed(f.loops)):
            l_new[_uv].uv = l_old[_uv].uv
        nf.smooth = f.smooth
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=5e-5)
    bm.normal_update()
    arm_groups = {i for i, n in enumerate(gnames) if n.startswith(ARM)}
    report["mirrored"] = dict(vertices=len(bm.verts), faces=len(bm.faces), on_the_middle=sum(1 for v in bm.verts if v.co.x == 0.0))
wall = bm.faces.layers.int.new("wall")              # 1 outside, 0 lining
ORIG = [(v.co.copy(), dict(v[dl])) for v in bm.verts]
ORIG_KD = KDTree(len(ORIG))
for _i, (_co, _w) in enumerate(ORIG):
    ORIG_KD.insert(_co, _i)
ORIG_KD.balance()
tag = bm.faces.layers.int.new("HO_Region")


def components():
    bm.verts.ensure_lookup_table()
    seen, out = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        stack, c = [v], []
        seen.add(v)
        while stack:
            a = stack.pop()
            c.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        out.append(c)
    return out


buttons = [c for c in components() if len(c) < 100]
report["buttons_removed"] = len(buttons)
bmesh.ops.delete(bm, geom=[v for c in buttons for v in c], context="VERTS")
bm.normal_update()
for f in bm.faces:
    c = f.calc_center_median()
    # by the skin's own normal there, not by the line from the skin to the face: the coat's fronts start INSIDE the
    # bust, where that line points inward and the walls came out swapped
    f[wall] = 1 if f.normal.dot(SKIN.find_nearest(c)[1]) > 0 else 0
# Round the armhole the nearest skin flips between the arm and the body, and about 265 faces of the OUTSIDE (the
# sleeve's underarm, the body under it) came out as lining: unpadded, painted as lining, and showing as a striped
# patch at the front of the armpit with the arm down (the user on 1.0.0.12: "something odd going on with the arm pit
# area"). A lining has the outside wall behind it: a face labelled lining with no other face of the coat within
# 15 mm behind it (along the reverse of its normal) is a single wall, so it is outside. (Relabelling by smooth patches
# was tried first and turned the collar's and lapels' visible faces into lining.)
bm.faces.ensure_lookup_table()
_coat = BVHTree.FromBMesh(bm)
_flipped = {}
for f in bm.faces:
    if f[wall]:
        continue
    c = f.calc_center_median()
    h = _coat.ray_cast(c - f.normal * 0.0005, -f.normal, 0.015)
    if h[0] is None:
        k_ = f"x{round(abs(c.x) / 4, 2) * 4:.2f} z{round(c.z / 8, 2) * 8:.2f}"
        _flipped[k_] = _flipped.get(k_, 0) + 1
        f[wall] = 1
report["lining_relabelled_outside"] = dict(sorted(_flipped.items()))
# Round each armhole EVERY face is outside. What the nearest-skin test called lining there is the sleeve's underarm and
# the body's side under it, facing each other across the armpit (each has the other "behind" it within 15 mm). In
# 1.0.0.13 to 1.0.0.17 those faces were removed as a hidden inner layer, and with the arms raised the hole showed (the
# user on 1.0.0.17: "When the female model stretches her arms upward you can see hole in that area").
_arm = [f for f in bm.faces if not f[wall] and 0.13 < abs(f.calc_center_median().x) < 0.27 and 1.28 < f.calc_center_median().z < 1.56]
for f in _arm:
    f[wall] = 1
report["armhole_faces_relabelled_outside"] = len(_arm)
bm.normal_update()

# ---- the cut: the torso only -----------------------------------------------------------------------------------
torso = [v for v in bm.verts if abs(v.co.x) < 0.30]
tset = set(torso)
geom = torso + [e for e in bm.edges if e.verts[0] in tset and e.verts[1] in tset] + [f for f in bm.faces if all(v in tset for v in f.verts)]
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, CUT), plane_no=(0, 0, 1), clear_inner=True)
bm.normal_update()
report["after_cut"] = dict(verts=len(bm.verts), faces=len(bm.faces), lining_faces=sum(1 for f in bm.faces if not f[wall]))

arm_w = {v: sum(w for g, w in v[dl].items() if g in arm_groups) for v in bm.verts}

# ---- the sleeves cut where Larian's turned cuff starts ---------------------------------------------------------------
ARMS = {}
for side, sgn in (("L", 1), ("R", -1)):
    e_ = rig.matrix_world @ rig.data.bones[f"Elbow_{side}"].head_local
    w_ = rig.matrix_world @ rig.data.bones[f"Wrist_{side}"].head_local
    ax_ = (w_ - e_).normalized()
    ARMS[side] = (sgn, e_, ax_, (w_ - e_).length)
    sl = [v for v in bm.verts if v.co.x * sgn > 0.25 and (v.co - e_).dot(ax_) > 0.0]
    sset = set(sl)
    g_ = sl + [e for e in bm.edges if e.verts[0] in sset and e.verts[1] in sset] + [f for f in bm.faces if all(v in sset for v in f.verts)]
    bmesh.ops.bisect_plane(bm, geom=g_, plane_co=e_ + ax_ * CUFF_CUT, plane_no=ax_, clear_outer=True)
bm.normal_update()
arm_w = {v: sum(w for g, w in v[dl].items() if g in arm_groups) for v in bm.verts}


def outside_share(v):
    a = sum(f.calc_area() for f in v.link_faces)
    return sum(f.calc_area() for f in v.link_faces if f[wall]) / a if a else 0.0


# ---- lift both walls off the skin and the crop top (the torso; the arms are hidden under the sleeves) ------------
def self_kinds():
    """The piece's own crossings, by wall pair and place (Larian's coat has some of its own: the baseline)."""
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    V = [v.co.copy() for v in bm.verts]
    F, W = [], []
    for f in bm.faces:
        idx = [v.index for v in f.verts]
        for k in range(1, len(idx) - 1):
            F.append((idx[0], idx[k], idx[k + 1]))
            W.append(f[wall])
    t = BVHTree.FromPolygons(V, F)
    out = {}
    for a, b in t.overlap(t):
        if a < b and not (set(F[a]) & set(F[b])):
            c = sum((V[i] for i in F[a]), Vector()) / 3
            zone = "sleeve" if abs(c.x) > 0.2 else "collar" if c.z > 1.5 else "front" if c.y > 0.03 else "back"
            key = f"{'out' if W[a] else 'lin'}x{'out' if W[b] else 'lin'} {zone}"
            out[key] = out.get(key, 0) + 1
    return out


bm.verts.index_update()
report["larian_own_crossings"] = self_kinds()

# ---- the cloth's own outward direction ---------------------------------------------------------------------------
# Lifting along the SKIN's normal pushed the front edges sideways at the cleavage and never settled (needs of 4-13 mm
# after eight rounds). The coat is smooth, so its own outward direction is: per vertex, its outside faces' normals
# less its lining faces', evened over the surface.
verts = list(bm.verts)


def out_dirs():
    bm.normal_update()
    d = {}
    for v in verts:
        n = Vector((0, 0, 0))
        for f in v.link_faces:
            n += f.normal * (f.calc_area() * (1 if f[wall] else -1))
        d[v] = n
    for _ in range(4):
        nxt = {}
        for v in verts:
            acc = d[v] * 2
            for e in v.link_edges:
                acc += d[e.other_vert(v)]
            nxt[v] = acc
        d = {v: (n.normalized() if n.length > 0 else n) for v, n in nxt.items()}
    return d


# ---- lift both walls off the skin and the crop top (the torso; the arms are hidden under the sleeves) ------------
# The coat's triangles are about 2 cm across and the bust curves inside that, so a lift judged at the vertices alone
# left 490 triangle crossings with the top: the faces' and edges' middles are judged too.
keep_b = [f for f in BF if all(abs(BV[i].x) < 0.17 for i in f)]
UNDER = BVHTree.FromPolygons([tuple(v) for v in BV] + [tuple(v) for v in TV], [tuple(f) for f in keep_b] + [tuple(i + len(BV) for i in f) for f in TF])
# First the fronts, as one move. Larian's coat was cut for a flat shirt: its fronts run 2-3 cm INSIDE the crop top's
# bust. Lifting vertex by vertex tore the front edges (each took the largest lift near it). So the fronts move forward
# by one smooth field over (x, z), the same for every layer on that line (lining, outside, the lapel lying on it):
# how far the innermost layer is short of the top's or the skin's front, plus CLEAR, widened to a smooth envelope.
CELL = 4 * MM
gx = np.arange(-0.20, 0.2001, CELL)
gz = np.arange(CUT - 0.04, 1.58, CELL)
bm.faces.ensure_lookup_table()
coat = BVHTree.FromBMesh(bm)
need_f = np.zeros((len(gx), len(gz)))
for i, x in enumerate(gx):
    for j, z in enumerate(gz):
        hu = UNDER.ray_cast(Vector((x, 0.4, z)), Vector((0, -1, 0)), 0.42)
        hc = coat.ray_cast(Vector((x, -0.02, z)), Vector((0, 1, 0)), 0.3)
        if hu[0] is not None and hc[0] is not None and hu[0].y > 0.0:
            need_f[i, j] = max(0.0, hu[0].y + CLEAR - hc[0].y)


def blur(a, sigma_cells):
    r = int(3 * sigma_cells)
    k = np.exp(-(np.arange(-r, r + 1) / sigma_cells) ** 2 / 2)
    k /= k.sum()
    a = np.apply_along_axis(lambda m: np.convolve(np.pad(m, r, mode="edge"), k, mode="valid"), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(np.pad(m, r, mode="edge"), k, mode="valid"), 1, a)


shift = need_f.copy()
for _ in range(12):
    shift = np.maximum(need_f, blur(shift, FRONT_SIGMA / CELL))
shift = np.maximum(need_f, blur(shift, 1.5))


def shift_at(x, z):
    fx, fz = (x - gx[0]) / CELL, (z - gz[0]) / CELL
    i, j = int(np.clip(fx, 0, len(gx) - 2)), int(np.clip(fz, 0, len(gz) - 2))
    a, b = float(np.clip(fx - i, 0, 1)), float(np.clip(fz - j, 0, 1))
    return (shift[i, j] * (1 - a) * (1 - b) + shift[i + 1, j] * a * (1 - b) + shift[i, j + 1] * (1 - a) * b + shift[i + 1, j + 1] * a * b)


moved = []
for v in verts:
    if arm_w[v] > 0.5 or v.co.y < 0.0:
        continue
    s = shift_at(v.co.x, v.co.z) * ml.smoothstep(0.0, 0.05, v.co.y)
    if s > 0:
        v.co.y += s
        moved.append(s)
report["fronts_forward_mm"] = dict(vertices=len(moved), max=round(max(moved, default=0) / MM, 1), cells_short=int((need_f > 0).sum()),
                                   largest_need=round(float(need_f.max()) / MM, 1))

torso_faces = [f for f in bm.faces if all(arm_w[v] <= 0.5 for v in f.verts)]
torso_edges = {e for f in torso_faces for e in f.edges}
REACH = 0.06
lifts = []
for rnd in range(10):
    D = out_dirs()
    need = []
    samples = [(v.co.copy(), D[v]) for v in verts if arm_w[v] <= 0.5]
    samples += [(f.calc_center_median(), sum((D[v] for v in f.verts), Vector()).normalized()) for f in torso_faces]
    samples += [((e.verts[0].co + e.verts[1].co) / 2, (D[e.verts[0]] + D[e.verts[1]]).normalized()) for e in torso_edges]
    for p, d in samples:
        if d.length < 0.5:
            continue
        o, h = p + d * REACH, None
        while True:                                               # the outermost skin or top on this line that faces out
            h = UNDER.ray_cast(o, -d, 2 * REACH - (o - p - d * REACH).length)
            if h[0] is None or h[1].dot(d) > 0.2:
                break
            o = h[0] - d * 1e-5
        if h[0] is None:
            continue
        depth = (h[0] - p).dot(d) + CLEAR
        if 0.2 * MM < depth < 0.012:                              # the rest is small; a larger one is a wrong line
            need.append((p, d * depth))
    lifts.append((len(need), round(max((d.length for _, d in need), default=0.0) / MM, 1)))
    if not need:
        break
    kd = KDTree(len(need))
    for k, (p, _) in enumerate(need):
        kd.insert(p, k)
    kd.balance()
    moves = {}
    for v in verts:
        best, bw = None, 0.0
        for co, k, dist in kd.find_range(v.co, 3 * SIGMA):
            g = math.exp(-(dist / SIGMA) ** 2)
            w = g * need[k][1].length
            if w > bw:
                best, bw = need[k][1] * g, w
        if best is not None:
            moves[v] = best
    for v, d in moves.items():
        v.co += d
report["lift_off_skin_and_top"] = lifts

# ---- the padding ---------------------------------------------------------------------------------------------------
# The outside wall moves out along the cloth's outward direction; the lining stays. A part lying ON the jacket (the
# turned lapel and collar, both walls) rides on the wall under it, moving as that wall moves, with no padding of its
# own: padded one by one, layers 1-2 mm apart went through each other (244 crossings against Larian's own 14).
D = out_dirs()
bm.faces.ensure_lookup_table()
bm.verts.index_update()
own = BVHTree.FromBMesh(bm)


def base_pad(v):
    a = min(1.0, arm_w[v] * 1.5)
    p = PAD + (PAD_SLEEVE - PAD) * a
    ax = abs(v.co.x)
    p *= 1.0 - ml.smoothstep(0.42, 0.50, ax)                               # none on the cuff
    if ax < 0.30:
        p *= HEM_PAD + (1 - HEM_PAD) * ml.smoothstep(CUT, CUT + 0.04, v.co.z)   # gathered into the hem band
    # Thin round the armpit: with the arm down the padded body's corner there stood out in front of the padded sleeve
    # (the user on 1.0.0.13: "the coat's front appears to be clipping into the arm"). Larian's own coat closes there;
    # the padding is what opened it. ARMPIT is where the sleeve's underside meets the body at rest [read off the mesh].
    p *= ARMPIT_PAD + (1 - ARMPIT_PAD) * ml.smoothstep(ARMPIT_R0, ARMPIT_R1, math.hypot(ax - ARMPIT[0], v.co.z - ARMPIT[1]))
    return p


# Where something lies on the wall (the lapel, the collar) the wall is not padded: it is hidden there, and padding it
# pushed it through the part lying on it at the fold. The padding grows from nothing over the cloth beside it.
covered = set()
for v in verts:
    d = D[v]
    if d.length < 0.5 or outside_share(v) <= 0:
        continue
    h = own.ray_cast(v.co + d * 0.4 * MM, d, COVER)
    if h[0] is not None and v not in bm.faces[h[2]].verts:
        covered.add(v)
_cz = {}
for v in covered:
    k_ = ("sleeve" if arm_w[v] > 0.5 else "collar" if v.co.z > 1.5 else "front" if v.co.y > 0.03 else "back")
    h = own.ray_cast(v.co + D[v] * 0.4 * MM, D[v], COVER)
    k_ += " by " + ("out" if bm.faces[h[2]][wall] else "lin") + (" facing" if bm.faces[h[2]].normal.dot(D[v]) > 0 else " backing")
    _cz[k_] = _cz.get(k_, 0) + 1
report["covered_where"] = _cz
covered |= {e.other_vert(v) for v in covered for e in v.link_edges}
own_pad = {}
for v in verts:
    s = outside_share(v)
    if s > 0 and D[v].length > 0.5:
        own_pad[v] = 0.0 if v in covered else base_pad(v) * s
for _ in range(6):                                                         # even the padding over the surface
    nxt = {}
    for v, p in own_pad.items():
        if v in covered:
            nxt[v] = 0.0
            continue
        acc, k = p * 2, 2
        for e in v.link_edges:
            b = e.other_vert(v)
            if b in own_pad and (outside_share(b) > 0.99 or b in covered):
                acc += own_pad[b]
                k += 1
        nxt[v] = min(p, acc / k) if outside_share(v) > 0.99 else p
    own_pad = nxt
pads = {v: D[v] * p for v, p in own_pad.items() if p > 0}
for v, d in pads.items():
    v.co += d
report["covered_vertices"] = len(covered)
pm = np.array([d.length for d in pads.values()]) / MM
report["padding_mm"] = dict(vertices=len(pads), median=round(float(np.median(pm)), 1), p95=round(float(np.percentile(pm, 95)), 1), max=round(float(pm.max()), 1)) if len(pm) else dict(vertices=0)
bm.normal_update()
for f in bm.faces:
    f[tag] = 100 if f[wall] else 101
verts = list(bm.verts)

# ---- the inner layer round the armhole moves with the outside over it ------------------------------------------------
# Larian's coat has an inner layer round each armhole (about 190 triangles), weighted more to the arm than the body
# panel over it. With the arm down it slid 1-2 cm and came out through the padded outside at the front of the armpit:
# the striped patch in the user's screenshot of 1.0.0.12 (25 outside-by-lining crossings there in the idle). It is
# never seen at rest, so each of its vertices takes the weights of the outside vertex nearest it and stays under it.
_outer_v = [v for v in bm.verts if outside_share(v) > 0.99]
_okd = KDTree(len(_outer_v))
for _i, v in enumerate(_outer_v):
    _okd.insert(v.co, _i)
_okd.balance()
_n_arm = 0
for v in bm.verts:
    if outside_share(v) < 0.01 and 0.12 < abs(v.co.x) < 0.27 and 1.28 < v.co.z < 1.56:
        _, _i, _ = _okd.find(v.co)
        v[dl].clear()
        for g, w in _outer_v[_i][dl].items():
            v[dl][g] = w
        _n_arm += 1
report["armhole_inner_vertices_reweighted"] = _n_arm

# ---- the sleeve ends and the rib cuffs ------------------------------------------------------------------------------
# From the sleeve's cut edge: the padded sleeve carried on (it blouses), gathered into a ribbed cuff that grips the
# wrist and ends just short of the hand. Round, about the forearm's bone; each ring of new vertices keeps its cut
# vertex's place round the arm. Weights: Larian's own at the nearest place of its coat (its cuff covered the same reach).
cuff_report = {}
for side, (sgn, e_, ax_, fore) in ARMS.items():
    b1 = ax_.cross(Vector((0, 0, 1))).normalized()
    b2 = ax_.cross(b1)
    tt = lambda v: (v.co - e_).dot(ax_)
    loop_e = [e for e in bm.edges if e.is_boundary and all(abs(tt(v) - CUFF_CUT) < 2e-3 and v.co.x * sgn > 0.25 for v in e.verts)]
    lv = {v for e in loop_e for v in e.verts}
    outer_l = [v for v in lv if outside_share(v) > 0.5]
    rad_v = lambda v: (v.co - e_ - ax_ * tt(v))
    ang = lambda v: math.atan2(rad_v(v).dot(b2), rad_v(v).dot(b1))
    outer_l.sort(key=ang)
    r0 = [rad_v(v).length for v in outer_l]
    r_s = float(np.median(r0))
    t1, t2 = fore - CUFF_GAP - CUFF_LEN, fore - CUFF_GAP
    prof = [(CUFF_CUT + 0.020, r_s * 1.04, 0.5, 100), (CUFF_CUT + 0.042, r_s * 1.02, 0.85, 100), (t1 - 0.005, r_s * 0.93, 1.0, 100),
            (t1 + 0.001, CUFF_R_OUT + 0.003, 1.0, 100), (t1 + 0.007, CUFF_R_OUT, 1.0, 107), (t2 - 0.004, CUFF_R_OUT, 1.0, 107),
            (t2, CUFF_R_OUT - 0.002, 1.0, 107), (t2, CUFF_R_IN, 1.0, 107), (t1 + 0.012, CUFF_R_IN, 1.0, 107)]
    rings = [outer_l]
    for tk, rk, s, _tg in prof:
        ring = []
        for v, r in zip(outer_l, r0):
            u = rad_v(v).normalized()
            co = e_ + ax_ * tk + u * (rk + (r - r_s) * (1 - s))
            nv = bm.verts.new(co)
            _, idx, _ = ORIG_KD.find(co)
            for g, w in ORIG[idx][1].items():
                nv[dl][g] = w
            ring.append(nv)
        rings.append(ring)
    n = len(outer_l)
    flip = None
    made = 0
    for k in range(len(prof)):
        ra, rb_ = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            quad = [ra[i], ra[j], rb_[j], rb_[i]]
            if flip is None:
                a_, b_, c_ = quad[0].co, quad[1].co, quad[2].co
                flip = (b_ - a_).cross(c_ - a_).dot(rad_v(quad[0])) < 0
            try:
                f = bm.faces.new(quad[::-1] if flip else quad)
            except ValueError:
                continue
            f[tag] = prof[k][3]
            f[wall] = 2                                           # new: neither of Larian's walls
            f.smooth = True
            made += 1
    cuff_report[side] = dict(ring=n, faces=made, sleeve_r_mm=round(r_s / MM, 1), cuff_from_m=round(t1, 3), cuff_to_m=round(t2, 3), forearm_m=round(fore, 3))
report["cuffs"] = dict(cuff_report, r_out_mm=CUFF_R_OUT / MM, r_in_mm=CUFF_R_IN / MM)
bm.normal_update()

# ---- the hem band --------------------------------------------------------------------------------------------------
cut_edges = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - CUT) < 2e-3 and abs(v.co.x) < 0.3 for v in e.verts)]
cut_verts = {v for e in cut_edges for v in e.verts}
outer = [v for v in cut_verts if outside_share(v) > 0.5]
inner = [v for v in cut_verts if outside_share(v) <= 0.5]
cx = sum(v.co.x for v in outer) / len(outer)
cy = sum(v.co.y for v in outer) / len(outer)
phi = lambda v: math.atan2(v.co.x - cx, -(v.co.y - cy))                   # 0 at the back, +-pi at the front opening
rad = lambda v: math.hypot(v.co.x - cx, v.co.y - cy)
outer.sort(key=phi)
ip = sorted((phi(v), rad(v)) for v in inner)
ipx, ipr = np.array([a for a, _ in ip]), np.array([r for _, r in ip])
rows = []
for v in outer:
    a, ro = phi(v), rad(v)
    ri = float(np.interp(a, ipx, ipr)) if len(ip) > 1 and ipx[0] - 0.15 < a < ipx[-1] + 0.15 else ro - 4 * MM
    ri = min(ri, ro - 2 * MM)
    u = Vector((math.sin(a), -math.cos(a), 0.0))
    c0 = Vector((cx, cy, 0.0))
    zb = CUT - BAND_H
    hit = SKIN.ray_cast(c0 + Vector((0, 0, zb)) + u * 0.5, -u, 0.5)       # the skin's radius at the band's foot
    rb_skin = (hit[0] - c0 - Vector((0, 0, zb))).length if hit[0] is not None else 0.0
    t = max(BAND_T, ro - ri + 3 * MM)
    r_in_foot = max(ri - 1.5 * MM - 3 * MM, rb_skin + 2.5 * MM)           # the band draws in 3 mm at its foot [mine]
    r_in_top = max(ri, r_in_foot)
    pts = [None,                                                          # the outside wall's own vertex
           c0 + u * (ro + 1.5 * MM) + Vector((0, 0, CUT - 0.45 * BAND_H)),
           c0 + u * (r_in_foot + t) + Vector((0, 0, zb + 2 * MM)),
           c0 + u * (r_in_foot + t - 2 * MM) + Vector((0, 0, zb)),
           c0 + u * (r_in_foot) + Vector((0, 0, zb)),
           c0 + u * (r_in_top) + Vector((0, 0, CUT - 1 * MM))]
    row = [v]
    for p in pts[1:]:
        nv = bm.verts.new(p)
        for g, w in v[dl].items():
            nv[dl][g] = w
        row.append(nv)
    rows.append(row)
band_faces = []
for ra, rb_ in zip(rows[:-1], rows[1:]):
    for i in range(len(ra) - 1):
        quad = [ra[i], rb_[i], rb_[i + 1], ra[i + 1]]
        try:
            f = bm.faces.new(quad)
        except ValueError:
            continue
        mid = sum((q.co for q in quad), Vector()) / 4
        sec = sum((q.co for q in ra), Vector()) / len(ra)
        f.normal_update()
        if f.normal.dot(mid - sec) < 0:
            f.normal_flip()
        band_faces.append(f)
# The two ends, at the front edges: two quads each. One six-sided face was split by the exporter into triangles of
# which one had no area in UV (check_garment: "1 faces collapse to a point or line in UV space").
for row0, sgn in ((rows[0], -1), (rows[-1], 1)):
    for row in ([row0[0], row0[1], row0[4], row0[5]], [row0[1], row0[2], row0[3], row0[4]]):
        try:
            f = bm.faces.new(row)
        except ValueError:
            continue
        f.normal_update()
        a = phi(row0[0])
        along = Vector((math.cos(a), math.sin(a), 0.0)) * sgn
        if f.normal.dot(along) < 0:
            f.normal_flip()
        band_faces.append(f)
for f in band_faces:
    f[tag] = 103
    f[wall] = 1
    f.smooth = True
report["hem_band"] = dict(sections=len(rows), faces=len(band_faces), lining_cut_vertices=len(inner),
                          top_m=CUT, foot_m=round(CUT - BAND_H, 3))

bm.normal_update()
# ---- the piece's own crossings at rest (the export gate allows none; Larian's coat has 14 of its own) ----------------
bm.verts.ensure_lookup_table()
bm.verts.index_update()
_sheet = SimpleNamespace(verts=[v.co.copy() for v in bm.verts], faces=[[v.index for v in f.verts] for f in bm.faces])
report["untangle_by_round"] = mdlib.untangle(_sheet, rounds=40)
for v, co in zip(bm.verts, _sheet.verts):
    v.co = co
bm.normal_update()
# Larian's own UV seams, marked on the mesh: its islands are a flattening that works, so stage 5 cuts the outside and
# the lining there (cut by place instead, 2,569 of 4,563 faces folded in the unwrap and fell back to 257 projected bits).
_uv = bm.loops.layers.uv.active
_n_seam = 0
for e in bm.edges:
    e.seam = False
    if len(e.link_faces) == 2:
        fa, fb = e.link_faces
        if 2 in (fa[wall], fb[wall]):
            continue
        at = lambda f, v: next(l[_uv].uv for l in f.loops if l.vert is v)
        if any((at(fa, v) - at(fb, v)).length > 1e-5 for v in e.verts):
            e.seam = True
            _n_seam += 1
report["larian_uv_seam_edges"] = _n_seam
bm.to_mesh(jk.data)
bm.free()
me = jk.data
if "custom_normal" in me.attributes:
    me.attributes.remove(me.attributes["custom_normal"])
for p in me.polygons:
    p.use_smooth = True
me.uv_layers[0].name = "UVMap"                 # stage 5 lays it out anew: Larian's layout goes with Larian's maps
jk.name = "HO_Jacket"
me.name = "HO_Jacket"
for c in list(jk.users_collection):
    c.objects.unlink(jk)
coll.objects.link(jk)
mat = bpy.data.materials.get("HO_Jacket") or bpy.data.materials.new("HO_Jacket")
me.materials.clear()
me.materials.append(mat)
jk.parent = rig
for m in list(jk.modifiers):
    jk.modifiers.remove(m)
jk.modifiers.new("Armature", "ARMATURE").object = rig
jk["base"] = SRC_MESH
for a in list(bpy.data.armatures):
    if a.users == 0:
        bpy.data.armatures.remove(a)

# The armpit's fold with the arm down: Larian's own coat folds through itself there too (366 crossing pairs round the
# armholes in the game's idle, against 154 here), and on a ONE-SIDED shader it does not show: the triangles that come
# through show their backs. On the two-sided shader those backs were drawn, as pink shards (the user's screenshot of
# 1.0.0.15). So the jacket is one-sided (the item's material.json: shader CHAR_BASE_AlphaTest, the top's mesh on
# two_sided_suffix "_Body"). Easing the crease in the posed mesh was written and dropped: not needed.

# ---- what sits on the jacket: the mascot patch and the zip ------------------------------------------------------------
JV, JF = ml.world_mesh(jk, True)
reg = [me.attributes["HO_Region"].data[t_.polygon_index].value for t_ in me.loop_triangles]
ALL = BVHTree.FromPolygons(JV, JF, all_triangles=True)
JKD = KDTree(len(JV))
for _i, _v in enumerate(JV):
    JKD.insert(_v, _i)
JKD.balance()
JW = [{jk.vertex_groups[g.group].name: g.weight for g in v.groups} for v in me.vertices]
tris = {}


def finish(name, part, sharp=None):
    """The part as an object of the item, moving as the jacket under each of its vertices moves."""
    ob.weld(part)
    ml.tidy(part)
    o_, n_ = ml.make_object(name, part, "HO_Jacket", "HO_Jacket", tag_attr="HO_Region", sharp_angle=sharp)
    _b = bmesh.new()                                              # slivers (a patch cell clipped to 0.003 mm2) have no UV
    _b.from_mesh(o_.data)                                         # area once exported: check_garment fails the item
    bmesh.ops.dissolve_degenerate(_b, edges=_b.edges, dist=5e-5)
    if name == "HO_Zip":                                          # twisted tape quads folded in UV once the exporter split them
        bmesh.ops.triangulate(_b, faces=_b.faces)
    _b.to_mesh(o_.data)
    _b.free()
    for v in o_.data.vertices:
        _, idx, _ = JKD.find(o_.matrix_world @ v.co)
        for gname, w in JW[idx].items():
            (o_.vertex_groups.get(gname) or o_.vertex_groups.new(name=gname)).add([v.index], w, "REPLACE")
    o_.parent = rig
    o_.modifiers.new("Armature", "ARMATURE").object = rig
    tris[name] = n_
    return o_


def outer_tree(keep):
    fs = [f for f, r in zip(JF, reg) if r in (100, 103) and keep(sum((JV[i] for i in f), Vector()) / 3)]
    return BVHTree.FromPolygons(JV, fs, all_triangles=True)


# the mascot on the back (as before: 11.3 cm wide, centred 136 cm up, 1.8 mm proud)
ART = ROOT / "projects/hello-owlie/art/mascot/owlie-full.png"
M_W, M_Z, M_T = 113.0, 136.0, 1.8
BACK_OUT = outer_tree(lambda c: c.y < -0.03 and abs(c.x) < 0.17)
mascot, m_h, m_box = ho_patch.patch(ART, BACK_OUT, Vector((0.0, 0.0, M_Z * 0.01 - 0.0068)), Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)),
                                     M_W, M_T, cell_mm=float(OPT.get("patch-cell", 3.0)))
report["mascot_patch"] = dict(art=ART.relative_to(ROOT).as_posix(), art_crop_px=list(m_box), centre_cm=[0.0, M_Z], width_mm=M_W, height_mm=round(m_h, 1), proud_mm=M_T, on="back")
finish("HO_JacketMascot", mascot, sharp=50)

# the zip: a tape along each front edge with its teeth just past the edge, from the hem band's foot up the front edge
# and out along the lapel's lower edge to its tip; the pull at her left hem.
# The tape was 11.5 mm from the edge to its far side (2.5 + 9); the user on 1.0.0.9: "The zipper tape is huge. You might
# want to make it 1/4 the size". Now 2.9 mm (0.7 + 2.2). Thickness and teeth as on the earlier jackets.
TAPE_IN = float(OPT.get("tape-in", 0.7))     # mm from the edge to the tape's first row on the cloth
TAPE_W, TAPE_T, TOOTH = float(OPT.get("tape-w", 2.2)), 1.4, 4.5
TOOTH_OUT = float(OPT.get("tooth-out", 0.8))  # mm past the front edge where each tooth starts
TAPE_OFF = float(OPT.get("tape-off", 2.0))   # mm the tape's underside stands off the cloth
# The front edge is read off the shape (level by level, the jacket's point nearest the opening), not off the walls:
# Larian's lining turns the edge and runs a little way up the outside, so "where outside meets lining" gave 6 points.
_ff = []
for f in JF:
    a_, b_, c_ = (JV[i] for i in f)
    n_ = (b_ - a_).cross(c_ - a_)
    cen = (a_ + b_ + c_) / 3
    if n_.length > 0 and n_.normalized().y > 0.3 and cen.y > 0.03 and abs(cen.x) < 0.16:
        _ff.append(f)
FRONT_OUT = BVHTree.FromPolygons(JV, _ff, all_triangles=True)
_edges = {(min(i, j), max(i, j)) for f in JF for i, j in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
_edges = [(JV[i], JV[j]) for i, j in _edges if max(JV[i].y, JV[j].y) > 0.04 and min(abs(JV[i].x), abs(JV[j].x)) < 0.16]
zipp = ml.Part()
zip_report = {}
STATIONS = []                                                     # (a point on the tape, the jacket point it rides on)
def front_y(x, z):
    h = ALL.ray_cast(Vector((x, 0.5, z)), Vector((0, -1, 0)), 0.6)
    return h if h[0] is not None else None


def lapel_edge(sgn):
    """The lapel's lower edge as seen from the front, from its corner at the opening out to its tip: at each x, the
    height where the surface steps forward by 2 mm or more going up (the flap lies on the front). It ends where that
    height stops falling (past the tip the step is the flap's other edge, climbing to the collar)."""
    pts = []
    for x in np.arange(0.030, 0.170, 0.003):
        prev, found = None, None
        for z in np.arange(1.36, 1.54, 0.0005):
            h = front_y(sgn * x, z)
            y = h[0].y if h else None
            if prev is not None and y is not None and y - prev > 0.002:
                found = z
                break
            prev = y
        if found is None:
            if pts:
                break
            continue
        if pts and found > pts[-1].z + 0.004:
            break
        pts.append(Vector((sgn * x, 0.0, found)))
    return pts


def strip(pts, into, sgn, tag_report, ride=True):
    """One length of zip along `pts` (x and z; the depth is read off the jacket): the tape on what is seen from the front
    on the cloth's side of the edge (`into(t)`: the direction into the cloth, in the front view), its own edge AT the
    edge, the teeth from that edge the other way. Returns (rows_t, nrm_line, u_line) for the pull."""
    at, length = ml.polyline(pts)
    k = max(2, int(length / (4.0 * MM)))
    rows_t, rows_b, edge_line, nrm_line, u_line = [], [], [], [], []
    hits = []
    prev_hit = front_y(pts[len(pts) // 2].x + into(Vector((0, 0, 1))).x * 0.004, pts[len(pts) // 2].z + 0.004)
    for j in range(k + 1):
        p_, t_ = at(length * j / k)
        w = into(t_)
        # The tape lies on what is SEEN from the front beside the edge (a ray from the front, 2.5 to 11.5 mm in from the
        # edge): the nearest forward-facing face was the facing behind the edge, and the tape went inside the jacket.
        # A narrow tape is flat: one hit at its far side (TAPE_IN + TAPE_W in from the edge) gives its plane, and its
        # rows run back to the edge in that plane. Read row by row, a 3 mm tape took the rounded rim's tilt at its
        # first row and twisted (15 crossings, 49 teeth left out).
        s_ref = (TAPE_IN + TAPE_W) * MM
        h = front_y(p_.x + w.x * s_ref, p_.z + w.z * s_ref)
        if h is None:
            h = prev_hit
        prev_hit = h
        hits.append((p_, w, h[0].copy(), (h[1] if h[1].y > 0 else -h[1]).copy()))
    # the tape's plane turns evenly along it: where the hem band meets the body the surface's normal jumps, and
    # station by station the tape's planes crossed there (10 crossings at 1.20-1.22 m)
    ns = [h_[3] for h_ in hits]
    for _ in range(4):
        ns = [(ns[max(0, j - 1)] + ns[j] * 2 + ns[min(len(ns) - 1, j + 1)]).normalized() for j in range(len(ns))]
    for (p_, w, h0, _n), nrm in zip(hits, ns):
        h = (h0, nrm)
        base = h[0] + nrm * (TAPE_OFF * MM)
        w3 = (w - nrm * w.dot(nrm)).normalized()
        row_b = [base - w3 * (s_ref - s_) for s_ in (0.0, s_ref / 2, s_ref)]
        row_t = [q + nrm * (TAPE_T * MM) for q in row_b]
        STATIONS.append((row_b[0].copy(), h[0].copy()))
        u = -w3                                                   # out past the edge, in the tape's plane
        rows_t.append(row_t)
        rows_b.append(row_b)
        edge_line.append((row_t[0] + row_b[0]) / 2)
        nrm_line.append(nrm)
        u_line.append(u)
    # Where a flap lies on the front the surface steps by the flap's thickness, and a tape following each hit cut
    # through the flap's edge (51 crossings at 1.45 m). Each row along the tape rides over the step: its depth is the
    # highest hit within four stations (16 mm) either way, then evened, never under the hit itself.
    for i in range(len(rows_b[0]) if ride else 0):               # not the front edge's length: it ends under the flap
        raw = np.array([rows_b[j][i].y for j in range(len(rows_b))])
        up = np.array([raw[max(0, j - 4):j + 5].max() for j in range(len(raw))])
        ev = np.convolve(np.pad(up, 4, mode="edge"), np.ones(9) / 9, mode="valid")
        ev = np.maximum(ev, raw)
        for j in range(len(rows_b)):
            dy = float(ev[j] - raw[j])
            rows_b[j][i].y += dy
            rows_t[j][i].y += dy
    for j in range(len(edge_line)):
        edge_line[j].y = (rows_t[j][0].y + rows_b[j][0].y) / 2
    # the tape as a tree, so a tooth that would cut it is left out
    _tv, _tf, _nr = [], [], len(rows_t[0])
    for j in range(len(rows_t)):
        _tv += [tuple(q) for q in rows_t[j]] + [tuple(q) for q in rows_b[j]]
    for j in range(len(rows_t) - 1):
        a0, b0 = j * 2 * _nr, (j + 1) * 2 * _nr
        for i in range(_nr - 1):
            _tf.append((a0 + i, a0 + i + 1, b0 + i + 1, b0 + i))
            _tf.append((a0 + _nr + i, a0 + _nr + i + 1, b0 + _nr + i + 1, b0 + _nr + i))
        _tf.append((a0, a0 + _nr, b0 + _nr, b0))
    tape = BVHTree.FromPolygons(_tv, _tf)
    zipp.extend(ob.slab(rows_t, rows_b, 104, 104))
    cumz = np.concatenate([[0.0], np.cumsum([(a2 - b2).length for a2, b2 in zip(edge_line[1:], edge_line[:-1])])])
    left_out, _last = 0, None
    for d_ in np.arange(TOOTH * MM / 2, cumz[-1] - TOOTH * MM / 2, TOOTH * MM):
        a_ = min(int(np.searchsorted(cumz, d_, side="right") - 1), len(edge_line) - 2)
        f_ = (d_ - cumz[a_]) / (cumz[a_ + 1] - cumz[a_])
        along = (edge_line[a_ + 1] - edge_line[a_]).normalized()
        n_ = nrm_line[a_].lerp(nrm_line[a_ + 1], f_).normalized()
        u_ = u_line[a_].lerp(u_line[a_ + 1], f_).normalized()
        c_ = edge_line[a_].lerp(edge_line[a_ + 1], f_) + u_ * (TOOTH_OUT * MM)   # from the tape's own edge
        ex, ez, ey = u_ * (3.0 * MM), along * (1.3 * MM), n_ * (0.9 * MM)
        cs = [c_ + ex * a2 + ez * b2 + ey * c2 for a2 in (0.0, 1.0) for b2 in (-1, 1) for c2 in (-1, 1)]
        box = BVHTree.FromPolygons(cs, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (1, 3, 7, 5), (0, 2, 6, 4)])
        if box.overlap(TOPT) or box.overlap(ALL) or box.overlap(tape) or any(box.overlap(o_) for o_ in TAPES) or (_last is not None and box.overlap(_last)):
            left_out += 1
            continue
        _last = box
        for ids_, want in (((0, 1, 3, 2), -ex), ((4, 5, 7, 6), ex), ((0, 1, 5, 4), -ez), ((2, 3, 7, 6), ez), ((1, 3, 7, 5), ey), ((0, 2, 6, 4), -ey)):
            ob.quad(zipp, [cs[i] for i in ids_], want, 104)
    TAPES.append(tape)
    tag_report.update(length_mm=tag_report.get("length_mm", 0) + round(length / MM), teeth_left_out=tag_report.get("teeth_left_out", 0) + left_out)
    return rows_t, nrm_line, u_line


# The zip's path (the user on 1.0.0.8, marking it in red on a screenshot: up the front edge, then out along the lapel's
# lower edge to its tip; "it should terminate at the edge of the collar"): the front edge from the hem band's foot up
# to the lapel's corner, then the lapel's own lower edge. The lapel is the front turned back, so there the tape lies
# on the flap, above the edge, and the teeth point down past it.
TAPES = []
# The zip is PAINTED since 1.0.0.11 (the user on 1.0.0.10: "Having the zipper tape and teeth as a separate object isn't
# working. it's not following the coat edge correctly and there are gaps and open space. I am thinking can we simply
# 'paint it on'?"). This stage then only finds the zip's path and writes it to the report (zip_path, world metres, each
# side from the hem band's foot up the front edge and out along the lapel's edge); tools/texture_hello_owlie.py paints
# the tape and teeth on the jacket's own cloth beside it. --zip-geometry builds the object as before.
ZIP_GEOM = "--zip-geometry" in ARGS
zip_path = {}
ZIP_STOP = float(OPT.get("zip-stop", 14.0)) * MM   # the front edge's tape stops this far under the lapel's corner, clear of the lapel's own
for side, sgn in (("L", 1), ("R", -1)):
    lap = lapel_edge(sgn)
    for _ in range(2):
        lap = [lap[0]] + [(a_ + b_ * 2 + c_) / 4 for a_, b_, c_ in zip(lap, lap[1:], lap[2:])] + [lap[-1]]
    z_corner = lap[0].z
    lap_full = list(lap)
    lap = lap[:len(lap) - int(OPT.get("lap-trim", 2))]           # and stop short of the tip, where the flap is narrower than the tape
    lap = lap[int(OPT.get("lap-skip", 2)):]                     # start 6 mm out from the corner: at the fold the rays beside the edge miss
    line = []
    for z in np.arange(CUT + 0.002, z_corner - (ZIP_STOP if ZIP_GEOM else 0.0), 0.006):
        best = None
        for va, vb in _edges:
            if (va.z - z) * (vb.z - z) < 0:
                q = va.lerp(vb, (z - va.z) / (vb.z - va.z))
                if q.y > 0.04 and q.x * sgn > 0.01 and (best is None or q.x * sgn < best.x * sgn):
                    best = q
        if best is not None:
            line.append(best)
    for _ in range(3):
        line = [line[0]] + [(a_ + b_ * 2 + c_) / 4 for a_, b_, c_ in zip(line, line[1:], line[2:])] + [line[-1]]
    foot = line[0].copy()
    foot.z = CUT - BAND_H + 0.003
    line = [foot] + line
    rep_ = {}
    lap3 = []
    for q in lap_full:                                           # the lapel's edge in depth too: what is seen just above it
        h = front_y(q.x, q.z + 0.0015)
        lap3.append(Vector((q.x, h[0].y if h else (lap3[-1].y if lap3 else line[-1].y), q.z)))
    zip_path[side] = dict(front=[[round(c, 5) for c in q] for q in line], lapel=[[round(c, 5) for c in q] for q in lap3])
    if not ZIP_GEOM:
        zip_report[side] = dict(painted=True, corner_m=[round(lap_full[0].x, 3), round(lap_full[0].z, 3)], tip_m=[round(lap_full[-1].x, 3), round(lap_full[-1].z, 3)])
        continue
    rows_t, nrm_line, u_line = strip(line, lambda t_: Vector((sgn, 0, 0)), sgn, rep_)

    def up_into(t_):
        w = Vector((-t_.z, 0, t_.x))                             # across the path, in the front view
        return (w if w.z > 0 else -w).normalized()
    strip(lap, up_into, sgn, rep_)
    if sgn > 0:
        # The pull, at her left hem: a slider on the tape just above the hem band and its tab lying down the tape over
        # the band, both made from the tape's own stations, so they sit on it and move with it. The first one hung
        # 3 cm below the hem from one point (the user on 1.0.0.9: "the zipper pull is hanging off into space").
        j0 = next(j for j in range(len(rows_t)) if rows_t[j][1].z >= CUT + 0.004)

        def pad(stations, half_w, lift, thick):
            top = [[rows_t[j][1] + u_line[j] * ((a2 - 0.5) * 2 * half_w * MM) + nrm_line[j] * ((lift + thick) * MM) for j in stations] for a2 in (0, 0.5, 1)]
            bot = [[q - nrm_line[j] * (thick * MM) for q, j in zip(row, stations)] for row in top]
            zipp.extend(ob.slab(top, bot, 105, 105))
            zipp.extend(ob.slab(bot, top, 105, 105, walls=""))
        pad(list(range(max(0, j0 - 4), j0 + 1)), 2.5, 1.0, 1.2)   # the tab: 5 x 16 mm
        pad(list(range(j0, j0 + 3)), 3.5, 2.5, 2.2)               # the slider: 7 x 8 mm, over the tab's top
    zip_report[side] = dict(rep_, corner_m=[round(lap[0].x, 3), round(lap[0].z, 3)], tip_m=[round(lap[-1].x, 3), round(lap[-1].z, 3)])
report["zip"] = zip_report
report["zip_path"] = zip_path
ITEM = ["HO_Jacket", "HO_JacketMascot"] + (["HO_Zip"] if ZIP_GEOM else [])
zp = finish("HO_Zip", zipp, sharp=40) if ZIP_GEOM else None
# One zip, moving as one: every vertex (tape, tooth, pull) takes the weights of the jacket under ITS STATION along the
# edge. Weighted each by the jacket vertex nearest itself, a tooth out past the edge and the tape beside it followed
# different vertices, and in game the teeth hung off the tape (the user, 1.0.0.8: "the zipper teeth appear to be hanging
# off into space").
SKD = KDTree(max(1, len(STATIONS)))
for _i, (_e, _a) in enumerate(STATIONS):
    SKD.insert(_e, _i)
SKD.balance()
for v in (zp.data.vertices if zp else ()):
    _, si, _ = SKD.find(zp.matrix_world @ v.co)
    _, ji, _ = JKD.find(STATIONS[si][1])
    for g in zp.vertex_groups:
        g.remove([v.index])
    for gname, w in JW[ji].items():
        (zp.vertex_groups.get(gname) or zp.vertex_groups.new(name=gname)).add([v.index], w, "REPLACE")

# ---- checks -------------------------------------------------------------------------------------------------------
JV, JF = ml.world_mesh(jk, True)
reg = [me.attributes["HO_Region"].data[t.polygon_index].value for t in me.loop_triangles]
torso_v = [v for v in JV if abs(v.x) < 0.17 and v.z < 1.5]
gap = ml.skin_offsets(torso_v, SKIN)
report["torso_off_skin_mm"] = dict(min=round(float(gap.min()), 1), p5=round(float(np.percentile(gap, 5)), 1), median=round(float(np.median(gap)), 1))
others = [nm for nm in ("HO_CropTop", "HO_Mascot", "HO_Belt", "HO_Cutoffs", "HO_Loops") if nm in bpy.data.objects]
meshes = {nm: ml.world_mesh(bpy.data.objects[nm], True) for nm in ITEM}
meshes.update({nm: ml.world_mesh(bpy.data.objects[nm], True) for nm in others})
own_x, pairs = ml.crossings(meshes)
report["self_crossings"] = {nm: own_x[nm] for nm in ITEM}
_sets = ml.keyed(JV, JF)
_t = BVHTree.FromPolygons(JV, JF, all_triangles=True)
_kinds = {}
for a_, b_ in _t.overlap(_t):
    if a_ < b_ and not (_sets[a_] & _sets[b_]):
        ra_, rb2 = sorted((me.attributes["HO_Region"].data[me.loop_triangles[a_].polygon_index].value,
                           me.attributes["HO_Region"].data[me.loop_triangles[b_].polygon_index].value))
        c_ = sum((JV[i] for i in JF[a_]), Vector()) / 3
        zone = f"x{round(abs(c_.x) / 4, 2) * 4:.2f} y{round(c_.y / 4, 2) * 4:.2f} z{round(c_.z / 4, 2) * 4:.2f}"
        _kinds[f"{ra_}x{rb2} {zone}"] = _kinds.get(f"{ra_}x{rb2} {zone}", 0) + 1
_zv, _zf = meshes.get("HO_Zip", ([Vector((9, 9, 9)), Vector((9, 9.001, 9)), Vector((9.001, 9, 9))], [(0, 1, 2)]))
_zs = ml.keyed(_zv, _zf)
_zt = BVHTree.FromPolygons(_zv, _zf, all_triangles=True)
_zk = {}
for a_, b_ in _zt.overlap(_zt):
    if a_ < b_ and not (_zs[a_] & _zs[b_]):
        c_ = sum((_zv[i] for i in _zf[a_]), Vector()) / 3
        k_ = f"x{c_.x:.3f} y{c_.y:.3f} z{c_.z:.3f}"
        _zk[k_] = _zk.get(k_, 0) + 1
report["zip_self_crossing_places"] = dict(sorted(_zk.items()))
_zj = {}
for a_, b_ in _zt.overlap(_t):
    c_ = sum((_zv[i] for i in _zf[a_]), Vector()) / 3
    k_ = f"z{round(c_.z / 5, 2) * 5:.2f} {'L' if c_.x > 0 else 'R'}"
    _zj[k_] = _zj.get(k_, 0) + 1
report["zip_x_jacket_places"] = dict(sorted(_zj.items()))
report["self_crossing_kinds"] =dict(sorted(_kinds.items(), key=lambda kv: -kv[1])[:16])
_top_hits = {}
_tt = BVHTree.FromPolygons(*meshes["HO_CropTop"], all_triangles=True)
for a_, b_ in _t.overlap(_tt):
    c_ = sum((JV[i] for i in JF[a_]), Vector()) / 3
    k_ = f"x{round(abs(c_.x) / 2, 2) * 2:.2f} y{round(c_.y / 2, 2) * 2:.2f} z{round(c_.z / 4, 2) * 4:.2f} r{reg[a_]}"
    _top_hits[k_] = _top_hits.get(k_, 0) + 1
report["top_crossing_places"] = dict(sorted(_top_hits.items(), key=lambda kv: -kv[1])[:14])
_w = [(v - Vector((0, 0, 0))) for v in JV if abs(v.x) > 0.5]
report["cuff_x_range"] = [round(min(abs(v.x) for v in _w), 3), round(max(abs(v.x) for v in _w), 3)]
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items() if (a in ITEM or b in ITEM) and v}
JT = BVHTree.FromPolygons(JV, JF, all_triangles=True)
hit = JT.overlap(SKIN)
torso_hit = [(a, b) for a, b in hit if all(abs(JV[i].x) < 0.2 for i in JF[a])]
report["jacket_x_body_triangle_pairs"] = dict(all=len(hit), torso=len(torso_hit))
_bh = {}
for a_, b_ in torso_hit:
    c_ = sum((JV[i] for i in JF[a_]), Vector()) / 3
    k_ = f"x{round(abs(c_.x) / 4, 2) * 4:.2f} y{round(c_.y / 4, 2) * 4:.2f} z{round(c_.z / 4, 2) * 4:.2f} r{reg[a_]}"
    _bh[k_] = _bh.get(k_, 0) + 1
report["body_crossing_places"] = dict(sorted(_bh.items(), key=lambda kv: -kv[1])[:12])
report["tris"] = dict(tris, HO_Jacket=len(JF), outside=reg.count(100), lining=reg.count(101), band=reg.count(103), cuffs=reg.count(107))
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-jacket.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {json.dumps(v, default=str)[:700]}")

if "preview" in OPT:                                                       # a quick clay look, back faces culled as the game culls them
    out = Path(OPT["preview"])
    out.mkdir(parents=True, exist_ok=True)
    show = {"HO_Jacket": (0.93, 0.62, 0.72, 1), "HO_Zip": (0.6, 0.6, 0.63, 1), "HO_JacketMascot": (0.45, 0.32, 0.24, 1), body.name: (0.78, 0.62, 0.55, 1), "HO_CropTop": (0.95, 0.8, 0.85, 1),
            "HO_Cutoffs": (0.9, 0.9, 0.9, 1), "HO_Belt": (0.9, 0.6, 0.7, 1)}
    for o in bpy.data.objects:
        o.hide_render = o.name not in show
        if o.name in show:
            o.color = show[o.name]
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.cavity_type, sh.show_backface_culling = "STUDIO", "OBJECT", True, "BOTH", True
    sc.render.resolution_x = sc.render.resolution_y = 900
    sc.render.film_transparent = False
    cam = bpy.data.objects.new("cam_preview", bpy.data.cameras.new("cam_preview"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type, cam.data.ortho_scale = "ORTHO", 0.95
    aim = Vector((0, 0, 1.38))
    for name, ang, el in (("front", 180, 0), ("q", 215, 5), ("side", 270, 0), ("back", 0, 0), ("qb", 35, 5), ("under", 180, -45)):
        a, e = math.radians(ang), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = aim + d * 5
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(out / f"p_{name}.png")
        bpy.ops.render.render(write_still=True)
    cam.data.ortho_scale = 0.50
    aim = Vector((0, 0.1, 1.37))
    for name, ang in (("zip_front", 180), ("zip_l", 140), ("zip_r", 220)):
        a = math.radians(ang)
        d = Vector((math.sin(a), -math.cos(a), 0.0))
        cam.location = aim + d * 5
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(out / f"p_{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
