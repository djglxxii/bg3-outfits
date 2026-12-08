"""Kunoichi skirt, test D (2026-12-08): the back half-skirt reshaped so that, from the seat's fullest point down, it hangs
on the surface of the game's own cloth colliders instead of inside them. Changes KN_Skirt and KN_Skirt_Proxy in the
session only; never saves.

Applied (2026-12-08): the user picked D in game ("yes D is better. let's switch to that"), and the workbench was saved
with it (this script, then tools/skin_kunoichi.py --save; backup reference/game/workbench/kunoichi-pre-backD.blend).
The Top, Skirt and Fan ships it from 1.0.0.36. Don't run it again on the saved workbench: it is kept as the record of
how the back was moved, and to redo the move after a re-import of the drape (tools/import_kunoichi_md_skirt.py).

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/kunoichi_skirt_back_d.py --python tools/skin_kunoichi.py
      --python tools/export_kunoichi.py -- --only=clothes --item clothes --clothes-project kunoichi-clothes-d

Why: the user, on 1.0.0.34: the back "seems to cup her buttocks but in reality the garment should just hang". The
game simulates the free cloth against the body's own collider set (HUM_F_NKD_Body_ClothCollider, a capsule down each
thigh and spheres at the hips; a mod cannot change it). Behind the thighs the colliders stand at y -14.3 to -14.6 cm
from z 1.00 to 0.76; the half-skirt as drawn (the Marvelous Designer drape) lies 13-22 mm inside them there, following
the underside of the seat. Held cloth is not simulated, so it stays where it is drawn; free cloth below it is pushed
out onto the two thigh capsules, which makes a step at the held edge and a rounded pouch over each thigh [measured,
docs/validation.md "Kunoichi 1.0.0.34"]. Freeing more of the back (tests C1-C3) put more cloth on the capsules and
looked worse in game. Here the cloth is drawn where the game would put it: on the colliders' surface plus GAP, so the
game has nothing to push and the back hangs as one panel from the seat.

The colliders stand 13 mm out from her seat even at its fullest point (z 1.00), so a back pushed out only from there
down stepped outward under the seat: a shelf in the first try (faded in from z 1.00 to 0.95; the clay's back showed a
light band across both sides). So the push fades in from the channel seam (none) to the seat's fullest point (all):
the back runs out from the waistband like an A-line and hangs straight from the seat, its inner face 23 mm off
the skin at the seat's fullest point (x 6.5 cm, z 1.00; the Top, Skirt and Fan: 4 mm).

Method: each vertex of the back half-skirt's inner face (the proxy, KN_Skirt's first vertices) that lies inside the
colliders at rest is pushed out horizontally (the direction the colliders' depth falls fastest) to GAP outside them;
the push is smoothed over the surface (SMOOTH) and faded in from the channel seam at that angle round
the body (none) to Z_FULL (all). The drawn mesh's other vertices (outer face, binding) move with the inner vertices they were
built from (Gaussian over the nearest, 3 mm). The channels, the sash, the fan and its cord keep their places. Cloth that already hangs outside the colliders (the centre-back fold) does not move.

Behind the thighs only: the push is full to BACK_FULL degrees round from the centre back and gone by BACK_NONE, so the
half-skirt's sides, where her hands pass, keep their shape. Within FAN_NEAR of the fan, which lies on the half-skirt's top at the centre back, and of its cord's tails beside it,
the cloth stays (the fan and its cord hold it), and the push comes in over FAN_FADE beyond; anything still headed into the fan stops FAN_CLEAR short.

Numbers: GAP 3 mm, Z_FULL 1.00 (the seat's fullest point on the cloth, z 0.99-1.00 measured), SMOOTH 15 mm, BACK_FULL 50 and BACK_NONE 75 degrees (the thigh capsules' backs lie within 55 degrees), FAN_NEAR 6 mm, FAN_FADE 20 mm,
FAN_CLEAR 5 mm [mine].
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import cloth_colliders as cc  # noqa: E402
import cloth_cover as cv  # noqa: E402

GAP, Z_FULL, SMOOTH = .003, 1.00, .015
FAN_CLEAR = .005                                      # the drawn outer face 1.5 mm out, the binding 3 [mine]
FAN_NEAR, FAN_FADE = .006, .020                       # no push this near the fan, full this much further out [mine]
BACK_FULL, BACK_NONE = 50, 75                         # degrees round from the centre back: the push in full, none [mine]


def out(*a):
    print("OUT", *a, flush=True)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def verts(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def gauss(P, F, sigma, Q=None):
    """F (per point of P) averaged with a Gaussian of sigma at each point of Q (default P), over points within 2 sigma."""
    kd = KDTree(len(P))
    for i, p in enumerate(P):
        kd.insert(p, i)
    kd.balance()
    Q = P if Q is None else Q
    res = np.zeros((len(Q), F.shape[1]))
    for i, q in enumerate(Q):
        hits = kd.find_range(q, 2 * sigma) or [kd.find(q)]
        j = np.array([h[1] for h in hits])
        g = np.exp(-.5 * (np.array([h[2] for h in hits]) / sigma) ** 2)
        res[i] = g @ F[j] / g.sum()
    return res


# the body's collider set at rest, in the workbench's frame (Blender axes: +x her left, +y front, z up)
skel = ap.Skeleton("HUM_F")
spheres = cc.read_bank(cv.BODY_BANK)[cv.BODY_SET]["spheres"]
at = {s["name"]: (np.array(cc.to_blender((skel.bind[s["bone"]] @ np.array([*s["position"], 1]))[:3])), s["radius"])
      for s in spheres}
SEGS = [(at[a["name"]], at[(b or a)["name"]]) for a, b in cc.capsules(spheres)]


def depth(Q):
    """How far each point lies inside the colliders (negative: outside)."""
    return cv.margin(np.asarray(Q, float), SEGS)


def outward(Q, h=.001):
    """The horizontal direction in which the depth falls fastest."""
    gx = depth(Q + [h, 0, 0]) - depth(Q - [h, 0, 0])
    gy = depth(Q + [0, h, 0]) - depth(Q - [0, h, 0])
    d = -np.c_[gx, gy, np.zeros(len(Q))]
    return d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)


sk, px = bpy.data.objects["KN_Skirt"], bpy.data.objects["KN_Skirt_Proxy"]
assert sk.matrix_world.is_identity and px.matrix_world.is_identity
P, n = verts(sk), len(px.data.vertices)
PX = P[:n].copy()
assert np.abs(verts(px) - PX).max() < 1e-6, "the proxy is not KN_Skirt's inner face"

# the back half-skirt: of the proxy's panel faces (KN_Region 1; 2 is the channels), the connected part further back
reg = np.empty(len(px.data.polygons), np.int32)
px.data.attributes["KN_Region"].data.foreach_get("value", reg)
par = np.arange(n)


def root(a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


panel = np.zeros(n, bool)
for poly, t in zip(px.data.polygons, reg):
    if t == 1:
        vs = list(poly.vertices)
        panel[vs] = True
        for v in vs[1:]:
            par[root(v)] = root(vs[0])
lab = np.array([root(i) for i in range(n)])
parts = [r for r in np.unique(lab[panel])]
back_root = min(parts, key=lambda r: PX[lab == r, 1].mean())
back = panel & (lab == back_root)
out(f"back half-skirt: {back.sum()} of {n} proxy vertices; panel parts {len(parts)}")

# the push: each back vertex to GAP outside the colliders, horizontally, then smoothed and faded in by height
D = np.zeros((n, 3))
B = np.flatnonzero(back)
Q = PX[B].copy()
for _ in range(6):                                    # the union of capsules: out of one may be into the next
    need = depth(Q) + GAP
    m = need > 1e-4
    if not m.any():
        break
    Q[m] += outward(Q[m]) * need[m, None]
D[B] = Q - PX[B]
before = depth(PX[B])
# the seam at each angle round the body: the channels' lowest point within 4 degrees (the back channel rises 30 mm to
# the centre back), as tools/skin_kunoichi.py finds it for the hold
chan = np.zeros(n, bool)
for poly, t in zip(px.data.polygons, reg):
    if t == 2:
        chan[list(poly.vertices)] = True
cy = (P[:, 1].max() + P[:, 1].min()) / 2
ang = np.arctan2(PX[:, 1] - cy, PX[:, 0])
bins = np.radians(np.arange(-180, 181, 2.0))
seam = np.array([PX[chan & (np.abs(ang - b) < np.radians(4)), 2].min() if (chan & (np.abs(ang - b) < np.radians(4))).any()
                 else np.nan for b in bins])
ok = ~np.isnan(seam)
seam_v = np.interp(ang, bins[ok], seam[ok])
w = smooth((seam_v - PX[:, 2]) / np.maximum(seam_v - Z_FULL, .01))
# behind the thighs only: the half-skirt's sides, where her hands pass in the walk, stay as they are (pushed out there
# too, the elf walk's hand crossed the half-skirt's right end at z 0.90-0.975: 14 -> 104 pairs, all the hand's faces)
round_ = np.degrees(np.arctan2(np.abs(PX[:, 0]), cy - PX[:, 1]))
w = w * smooth((BACK_NONE - round_) / (BACK_NONE - BACK_FULL))
for _ in range(3):                                    # smooth, then top up what the smoothing took off
    D[B] = gauss(PX[B], D[B], SMOOTH)
    Q = PX[B] + D[B]
    need = depth(Q) + GAP
    m = need > 1e-4
    Q[m] += outward(Q[m]) * need[m, None]
    D[B] = Q - PX[B]
D[B] = gauss(PX[B], D[B], SMOOTH)
# the fan lies on the half-skirt's top at the centre back (its foot at z 0.979), pressed there by its cord, and the
# cord's tails lie on the panel's top to her left of it: the cloth under them stays, within FAN_NEAR, and the push comes in over FAN_FADE beyond (pushed through, the fan and the
# skirt crossed 773 times at rest)
from mathutils.bvhtree import BVHTree  # noqa: E402
fv, ff = [], []
for name in ("KN_Fan", "KN_FanCord"):                 # the fan, and its cord's knot and tails, which lie on the panel's top
    fo = bpy.data.objects[name]
    k = len(fv)
    fv += [fo.matrix_world @ v.co for v in fo.data.vertices]
    ff += [tuple(k + i for i in p.vertices) for p in fo.data.polygons]
FAN = BVHTree.FromPolygons(fv, ff)
fd = np.array([FAN.find_nearest(Vector(q))[3] for q in PX])
w = w * smooth((fd - FAN_NEAR) / FAN_FADE)
D *= w[:, None]
# the fan's foot rests on the half-skirt just under the seat line (to z 0.979): the push stops FAN_CLEAR short of it, so
# the cloth stays under the fan (first try without this: 73 crossing pairs between the fan and the skirt at rest)
clamped = 0
for i in B:
    L = np.linalg.norm(D[i])
    if L < 1e-5:
        continue
    d_ = D[i] / L
    hit = FAN.ray_cast(Vector(PX[i]), Vector(d_), L + FAN_CLEAR)[0]
    if hit is not None:
        t = (hit - Vector(PX[i])).length
        D[i] = d_ * max(0.0, t - FAN_CLEAR)
        clamped += 1
out(f"under the fan: {clamped} vertices stop {1000 * FAN_CLEAR:.0f} mm short of it")
NEW = PX + D
after = depth(NEW[B])
full = B[(PX[B, 2] <= Z_FULL) & (round_[B] <= BACK_FULL)]          # behind the thighs, below the fade
moved = np.linalg.norm(D, axis=1)
out(f"inside the colliders by more than 1 mm, below z {Z_FULL} and within {BACK_FULL} degrees of the centre back: before {int((depth(PX[full]) > .001).sum())} "
    f"(deepest {1000 * depth(PX[full]).max():.1f} mm), after {int((depth(NEW[full]) > .001).sum())} "
    f"(deepest {1000 * depth(NEW[full]).max():.1f} mm) of {len(full)}")
out(f"moved: {int((moved > .001).sum())} vertices, most {1000 * moved.max():.1f} mm, "
    f"the channels: {int((moved[chan] > 1e-6).sum())}; the seam z {seam_v[back].min():.3f}-{seam_v[back].max():.3f} behind")
for x in (0, .03, .065, .10, .13):
    s = back & (np.abs(PX[:, 0] - x) < .008)
    row = {}
    for z in np.arange(1.03, .75, -.03):
        r = s & (np.abs(PX[:, 2] - z) < .008)
        if r.any():
            row[round(z, 2)] = f"{100 * PX[r, 1].min():.1f}->{100 * NEW[r, 1].min():.1f}"
    out(f"back y (cm) at x {x:+.3f}:", row)

# the drawn mesh: each vertex moves with the inner-face vertices nearest it (the one it was built from, 1.5-6 mm in)
DD = gauss(PX, D, .003, Q=P)
DD[:n] = D
for o, V_ in ((sk, P + DD), (px, NEW)):
    me = o.data
    me.vertices.foreach_set("co", V_.astype(np.float32).ravel())
    me.update()
out(f"KN_Skirt: {int((np.linalg.norm(DD, axis=1) > .001).sum())} of {len(P)} drawn vertices moved")
bpy.context.view_layer.update()
