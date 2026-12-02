"""Dragon Officer stage 3a: the tunic dress's shell, cut from one of Larian's own garments (2026-12-02).

Example and start: HUM_F_CLT_Doublet_Rich_A (reference/game/vanilla/tunics), a fitted doublet with a stand collar and
set-in sleeves; its single wall, its armholes and its weights are kept. What is ours:
- its neck ruff and buttons removed;
- the sleeves cut by one plane square to the upper arm (SLEEVE of the way to the elbow);
- the body lifted clear of the skin: at each height the cloth lies no nearer than CLEAR outside the torso's taut outline
  (the convex hull of that slice), so it spans the cleavage and the hollow of the back and follows the body vertically;
- a skirt grown from the doublet's own hem edge down to HEM: plumb from the widest outline above it (cloth hangs), with
  two front slits on the princess seams from SLIT_TOP down and a shallow point on the centre panel.

Readings from the approved front view (projects/dragon-officer/reference/pack/front.png, 1.3 px/mm, mid 91.65 cm):
hem 84.9 cm at the sides, 81.2 at the centre point; slit apex 97.7; collar top 161.0; belt 117.8-121.9.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/create_dragon_officer_dress.py -- [--save]

Object DO_Dress in collection DO_Tunic. Face attribute DO_Region: 1 body, 2 sleeves, 3 skirt.
"""
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
T0 = time.time()
MM = 0.001
SRC = ROOT / "reference/game/vanilla/tunics/HUM_F_CLT_Doublet_Rich_A.gltf"
SRC_MESH = "HUM_F_CLT_Doublet_Rich_A_Mesh"

SLEEVE = float(OPT.get("sleeve", 0.42))        # of the shoulder-elbow length [mine, from the painted front]
CLEAR = float(OPT.get("clear", 5.0)) * MM      # least stand-off from the torso's taut outline [skill: 4-7 mm]
HEM = float(OPT.get("hem", 0.849))             # m, at the sides [painted front]
POINT = float(OPT.get("point", 0.037))         # m the centre front panel's point hangs below HEM [painted front]
SLIT_TOP = float(OPT.get("slit-top", 0.977))   # m [painted front]
SLIT_X = float(OPT.get("slit-x", 0.085))       # m from the centre: the princess seam at the hem [painted front, about]
SLIT_GAP = float(OPT.get("slit-gap", 20.0)) * MM
SLIT_MIN = float(OPT.get("slit-min", 5.5)) * MM   # half the opening just under the apex: room for both edges' cords [mine]  # half the slit's opening at the hem [mine]
FLARE = float(OPT.get("flare", 0.04))          # m of extra radius per m of drop below the hip [mine: nearly straight]
SKIRT_EASE = float(OPT.get("skirt-ease", 10.0)) * MM  # off the hips' taut outline, reached 12 cm under the cut [mine]
BRIDGE = float(OPT.get("bridge", 0.45))        # how far the cloth goes from the skin's own surface to the taut outline [mine]
HARM = int(OPT.get("harm", 8))                 # harmonics kept in each skirt ring [skill: 8]
ROWS = int(OPT.get("rows", 24))
WAIST = float(OPT.get("waist", 1.20))          # m: where the fall starts, the narrowest level [body; the belt lies 117.8-121.9]
CUT = float(OPT.get("cut", 1.09))              # m: the doublet is cut level here, above its back vent (which reaches 1.082)


def out(*a):
    print("OUT", *a, flush=True)


scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for name in ("DO_Dress",):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
coll = bpy.data.collections.get("DO_Tunic") or bpy.data.collections.new("DO_Tunic")
if coll.name not in scene.collection.children:
    scene.collection.children.link(coll)

# ---- the body: torso points (no arms) and a tree of the whole skin
bw = body.matrix_world
bco = np.array([bw @ v.co for v in body.data.vertices])
gname = {g.index: g.name for g in body.vertex_groups}
ARM = ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula")
arm_w = np.array([sum(g.weight for g in v.groups if any(k in gname[g.group] for k in ARM) and "Scapula" not in gname[g.group])
                  for v in body.data.vertices])
torso = bco[arm_w < 0.5]
body.data.calc_loop_triangles()
btree = BVHTree.FromPolygons([tuple(c) for c in bco], [tuple(t.vertices) for t in body.data.loop_triangles])


def hull2d(p):
    p = sorted(map(tuple, p))
    if len(p) < 3:
        return np.array(p)

    def half(pts):
        h = []
        for q in pts:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h
    lo, up = half(p), half(p[::-1])
    return np.array(lo[:-1] + up[:-1])


NA = 180
ANG = np.linspace(-math.pi, math.pi, NA, endpoint=False)


def outline(z, slab=0.012, xmax=0.30):
    """The torso's taut outline at height z: centre (x, y) and radius at NA angles (convex hull of the slice)."""
    s = torso[(abs(torso[:, 2] - z) < slab) & (abs(torso[:, 0]) < xmax)][:, :2]
    h = hull2d(s)
    c = np.array([0.0, (h[:, 1].min() + h[:, 1].max()) / 2])
    r = np.zeros(NA)
    d = np.stack([np.cos(ANG), np.sin(ANG)], 1)
    a, b = h, np.roll(h, -1, 0)
    for i in range(len(a)):
        e = b[i] - a[i]
        den = d[:, 0] * e[1] - d[:, 1] * e[0]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = ((a[i][0] - c[0]) * e[1] - (a[i][1] - c[1]) * e[0]) / den
            u = ((a[i][0] - c[0]) * d[:, 1] - (a[i][1] - c[1]) * d[:, 0]) / den
        ok = (abs(den) > 1e-12) & (t > 0) & (u >= -1e-9) & (u <= 1 + 1e-9)
        r = np.where(ok, np.maximum(r, t), r)
    return c, r


ZS = np.arange(0.78, 1.50, 0.01)
OUTL = [outline(z) for z in ZS]


def taut(p):
    """Radius of the torso's taut outline towards point p's direction at p's height, and the slice centre."""
    i = int(np.clip(round((p[2] - ZS[0]) / 0.01), 0, len(ZS) - 1))
    c, r = OUTL[i]
    a = math.atan2(p[1] - c[1], p[0] - c[0])
    k = (a + math.pi) / (2 * math.pi) * NA
    k0 = int(math.floor(k)) % NA
    f = k - math.floor(k)
    return c, r[k0] * (1 - f) + r[(k0 + 1) % NA] * f


# ---- Larian's doublet
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(SRC))
new = [o for o in bpy.data.objects if o not in before]
src = next(o for o in new if o.name == SRC_MESH)
mw = src.matrix_world.copy()
me = src.data.copy()
dress = bpy.data.objects.new("DO_Dress", me)
coll.objects.link(dress)
for g in src.vertex_groups:
    dress.vertex_groups.new(name=g.name)
for o in new:
    bpy.data.objects.remove(o, do_unlink=True)
me.transform(mw)
me.materials.clear()

bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.verts.ensure_lookup_table()
seen, isl = set(), []
for v in bm.verts:
    if v.index in seen:
        continue
    st, comp = [v], []
    seen.add(v.index)
    while st:
        a = st.pop()
        comp.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen:
                seen.add(b.index)
                st.append(b)
    isl.append(comp)
isl.sort(key=len, reverse=True)
reg = bm.faces.layers.int.new("DO_Region")
kill = []
for n, comp in enumerate(isl):
    zmin = min(v.co.z for v in comp)
    if n == 0:
        tag = 1
    elif len(comp) > 600 and zmin < 1.3:
        tag = 2
    else:
        kill += comp                                   # the ruff's two layers and the buttons
        continue
    for v in comp:
        for f in v.link_faces:
            f[reg] = tag
out("kept body", len(isl[0]), "sleeves", sum(len(c) for c in isl[1:3]), "removed", len(kill), "verts in", len(isl) - 3, "islands")
bmesh.ops.delete(bm, geom=kill, context="VERTS")

# sleeves: one plane square to the upper arm
for side in "LR":
    sh = rig.matrix_world @ rig.data.bones["Shoulder_" + side].head_local
    el = rig.matrix_world @ rig.data.bones["Elbow_" + side].head_local
    n = (el - sh).normalized()
    p = sh + (el - sh) * SLEEVE
    geom = [f for f in bm.faces if f[reg] == 2 and (f.calc_center_median().x > 0) == (sh.x > 0)]
    geom = list({v for f in geom for v in f.verts} | {e for f in geom for e in f.edges} | set(geom))
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p, plane_no=n, clear_outer=True, clear_inner=False)
    out(f"sleeve {side} cut {SLEEVE:.2f} of the upper arm, at x {p.x:+.3f} z {p.z:.3f}")
geom = [f for f in bm.faces if f[reg] == 1]
geom = list({v for f in geom for v in f.verts} | {e for f in geom for e in f.edges} | set(geom))
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, CUT), plane_no=(0, 0, -1), clear_outer=True, clear_inner=False)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.to_mesh(me)
bm.free()

# one level of subdivision: Larian's wall is 2,800 triangles and the outline shows its facets close up
dress.modifiers.new("sub", "SUBSURF").levels = 1
dress.modifiers["sub"].subdivision_type = "CATMULL_CLARK"
bpy.context.view_layer.objects.active = dress
dress.select_set(True)
bpy.ops.object.modifier_apply(modifier="sub")

# ---- lift the body clear of the torso's taut outline
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
reg = bm.faces.layers.int["DO_Region"]
vtag = {}
for f in bm.faces:
    for v in f.verts:
        vtag[v.index] = min(vtag.get(v.index, 9), f[reg])
need = np.zeros(len(bm.verts))
rad = np.zeros(len(bm.verts))
cen = np.zeros((len(bm.verts), 2))
for v in bm.verts:
    if vtag.get(v.index) != 1 or v.co.z > 1.47:
        continue
    c, r = taut(v.co)
    cen[v.index] = c
    rad[v.index] = math.hypot(v.co.x - c[0], v.co.y - c[1])
    w = 1.0 if abs(v.co.x) < 0.14 else max(0.0, 1 - (abs(v.co.x) - 0.14) / 0.04)   # fade out toward the armhole
    w *= min(1.0, (1.47 - v.co.z) / 0.04)
    dx, dy = (v.co.x - c[0]) / max(rad[v.index], 1e-9), (v.co.y - c[1]) / max(rad[v.index], 1e-9)
    hit = btree.ray_cast(Vector((c[0] + dx, c[1] + dy, v.co.z)), Vector((-dx, -dy, 0)), 1.0)
    own = (1.0 - hit[3]) if hit[0] is not None else r          # the skin's own radius on this ray
    own = min(own, r)
    br = BRIDGE + (1 - BRIDGE) * min(1.0, max(0.0, (1.25 - v.co.z) / 0.10))   # below the waist: the taut outline itself
    need[v.index] = max(0.0, own + br * (r - own) + CLEAR - rad[v.index]) * w
nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
lift = need.copy()
for _ in range(12):                                   # soften the lift, never below what is needed
    sm = np.array([np.mean(lift[n]) if n else 0.0 for n in nb])
    lift = np.maximum(need, 0.5 * lift + 0.5 * sm)
for v in bm.verts:
    if lift[v.index] > 0 and rad[v.index] > 1e-6:
        k = (rad[v.index] + lift[v.index]) / rad[v.index]
        c = cen[v.index]
        v.co.x, v.co.y = c[0] + (v.co.x - c[0]) * k, c[1] + (v.co.y - c[1]) * k
out(f"lift: {int((need > 0).sum())} points raised, most {1000 * need.max():.1f} mm, mean of raised {1000 * need[need > 0].mean():.1f} mm")

# ---- the ridge beside the neck, smoothed away. In game (1.0.0.2) the user saw "an unusual vertical ridge below the collar".
# It is Larian's doublet's own shape: beside the neck its cloth steps forward 9 mm in 2 cm (y 41, 45, 50 mm at x -70, -60,
# -50 mm, z 1.50; the same on the untouched mesh), and the bust's lift adds a 3 mm crest under it at z 1.44. This dress has
# no seam or structure there, so the front between the collar and the bust is relaxed toward its neighbours' mean inside
# a soft window, then kept off the skin [window and passes mine].
def _win(v):
    ax = abs(v.co.x)
    wx = min(1.0, max(0.0, (ax - 0.020) / 0.02)) * min(1.0, max(0.0, (0.125 - ax) / 0.025))
    wz = min(1.0, max(0.0, (v.co.z - 1.385) / 0.03)) * min(1.0, max(0.0, (1.535 - v.co.z) / 0.02))
    return wx * wz if v.co.y > cen_y_front else 0.0


cen_y_front = 0.02
zone = [(v, _win(v)) for v in bm.verts if vtag.get(v.index) == 1]
zone = [(v, w) for v, w in zone if w > 0]
for _ in range(40):
    new = {}
    for v, w in zone:
        nbv = [e.other_vert(v).co for e in v.link_edges]
        avg = sum(nbv, Vector()) / len(nbv)
        new[v] = v.co.y + 0.5 * w * (avg.y - v.co.y)       # forward and back only: the cloth's outline in front view stays
    for v, y in new.items():
        v.co.y = y
low = 0
for v, w in zone:                                      # never nearer the skin than 3 mm
    loc, nor, _, dist = btree.find_nearest(v.co)
    sd = dist if (v.co - loc).dot(nor) >= 0 else -dist
    if sd < 0.003:
        v.co += nor * (0.003 - sd)
        low += 1
out(f"beside the neck: {len(zone)} points relaxed over 40 passes, {low} put back to 3 mm off the skin")

# ---- clear of the true skin. In game (1.0.0.3) a pink dot showed on her left breast: the skin's point through the cloth
# (the lift works from each slice's outline and left 2 points 0.9 mm inside). Every point of the body's cloth below the
# collar, and the middle of every face there, over the front of the chest is now at least SKIN_CLEAR off the skin along the skin's own normal.
SKIN_CLEAR = 0.0045


def _bust(p):                                          # the front of the chest only: under the arm the nearest skin is the arm's,
    return p.y > 0.03 and abs(p.x) < 0.14 and 1.22 < p.z < 1.46   # and pushing off it crumpled the side (1,949 crossings)


pushed = 0
for _pass in range(4):
    moved = 0
    for v in bm.verts:
        if vtag.get(v.index) != 1 or not _bust(v.co):
            continue
        loc, nor, _, dist = btree.find_nearest(v.co)
        sd = dist if (v.co - loc).dot(nor) >= 0 else -dist
        if sd < SKIN_CLEAR:
            v.co += nor * (SKIN_CLEAR - sd)
            moved += 1
    for f in bm.faces:
        if f[reg] != 1:
            continue
        c = f.calc_center_median()
        if not _bust(c):
            continue
        loc, nor, _, dist = btree.find_nearest(c)
        sd = dist if (c - loc).dot(nor) >= 0 else -dist
        if sd < SKIN_CLEAR - 0.001:
            for v in f.verts:
                v.co += nor * (SKIN_CLEAR - sd)
            moved += 1
    pushed += moved
    if not moved:
        break
out(f"skin clearance: {pushed} moves over {_pass + 1} passes to keep the cloth {1000 * SKIN_CLEAR:.1f} mm off the skin")

# ---- the skirt, grown from the doublet's own hem edge
loops, used = [], set()
for e in bm.edges:
    if e.is_boundary and e.index not in used:
        lp, cur, v = [], e, e.verts[0]
        while cur is not None and cur.index not in used:
            used.add(cur.index)
            lp.append(v)
            v = cur.other_vert(v)
            cur = next((x for x in v.link_edges if x.is_boundary and x.index not in used), None)
        loops.append(lp)
hem = min((l for l in loops if len(l) > 30), key=lambda l: np.mean([v.co.z for v in l]))
hz = np.array([v.co.z for v in hem])
out("hem edge of the doublet:", len(hem), "points, z", hz.min().round(3), hz.max().round(3), "; other open edges:", sorted(len(l) for l in loops if l is not hem))
cy = float(np.mean([v.co.y for v in hem]))
ang = np.array([math.atan2(v.co.y - cy, v.co.x) for v in hem])
order = np.argsort(ang)
hem = [hem[i] for i in order]
ang = ang[order]
N = len(hem)
front = [v.co.y > cy for v in hem]


def hem_z(x, is_front):
    if is_front and abs(x) < SLIT_XE:
        return HEM - POINT * (1 - abs(x) / SLIT_XE)
    return HEM


# slit columns: the hem-edge points nearest the princess seams in front
slit_i = []
for sx in (-SLIT_X, SLIT_X):
    cand = [i for i in range(N) if front[i]]
    slit_i.append(min(cand, key=lambda i: abs(hem[i].co.x - sx)))
SLIT_XE = min(abs(hem[si].co.x) for si in slit_i)      # the point belongs to the panel between the slits
cols, cols2 = [], []                                   # per column: verts top to bottom; cols2 is the copy a slit's far side uses
# ---- the profile from the waist to the hem: one continuous fall
# About one fixed centre (0, cy), at each of the hem edge's angles and every centimetre from WAIST down:
#   1. the torso's taut outline plus ease (CLEAR at the waist, SKIRT_EASE from 20 cm below it);
#   2. each level's ring kept to its lowest harmonics and moved out by its worst shortfall (a smooth closed curve);
#   3. going down, the cloth never comes back in: it falls plumb from the widest point, flaring by FLARE;
#   4. taut down its length too: the least curve over those points with no hollow (their upper hull in height and
#      radius), so the side runs from the waist over the hip to the hem with no dip and no corner.
ZP = np.arange(WAIST, HEM - POINT - 0.0101, -0.01)      # top to bottom
dirs = np.stack([np.cos(ang), np.sin(ang)], 1)
PR = np.zeros((N, len(ZP)))
for m, z in enumerate(ZP):
    s = torso[(abs(torso[:, 2] - z) < 0.012) & (abs(torso[:, 0]) < 0.30)][:, :2]
    h = hull2d(s)
    c0 = np.array([0.0, cy])
    r = np.zeros(N)
    pa, pb = h, np.roll(h, -1, 0)
    for q in range(len(pa)):
        e = pb[q] - pa[q]
        den = dirs[:, 0] * e[1] - dirs[:, 1] * e[0]
        with np.errstate(divide="ignore", invalid="ignore"):
            tt = ((pa[q][0] - c0[0]) * e[1] - (pa[q][1] - c0[1]) * e[0]) / den
            uu = ((pa[q][0] - c0[0]) * dirs[:, 1] - (pa[q][1] - c0[1]) * dirs[:, 0]) / den
        ok = (abs(den) > 1e-12) & (tt > 0) & (uu >= -1e-9) & (uu <= 1 + 1e-9)
        r = np.where(ok, np.maximum(r, tt), r)
    PR[:, m] = r + CLEAR + (SKIRT_EASE - CLEAR) * min(1.0, (WAIST - z) / 0.20)
A = np.column_stack([np.ones(N)] + [fn(h_ * ang) for h_ in range(1, HARM + 1) for fn in (np.cos, np.sin)])
short = 0.0
for m in range(len(ZP)):
    ring = A @ np.linalg.lstsq(A, PR[:, m], rcond=None)[0]
    sh_m = max(0.0, float(np.max(PR[:, m] - ring)))
    PR[:, m] = ring + sh_m
    short = max(short, sh_m)
for m in range(1, len(ZP)):
    PR[:, m] = np.maximum(PR[:, m], PR[:, m - 1] + (FLARE * 0.01 if ZP[m] < 1.0 else -1.0))
for i in range(N):                                      # upper hull of (drop, radius): no hollow down the length
    keep = [0]
    for m in range(1, len(ZP)):
        while len(keep) >= 2:
            m0, m1 = keep[-2], keep[-1]
            if (PR[i, m1] - PR[i, m0]) * (m - m0) <= (PR[i, m] - PR[i, m0]) * (m1 - m0):
                keep.pop()
            else:
                break
        keep.append(m)
    PR[i] = np.interp(np.arange(len(ZP)), keep, PR[i, keep])
for _ in range(8):                                      # a pass down each column, to round the hull's corners
    PR[:, 1:-1] = 0.5 * PR[:, 1:-1] + 0.25 * (PR[:, :-2] + PR[:, 2:])
out(f"profile: {len(ZP)} levels from z {WAIST:.2f}; rings of {HARM} harmonics moved out by up to {1000 * short:.1f} mm")


def prof(i, z):
    return float(np.interp(WAIST - z, WAIST - ZP, PR[i]))


def prof_at(a, z):
    k = int(np.argmin(abs(((ang - a + math.pi) % (2 * math.pi)) - math.pi)))
    return prof(k, z)


# Larian's cloth between the waist and the cut is raised onto the same profile, so the fall has no step at the cut
raised, most = 0, 0.0
for v in bm.verts:
    if vtag.get(v.index) != 1 or not (CUT - 0.002 <= v.co.z <= WAIST):
        continue
    r = math.hypot(v.co.x, v.co.y - cy)
    want = prof_at(math.atan2(v.co.y - cy, v.co.x), v.co.z)
    g = min(1.0, max(0.0, (WAIST - v.co.z) / (WAIST - CUT - 0.02)))
    g = g * g * (3 - 2 * g)                             # Larian's own surface at the waist, the profile by 2 cm above the cut
    k = (r + (want - r) * g) / r
    v.co.x, v.co.y = v.co.x * k, cy + (v.co.y - cy) * k
    raised += 1
    most = max(most, abs(want - r) * g)
out(f"waist to cut: {raised} of Larian's points eased onto the profile, by up to {1000 * most:.1f} mm")
RR = np.zeros((N, ROWS + 1))
ZZ = np.zeros((N, ROWS + 1))
for i, v in enumerate(hem):
    zt, zb = v.co.z, hem_z(v.co.x, front[i])
    for k in range(ROWS + 1):
        z = zt + (zb - zt) * k / ROWS
        RR[i, k], ZZ[i, k] = prof(i, z), z
SPREAD = 12                                            # columns each side of a slit that give way to its opening [mine]


def slit_gap(si, z):
    return max(SLIT_MIN, SLIT_GAP * (SLIT_TOP - z) / max(1e-6, SLIT_TOP - ZZ[si, ROWS])) if z < SLIT_TOP else 0.0


for i, v in enumerate(hem):
    col, col2 = [v], [v]
    slit = i in slit_i
    for k in range(1, ROWS + 1):
        r, z = RR[i, k], ZZ[i, k]
        off = 0.0                                      # metres along the ring: the cloth each side of a slit moves aside
        for si in slit_i:
            d = i - si
            if d and abs(d) < SPREAD:
                off += math.copysign(slit_gap(si, z) * (1 - abs(d) / SPREAD), d)

        def at(o):
            a_ = ang[i] + o / r
            return Vector((r * math.cos(a_), cy + r * math.sin(a_), z))
        if slit and z < SLIT_TOP:
            g = slit_gap(i, z)
            col.append(bm.verts.new(at(-g)))           # the side the face before this column uses
            col2.append(bm.verts.new(at(g)))           # the side the face after it uses
        else:
            nv = bm.verts.new(at(off))
            col.append(nv)
            col2.append(nv)
    cols.append(col)
    cols2.append(col2)
for si in slit_i:
    out(f"slit at x {hem[si].co.x:+.3f}: open {1000 * (cols[si][-1].co - cols2[si][-1].co).length:.1f} mm at the hem, {1000 * (cols[si][ROWS // 2 + 6].co - cols2[si][ROWS // 2 + 6].co).length:.1f} mm part way, apex z {SLIT_TOP:.3f}")
for i in range(N):
    j = (i + 1) % N
    a, b = cols2[i], cols[j]
    for k in range(ROWS):
        f = bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
        f[reg] = 3
bm.normal_update()
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me)
bm.free()
me.update()

# ---- weights for the new skirt points: the nearest body vertex's (stage 4 redoes them)
kd = KDTree(len(bco))
for i, c in enumerate(bco):
    kd.insert(c, i)
kd.balance()
names = {g.name for g in dress.vertex_groups}
for v in me.vertices:
    if v.groups:
        continue
    _, bi, _ = kd.find(v.co)
    for g in body.data.vertices[bi].groups:
        n = gname[g.group]
        vg = dress.vertex_groups.get(n) or dress.vertex_groups.new(name=n)
        vg.add([v.index], g.weight, "REPLACE")
dress.parent = rig
m = dress.modifiers.new("Armature", "ARMATURE")
m.object = rig
for p in me.polygons:
    p.use_smooth = True

# ---- measurements
co = np.array([v.co for v in me.vertices])
me.calc_loop_triangles()
tris = len(me.loop_triangles)
d = []
for c in co:
    loc, nor, _, dist = btree.find_nearest(Vector(c))
    d.append(dist if (Vector(c) - loc).dot(nor) >= 0 else -dist)
d = np.array(d)
torso_pts = (co[:, 2] < 1.40) & (co[:, 2] > 1.0) & (abs(co[:, 0]) < 0.17)
ins = co[d < 0]
out("points inside the skin by height:", {f"{z:.1f}": int(((ins[:, 2] >= z) & (ins[:, 2] < z + 0.1)).sum()) for z in np.arange(0.8, 1.6, 0.1)}, "of them |x| > 0.17:", int((abs(ins[:, 0]) > 0.17).sum()))
out(f"DO_Dress {len(co)} points, {tris} triangles; z {co[:, 2].min():.3f}..{co[:, 2].max():.3f}; x {co[:, 0].min():+.3f}..{co[:, 0].max():+.3f}")
out(f"off the skin (torso and skirt): least {1000 * d[torso_pts].min():.1f} mm, 5th pct {1000 * np.percentile(d[torso_pts], 5):.1f}, median {1000 * np.median(d[torso_pts]):.1f}, most {1000 * d[torso_pts].max():.1f}; points inside the skin {int((d[torso_pts] < 0).sum())}")
out(f"whole piece: points inside the skin {int((d < 0).sum())} (sleeves and collar included), deepest {1000 * d.min():.1f} mm")
hemv = co[co[:, 2] < HEM + 0.002]
out(f"hem: side z {HEM:.3f}, centre point {co[:, 2].min():.3f}; width at the hem {1000 * (hemv[:, 0].max() - hemv[:, 0].min()):.0f} mm, depth {1000 * (hemv[:, 1].max() - hemv[:, 1].min()):.0f} mm")
zs_ = np.arange(1.24, HEM + 0.005, -0.02)
sil = np.array([co[(abs(co[:, 2] - z) < 0.012) & (abs(co[:, 0]) < 0.26) & (co[:, 2] < 1.30)][:, 0].max() for z in zs_])
bend = sil[2:] - 2 * sil[1:-1] + sil[:-2]
out("side outline as seen from the front, x in mm every 2 cm from z 1.24 down:", " ".join(f"{1000 * s:.0f}" for s in sil))
out(f"its bend per 2 cm: {1000 * bend.min():+.1f} to {1000 * bend.max():+.1f} mm (above the waist a hollow is the waist itself); hollows of 1 mm or more below z {WAIST - 0.04:.2f}: {int((bend[(zs_[1:-1] < WAIST - 0.04)] > 0.001).sum())}")
from mathutils.bvhtree import BVHTree as _B  # noqa: E402
me.calc_loop_triangles()
_t = _B.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(t_.vertices) for t_ in me.loop_triangles])
for z_ in (1.50, 1.48, 1.46, 1.44):
    ys = [(_t.ray_cast(Vector((x_, 0.5, z_)), Vector((0, -1, 0)), 1.0)[0] or Vector((0, float("nan"), 0))).y * 1000 for x_ in np.arange(-0.12, 0.001, 0.01)]
    bend_ = np.diff(ys, 2)
    out(f"front below the collar, z {z_:.2f}: y in mm from x -120 to 0:", " ".join(f"{y:.0f}" for y in ys), f"; sharpest bend {np.nanmax(np.abs(bend_)):.1f} mm a cm")
out(f"time {time.time() - T0:.1f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
