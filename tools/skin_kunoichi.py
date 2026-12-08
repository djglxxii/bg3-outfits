"""Kunoichi Outfit, stage 4: skin weights for all three items (HUM_F). Run after the create scripts, which rebuild their
pieces and so drop the weights:

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/skin_kunoichi.py -- [--save] [--only=clothes|footwear|accessories] [--mid-x=0.05] [--skirt-sigma=0.035]

Method: references/skinning.md of the bg3-outfit-blender skill. Each piece by what it is:

Top and Skirt (KN_Clothes)
- KN_Skirt (since 2026-12-05, tools/import_kunoichi_md_skirt.py): the channels and the two panels sewn to them, one
  cloth mesh in game with KN_Skirt_Proxy, its inner face. The skin's weights round each point (20 mm, the thighs'
  share kept) down to the held part's foot (HANG_TOP .86-.93), then the hang: SKIRT_LEGS of each thigh by z .80 [example: Mulhorandi's hang].
  KN_ClothFree: 0 on the channels and above HOLD; the proxy grades to 1 over SKIRT_EASE; the drawn mesh is 0 or 1.
- KN_Sash: the cord on the channels' weights; the bow rigid on the channel's at its knot; the tails handed over to the
  skin under them; each end's knot rigid on its tail's end.
- The first skirt (KN_Skirt's four panels, KN_SkirtPiping, KN_SkirtTassels, KN_Belt) is kept as v1_ in v1_KN_Skirt.
- KN_Brief: the Aerobics leotard's own weights (the shell is its faces, cut; the leotard passed in game). The hip cords
  took the first skirt's weights, which always covered them; the new skirt leaves the hips open, so they take the
  leotard's and the skin's.
- KN_Top: a close top with no sleeves: skinlib.fitted_top_weights (the Y2K tee's numbers, as the Mosh Pit crop top),
  trims on the shell's surface.
- KN_TopBands (collar strap with its neck loop, hem band), KN_TopCords (side lacing, the cords across the back) and
  KN_TopBow: what each part lies on, the top's shell or the bare skin, whichever is nearer (a trim that runs past its
  garment follows the skin there), averaged over BAND_SIGMA (a neck band: 6 mm, accessories.md §10). Bows as the belt's.

Leggings and Sandals (KN_Footwear)
- KN_Legging and KN_FootSkin keep the body's own weights (they are its faces), as built.
- KN_LegPiping: the legging's under it, as built.
- KN_Sandals: the sole a Gaussian over the lifted foot and the legging (FOOT_SIGMA), so it bends with the toes as the
  foot does [example: Mulhorandi sandals, 12 mm over the lifted foot, passed in game]; the create script read the legging
  alone, which ends at the toes' bases. The thong, ankle strap, heel strap and its keeper lie on the legging and the foot:
  the weights at their nearest point there, averaged over 3 mm (their cross-sections move as one); the buckle takes the
  weights of the strap point nearest each of its points (the strap's end is threaded through its bars).

Fan and Headband (KN_Accessories)
- KN_Headband: Head_M only (Larian's circlets and headbands are; the Aerobics headband passed so). The export joins it
  to the tails, which follow other bones.
- KN_HeadbandTails (short since 2026-12-06) hang from the knot: Head_M at the knot, the weights of what they lie on (skin, the top's strap and
  bow) from where they first touch it down, blended along the hang (references/skinning.md, "Hanging spans"). They are
  cloth (the user, 2026-12-04): KN_ClothFree is 0 to PIN_DROP below the knot, 1 below (tools/preview_kunoichi_tails.py).
- KN_FanCord: the nearer of the skirt and the skin, averaged along the cord; over the fan the fan's set, handed back to
  its own from FAN_IN to FAN_OUT off the centre line (a rigid part's hand-over over a wide band: the Sock Hop buckle).
  Its knot (since 2026-12-06, tag 15) takes the cord's weights where it is tied; its tails, lying on the skirt's back,
  are handed over from the knot's set to the skirt's (HIP_TAIL), end knots rigid at their centres, as the sash's tails.
- KN_Fan: rigid, the cord's weights where it crosses the fan's back (what hangs takes its support's weights).

Numbers: [example] a piece that passed in game, [mine] my choice.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
ONLY = OPT.get("only")
REPORT = Path(OPT.get("report", ROOT / "projects/kunoichi/review/stage4-skin.json"))

SKIRT_SIGMA = float(OPT.get("skirt-sigma", .035))   # [example: Dragon Officer]
MID_X = float(OPT.get("mid-x", .05))                # [example: Dragon Officer]
LEG_FROM = float(OPT.get("leg-from", 1.00))          # [example: Pop Princess pleats, 1.00 and 0.93]
LEG_FULL = float(OPT.get("leg-full", .93))
APEX = 1.030 - .0068                                # the slits' tops (targets.json apex 103.0 cm above the sole) [pack]
# Z_STRAP (the 1.0.0.1 shell's top row) retired with the drape, 2026-12-04
_Z_STRAP = 1.5132                                    # the shell's top row, where the halter strap starts [tools/create_kunoichi_top.py Z_PEAK, printed 2026-12-04]
LAYER_R, LAYER_Z, HEM_R = .010, 1.45, .012           # [mine] the panels' overlap; below the strap; the hem bands' reach
BAND_SIGMA = .006                                   # bands and cords on the skin [example: a neck band, 6 mm]
CROSS_SIGMA = float(OPT.get("cross-sigma", .012))   # the back's cords, which cross each other: one smoothed field [mine]
CORD_SIGMA = .008                                   # the belt and hip cords along their run [mine: about 2x their radius]
SKIRT_NEAR = .020                                   # the skirt's skin weights averaged over this [example: Mulhorandi, 20 mm, passed in game]
HANG_TOP = tuple(float(x) for x in OPT.get("hang-top", ".84,.89").split(","))                              # the skin's weights above, the hang below [mine: to HOLD]
# .84-.89 since 1.0.0.16: the drawn skirt is held down to about z .907 at the sides; with .86-.93 its lowest held rows
# blended into the hang, and the elf's idle (ELF_F's own loop) turned the thigh 4 mm through the half-skirt's left end
# at z .915, seen in game; below .89 the whole held part keeps the skin's weights: elf idle 7 -> 0, human loops unchanged
SKIRT_LEGS = float(OPT.get("skirt-legs", .5))        # the thighs' share by z .80 [mine]
HOLD = .97                                          # the panels pinned above this [example: the Mulhorandi wrap's hold, passed in game].
                                                    # 1.045 (2 cm under the channels' seam) left the rows within two rings of
                                                    # the simulated cloth 33-48 mm inside the body's colliders at z 1.00-1.06,
                                                    # a shelf in the making (references/cloth.md §3); at .95-1.00, 18-22 mm
SKIRT_EASE = tuple(float(x) for x in OPT.get("skirt-ease", ".12,.12").split(","))   # graded to free over this, front panel and back half-skirt [example: Sock Hop 12 cm in front]
# 12 cm behind too since 1.0.0.23 (2026-12-06): with Mulhorandi's 25 cm the seat and thigh came through the back in the
# sneak walk (z .875, up to 30 mm through the skinned shape, which the grade still held 52-88 %), seen in game. The user
# tried 12 and 4 cm (1.0.0.22 tests B and C): "Both fix the issue, but I think B has the best looking physics in the
# way it moves" (references/cloth.md §4)
TAIL_IN, TAIL_OUT = .015, .060                      # bow tails: the knot's set to here, their surface's from here [mine]
NAPE_TAIL = (.005, .025)                            # the nape bow's tails lie on the upper back from just under the knot:
                                                    # on the knot's set to 60 mm, the back came 16 mm through them with the
                                                    # head bowed (sneak_end, corpse; made-to-measure top) [mine]
HIP_TAIL = (.005, .025)                             # the hip cord's tails: the knot's set to here, the skirt's from here [mine; as NAPE_TAIL]
FAN_IN, FAN_OUT = .035, .090                        # the hip cord: the fan's set within FAN_IN of the centre line, its own past FAN_OUT [mine; Sock Hop buckle 80 mm]
PANEL_ARM = float(OPT.get("panel-arm", 1.01))        # the top's shell reads skin up to this arm share [mine; the tee's 0.65 had sleeves]
HANG = float(OPT.get("hang", .09))                  # the headband tails: Head_M to the weights of what lies under them over this [mine]
PIN_DROP = float(OPT.get("pin_drop", .004))          # the tails' pin ends this far below the knot's bottom [mine]
FOOT_SIGMA = .010                                   # [mine; Mulhorandi 12 mm]
ARM = ("Shoulder", "Elbow", "Wrist")

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
ARM_SHARE = np.array([sum(x for b, x in w.items() if b.startswith(ARM) or "Finger" in b) for w in BW])
report = {}


def out(*a):
    print("OUT", *a, flush=True)


# --- dense weights --------------------------------------------------------------------------------------------------------
def dense(ws):
    W = np.zeros((len(ws), len(BONES)))
    for i, w in enumerate(ws):
        for b, x in w.items():
            W[i, IX[b]] += x
    return W


def finish(W, min_w=sl.MIN_W):
    W = np.array(W, float)
    order = np.argsort(-W, axis=1)
    np.put_along_axis(W, order[:, 4:], 0, axis=1)
    W[W < min_w] = 0
    return W / W.sum(1, keepdims=True)


def dicts(W):
    W = finish(W)
    return [{BONES[j]: float(W[i, j]) for j in np.flatnonzero(W[i])} for i in range(len(W))]


def bind(o, W):
    ws = dicts(W)
    sl.bind(o, rig, ws)
    s = sl.summary(o, ws)
    out(s)
    report[o.name] = s
    return finish(W)


def verts(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def gauss(P, W, sigma, label=None):
    """Gaussian average of W over points within 2 sigma; with label, only between points of one label, or where either
    is -1 (shared)."""
    kd = KDTree(len(P))
    for i, p in enumerate(P):
        kd.insert(p, i)
    kd.balance()
    outW = np.zeros_like(W)
    for i, p in enumerate(P):
        hits = kd.find_range(p, 2 * sigma)
        j = np.array([h[1] for h in hits])
        d = np.array([h[2] for h in hits])
        if label is not None and label[i] >= 0:
            ok = (label[j] == label[i]) | (label[j] < 0)
            j, d = j[ok], d[ok]
        g = np.exp(-.5 * (d / sigma) ** 2)
        outW[i] = g @ W[j] / g.sum()
    return outW


def islands(o):
    n = len(o.data.vertices)
    par = np.arange(n)

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for e in o.data.edges:
        a, b = f(e.vertices[0]), f(e.vertices[1])
        if a != b:
            par[a] = b
    r = np.array([f(i) for i in range(n)])
    return [np.flatnonzero(r == k) for k in np.unique(r)]


class Source:
    """A surface to read weights off: an object's triangles (keep chooses them) with dense weights per vertex."""

    def __init__(self, o, W, keep=None, P=None):
        self.src = sl.SkinSource(o, keep, weights=list(range(len(W))), verts=[Vector(p) for p in (P if P is not None else verts(o))])
        self.W = W

    def at(self, p):
        q, _, k, d = self.src.tree.find_nearest(Vector(p))
        a, b, c = (self.src.verts[i] for i in self.src.tris[k])
        from mathutils.geometry import barycentric_transform
        lam = np.maximum(barycentric_transform(q, a, b, c, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), 0)
        lam = lam / (lam.sum() or 1)
        return lam @ self.W[list(self.src.tris[k])], d

    def many(self, P):
        r = [self.at(p) for p in P]
        return np.array([w for w, _ in r]), np.array([d for _, d in r])


def nearer(P, sources):
    """Each point takes the weights of the nearest of several sources."""
    best, dist = None, None
    for s in sources:
        W, d = s.many(P)
        if best is None:
            best, dist = W, d
        else:
            m = d < dist
            best[m], dist[m] = W[m], d[m]
    return best, dist


BWD = dense(BW)


def skin(keep):
    return Source(body, BWD, keep, P=np.array([v[:] for v in BV]))


def arm_ok(t, limit=.3):
    return max(ARM_SHARE[i] for i in t.vertices) < limit


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def swap_cols():
    idx = []
    for b in BONES:
        s = b
        for a, c in (("_L_", "_R_"), ("_R_", "_L_")):
            if a in b:
                s = b.replace(a, c)
                break
        else:
            if b.endswith("_L"):
                s = b[:-2] + "_R"
            elif b.endswith("_R"):
                s = b[:-2] + "_L"
        idx.append(IX.get(s, IX[b]))
    return np.array(idx)


SWAP = swap_cols()


def bows(o, P, base, tail_in=TAIL_IN, tail_out=TAIL_OUT):
    """Knots (128-vertex spheres) with their loops rigid on the base weights under the knot; tails (islands that start at a
    knot and run more than 35 mm down) handed over from the knot's set to their own; tassels (the small islands under a
    tail's end) rigid on that end. Returns the new weights and what it found."""
    W = base.copy()
    isl = islands(o)
    knots = [i for i in isl if len(i) == 128]
    kc = [P[i].mean(0) for i in knots]
    rest = [i for i in isl if len(i) != 128]
    found = dict(knots=len(knots), loops=0, tails=0, tassels=0)
    tails = []
    small = []
    for i in rest:
        if len(i) in (96, 86, 61, 73):                         # 73: a threaded tassel's skirt (kunoichi_lib.tassel,
            small.append(i)                                    # threaded; its head is the 86-vertex ball)
            continue
        if not knots:
            continue
        dk = [np.linalg.norm(P[i] - c, axis=1).min() for c in kc]
        k = int(np.argmin(dk))
        if dk[k] > .012:
            continue                                            # a cord run, not part of a bow
        if np.ptp(P[i][:, 2]) > .035:                          # a tail, or a cord run that ends at the knot: handed over
            d = np.linalg.norm(P[i] - kc[k], axis=1)
            s = smooth((d - tail_in) / (tail_out - tail_in))[:, None]
            W[i] = (1 - s) * KSET[o.name][k] + s * base[i]
            if len(i) < 600 and P[i][:, 2].min() < kc[k][2] - .03:
                tails.append(i)
                found["tails"] += 1
            else:
                found["runs"] = found.get("runs", 0) + 1
        else:
            W[i] = KSET[o.name][k]
            found["loops"] += 1
    for k, i in enumerate(knots):
        W[i] = KSET[o.name][k]
    for i in small:                                            # loop, head and skirt of a tassel: under the nearest tail's end
        c = P[i].mean(0)
        ends = [(np.linalg.norm(P[t][np.argmin(P[t][:, 2])] - c), t) for t in tails]
        if not ends:
            continue
        distance, t = min(ends, key=lambda e: e[0])
        if distance > .045:                                    # a tassel must hang near the end of its cord
            W[i] = base[i].mean(0)                             # a small fastening follows its own support
            continue
        lo = t[np.argsort(P[t][:, 2])[:8]]
        W[i] = W[lo].mean(0)
        found["tassels"] += 1
    return W, found, knots, kc


KSET = {}


def knot_sets(o, P, src_fn):
    isl = islands(o)
    kc = [P[i].mean(0) for i in isl if len(i) == 128]
    KSET[o.name] = [src_fn(c) for c in kc]
    return kc


def edge_lengths(o, P):
    E = np.array([tuple(e.vertices) for e in o.data.edges])
    return E


# ==================================================================================================== Top and Skirt
if ONLY in (None, "clothes"):
    # The skirt since 2026-12-05 (tools/import_kunoichi_md_skirt.py): one cloth mesh, the two channels and the panels
    # sewn to them, moved in game by KN_Skirt_Proxy (the drape's own sheet: KN_Skirt's inner face, vertex for vertex).
    # Its weights are what skinning gives the pinned part and the drive's target for the free part (references/cloth.md
    # §3; tools/mulhorandi_lib.py hang): the skin's weights round each point (SKIRT_NEAR, arms left out, each side its
    # own half), the thighs' share kept, down to HANG_TOP (the held part ends at HOLD .97); under it, more and more of
    # each thigh (left and right blended across the middle), SKIRT_LEGS of it by z .80, the rest on the pelvis.
    # With the thighs' share moved to the pelvis and the hang from .98 to 1.05 (Mulhorandi's), the seat came through the
    # held part in idle (200 pairs) and the run (341); kept and from .90 to .97, 88 and 47; the sprint's thigh into the
    # front panel 280 -> 368 [measured, pinned faces only, 2026-12-05; docs/validation.md Kunoichi 1.0.0.13]. The 88 in
    # idle were the half-skirt's side over the widest of the hip (z .94), which the user saw in game; from .86 to .93,
    # 0 in idle, walk and run (1.0.0.14).
    # The first skirt's weights (four panels, skinned, no cloth) went with it into v1_KN_Skirt.
    sk = bpy.data.objects["KN_Skirt"]
    P = verts(sk)
    SL = skin(lambda t, c: c.x > -.01 and .80 < c.z < 1.25 and arm_ok(t))
    SR = skin(lambda t, c: c.x < .01 and .80 < c.z < 1.25 and arm_ok(t))
    N = np.zeros((len(P), len(BONES)))
    left = P[:, 0] >= 0
    N[left] = SL.many(P[left])[0]
    N[~left] = SR.many(P[~left])[0]
    N = gauss(P, N, SKIRT_NEAR)
    legm = np.array([b.startswith(("Hip", "Knee", "Ankle", "Toes")) for b in BONES])
    if OPT.get("skirt-thighs", "keep") == "pelvis":       # until 2026-12-05: the seat came through the held part in idle
        N[:, IX["Root_M"]] += N[:, legm].sum(1)
        N[:, legm] = 0
    if OPT.get("skirt-back") == "pelvis":
        # --skirt-back=pelvis (test, 2026-12-08): the back's thigh share (73% on the hip twist bones over the seat) on the
        # pelvis, so the held part hangs from the waist instead of riding each buttock (the user: "looks pinned to the
        # character's butt about half way down"); full behind (y < -.07), none at the sides (y > -.02), where the elf
        # idle's thigh needs it (1.0.0.16)
        bk = smooth((-.02 - P[:, 1]) / .05)
        N[:, IX["Root_M"]] += bk * N[:, legm].sum(1)
        N[:, legm] *= (1 - bk)[:, None]
    top = smooth((P[:, 2] - HANG_TOP[0]) / (HANG_TOP[1] - HANG_TOP[0]))[:, None]
    f = SKIRT_LEGS * smooth((1.02 - P[:, 2]) / (1.02 - .80))[:, None]
    lf = smooth((P[:, 0] + .06) / .12)[:, None]
    one = lambda b: np.eye(len(BONES))[IX[b]]                     # noqa: E731
    W = top * N + (1 - top) * ((1 - f) * one("Root_M") + f * (lf * one("Hip_L") + (1 - lf) * one("Hip_R")))
    W_SK = bind(sk, W)
    SKS = Source(sk, W_SK)
    # the cloth paint (exported as COLOR_0 red, tools/export_kunoichi.py): the channels and the panels' tops pinned down
    # to HOLD; under it the proxy grades to free over SKIRT_EASE (front panel, back half-skirt); the drawn mesh is 0 or 1,
    # free where the proxy is a quarter or more (references/cloth.md §4)
    pc = np.empty(len(sk.data.polygons), np.int32)
    sk.data.attributes["KN_Region"].data.foreach_get("value", pc)
    chan = np.zeros(len(P), bool)
    for poly, t in zip(sk.data.polygons, pc):
        if t == 2:
            chan[list(poly.vertices)] = True
    front = P[:, 1] > .03
    ease = np.where(front, SKIRT_EASE[0], SKIRT_EASE[1])
    # since 1.0.0.14 the back channel rises to the centre back (tools/kunoichi_md_skirt.py BACK_RISE): the hold rises
    # with the seam at each angle, so the same length of cloth is held under it all round
    CH = P[chan]
    cy = (P[:, 1].max() + P[:, 1].min()) / 2
    ang = lambda Q: np.arctan2(Q[:, 1] - cy, Q[:, 0])                  # noqa: E731
    bins = np.radians(np.arange(-180, 181, 2.0))
    seam = np.array([CH[np.abs(ang(CH) - b) < np.radians(4), 2].min() if (np.abs(ang(CH) - b) < np.radians(4)).any()
                     else np.nan for b in bins])
    ok = ~np.isnan(seam)
    seam_v = np.interp(ang(P), bins[ok], seam[ok])
    hold = HOLD + np.maximum(seam_v - np.nanmin(seam), 0)
    grade = np.where(chan, 0.0, np.clip((hold - P[:, 2]) / ease, 0, 1))
    out(f"skirt hold: {HOLD} at the sides, up to {hold.max():.3f} at the centre back")
    free = (grade >= .25).astype(np.float32)
    a = sk.data.attributes.get("KN_ClothFree") or sk.data.attributes.new("KN_ClothFree", "FLOAT", "POINT")
    a.data.foreach_set("value", free)
    px = bpy.data.objects["KN_Skirt_Proxy"]
    n = len(px.data.vertices)
    PX = verts(px)
    assert np.abs(PX - P[:n]).max() < 1e-6, "the proxy is not KN_Skirt's inner face"
    sl.bind(px, rig, dicts(W_SK[:n]))
    a = px.data.attributes.get("KN_ClothFree") or px.data.attributes.new("KN_ClothFree", "FLOAT", "POINT")
    a.data.foreach_set("value", grade[:n].astype(np.float32))
    out(f"skirt cloth: held above z {HOLD}; drawn {int(free.sum())} of {len(free)} vertices free; proxy {n} particles, "
        f"{int((grade[:n] >= 1).sum())} wholly free, {int(((grade[:n] > 0) & (grade[:n] < 1)).sum())} graded")
    report["skirt_cloth"] = dict(hold=HOLD, ease=SKIRT_EASE, legs=SKIRT_LEGS, free=int(free.sum()), particles=n)

    # The sash (KN_Sash): the cord runs inside the channels and over the open hips on the channels' weights (a taut cord
    # between two pinned ends); the bow's knot and loops rigid on the channel's weights at the knot; the tails hang from
    # the knot and lie on her hip and thigh: handed over from the knot's set to the skin's under them (TAIL_IN to
    # TAIL_OUT); each end's knot rigid on its tail's end.
    sa = bpy.data.objects["KN_Sash"]
    SP = verts(sa)
    chan_src = Source(sk, W_SK, keep=lambda t, c: pc[t.polygon_index] == 2)
    # Across each open hip the cord is taut between the two channels' ends: its weights blend from one end's to the
    # other's by angle. Read off the nearest channel point, the knot (half-way across the left gap) took whichever end
    # was nearer, and a re-drape flipped it (1.0.0.14 trial: the sash through the body 84 -> 398 pairs in the walk).
    cy_ = (P[:, 1].max() + P[:, 1].min()) / 2
    CHP = P[chan]
    cha = np.degrees(np.arctan2(CHP[:, 1] - cy_, CHP[:, 0]))
    gaps = []
    for lo_, hi_ in ((-10, 90), (90, 190)):                           # her left, her right
        aa = np.where(cha < -90, cha + 360, cha)
        occ = np.zeros(hi_ - lo_, bool)
        occ[np.clip(np.floor(aa[(aa >= lo_) & (aa < hi_)] - lo_).astype(int), 0, hi_ - lo_ - 1)] = True
        runs, k = [], 0
        while k < len(occ):
            if not occ[k]:
                j = k
                while j < len(occ) and not occ[j]:
                    j += 1
                runs.append((k, j))
                k = j
            k += 1
        g0, g1 = max(runs, key=lambda r: r[1] - r[0])
        gaps.append((lo_ + g0 - .5, lo_ + g1 + .5))

    def end_w(a_end, z):
        aa = np.where(cha < -90, cha + 360, cha)
        near = np.abs(aa - a_end) < 3
        q = CHP[near][np.argmin(np.abs(CHP[near, 2] - z))]
        return chan_src.at(Vector(q))[0]

    def cord_w(p):
        a = math.degrees(math.atan2(p[1] - cy_, p[0]))
        a = a + 360 if a < -90 else a
        for a0, a1 in gaps:
            if a0 < a < a1:
                t = smooth((a - a0) / (a1 - a0))
                return (1 - t) * end_w(a0, p[2]) + t * end_w(a1, p[2])
        return None
    out("sash: open hips (deg)", [(round(a0), round(a1)) for a0, a1 in gaps])
    base = chan_src.many(SP)[0]
    for i, p_ in enumerate(SP):
        w_ = cord_w(p_)
        if w_ is not None:
            base[i] = w_
    base = gauss(SP, base, CORD_SIGMA)
    if OPT.get("bow-on", "channel") == "skin":
        bow_src = skin(lambda t, c: c.x > 0 and .90 < c.z < 1.15 and arm_ok(t))
        kc = knot_sets(sa, SP, lambda c: bow_src.at(c)[0])
    else:
        kc = knot_sets(sa, SP, lambda c: cord_w(np.array(c)) if cord_w(np.array(c)) is not None else chan_src.at(c)[0])
    low = SP[:, 2] < kc[0][2] - .010
    base[low] = gauss(SP[low], skin(lambda t, c: c.x > 0 and .85 < c.z < 1.15 and arm_ok(t)).many(SP[low])[0], CORD_SIGMA)
    W, found, _, _ = bows(sa, SP, base)
    out("sash bow:", found)
    bind(sa, W)

    br = bpy.data.objects["KN_Brief"]
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(ROOT / "reference/game/workbench/aerobics.blend")) as (src, dst):
        dst.objects = ["AER_Leotard"]
    leo = dst.objects[0]
    LEO = Source(leo, dense(sl.vertex_weights(leo)))
    RP = verts(br)
    W, _ = nearer(RP, [LEO, skin(lambda t, c: .85 < c.z < 1.25 and arm_ok(t))])
    tags = np.zeros(len(br.data.polygons), int)
    br.data.attributes["KN_Region"].data.foreach_get("value", tags)
    cordv = np.unique(np.concatenate([list(p.vertices) for p, t in zip(br.data.polygons, tags) if t == 6]))
    # the hip cords: on the leotard's and the skin's weights. Until 1.0.0.12 they took the first skirt's, which always
    # covered them; the new skirt leaves the hips open (2026-12-05)
    bind(br, W)
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o)

    top = bpy.data.objects["KN_Top"]
    # no sleeves, so the shell reads all the skin under it, the armhole's included (panel_arm=PANEL_ARM): on the default
    # 0.65 the upper outer bust skin came through it with the arms forward (fall, flowers, landing, jump renders)
    w_top = sl.fitted_top_weights(top, body, "KN_Region", panel_tags=(1, 7), trims="surface", panel_arm=PANEL_ARM)
    # A ray-cast 'bridge' (each shell vertex more than 8 mm off the skin on the skin its inward normal meets) was tried
    # for the upper outer edge and changed nothing: the shell stays 6-10 mm off the skin in the jump, fall, flowers and
    # landing; what showed there was the shoulder in front of it (handbook, Kunoichi stage 4).
    W_TOP = dense(w_top)
    # The drape's two panels overlap at the front (the wrap; her right panel under). Each reads the skin under itself, so
    # in poses the layers crossed (3580 pairs in 939 poses). Within LAYER_R of the other panel, each vertex moves halfway
    # to the other layer's weights at its nearest point there, fading out by LAYER_R, so the overlap moves as one layer.
    TPV = verts(top)
    par = list(range(len(TPV)))

    def _r(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for pg in top.data.polygons:                 # the panels part below the strap, which joins them at the nape
        if TPV[list(pg.vertices), 2].mean() < LAYER_Z:
            for i in pg.vertices[1:]:
                par[_r(i)] = _r(pg.vertices[0])
    lab = np.array([_r(i) for i in range(len(TPV))])
    roots = [r for r, n in zip(*np.unique(lab, return_counts=True)) if n > 500]
    assert len(roots) == 2, roots
    W_T = W_TOP.copy()
    for a_, b_ in ((roots[0], roots[1]), (roots[1], roots[0])):
        other = Source(top, W_TOP, keep=lambda t, c, b_=b_: lab[t.vertices[0]] == b_ and c.z < LAYER_Z)
        ids = np.flatnonzero(lab == a_)
        Wo, d = other.many(TPV[ids])
        f = smooth((LAYER_R - d) / (LAYER_R - LAYER_R / 3))[:, None] / 2
        W_T[ids] = (1 - f) * W_TOP[ids] + f * Wo
        out(f"panel layers: {int((d < LAYER_R).sum())} of {len(ids)} vertices within {1000 * LAYER_R:.0f} mm of the other panel")
    W_TOP = bind(top, W_T)
    TOPS = Source(top, W_TOP)
    SKIN_T = skin(lambda t, c: c.z > 1.12 and arm_ok(t, .5))

    bd = bpy.data.objects["KN_TopBands"]
    DP = verts(bd)
    W, _ = nearer(DP, [TOPS, SKIN_T])
    W = gauss(DP, W, BAND_SIGMA)
    # The front hem bands are sewn to the panels' hems: they take the panel's weights at its hem (its nearest point),
    # wholly within HEM_R of the panel [mine]. Read off the skin they crossed the hems 15165 times in 780 poses.
    Wt, dt = TOPS.many(DP)
    f = smooth((HEM_R * 2 - dt) / HEM_R)[:, None]
    W = (1 - f) * W + f * Wt
    out(f"hem bands: {int((dt < HEM_R).sum())} of {len(DP)} vertices on the panels' weights")
    # The made-to-measure top's bands are three parts: band and collar L, band and collar R (each wraps past the centre
    # line; her left over her right in front) and the back band. Like the panels, where the two wrap bands lie within
    # LAYER_R of each other each moves halfway to the other's weights: read apart they crossed 686 pairs in the inspect.
    BI = islands(bd)
    wraps = sorted([i for i in BI if len(i) > 1500], key=len)
    if len(wraps) == 2:
        W0 = W.copy()
        for a_, b_ in ((wraps[0], wraps[1]), (wraps[1], wraps[0])):
            keep = set(b_.tolist())
            other = Source(bd, W0, keep=lambda t, c, keep=keep: t.vertices[0] in keep)
            Wo, d = other.many(DP[a_])
            f = smooth((LAYER_R - d) / (LAYER_R - LAYER_R / 3))[:, None] / 2
            W[a_] = (1 - f) * W0[a_] + f * Wo
            out(f"wrap bands: {int((d < LAYER_R).sum())} of {len(a_)} vertices within {1000 * LAYER_R:.0f} mm of the other")
    W_BANDS = bind(bd, W)
    BANDS = Source(bd, W_BANDS)
    # Since the made-to-measure drape (2026-12-04) the halter strap is the panels' own cloth, and KN_TopBands holds the
    # two wrap bands (band, collar and hem band of each side) and the back band.

    bw = bpy.data.objects["KN_TopBow"]
    WP = verts(bw)
    base, _ = nearer(WP, [TOPS, BANDS, SKIN_T])                 # it sits on the strap at the nape (KN_Top since the drape)
    knot_sets(bw, WP, lambda c: nearer(np.array([c]), [TOPS, BANDS, SKIN_T])[0][0])
    W, found, _, _ = bows(bw, WP, gauss(WP, base, BAND_SIGMA), *NAPE_TAIL)
    out("nape bow:", found)
    W_BOW = bind(bw, W)

    cd = bpy.data.objects["KN_TopCords"]
    CP = verts(cd)
    base, _ = nearer(CP, [TOPS, BANDS, SKIN_T])
    knot_sets(cd, CP, lambda c: nearer(np.array([c]), [TOPS, BANDS, SKIN_T])[0][0])
    W, found, _, _ = bows(cd, CP, gauss(CP, base, CROSS_SIGMA))
    out("cord bows:", found)
    bind(cd, W)

# ==================================================================================================== Leggings and Sandals
if ONLY in (None, "footwear"):
    lg, fs, sd = (bpy.data.objects[n] for n in ("KN_Legging", "KN_FootSkin", "KN_Sandals"))
    Q = np.r_[verts(lg), verts(fs)]
    WQ = np.r_[dense(sl.vertex_weights(lg)), dense(sl.vertex_weights(fs))]
    SP = verts(sd)
    W = np.zeros((len(SP), len(BONES)))
    for i, q in enumerate(SP):
        side = Q[:, 0] * q[0] > 0
        d = np.linalg.norm(Q[side] - q, axis=1)
        g = np.exp(-.5 * ((d - d.min()) / FOOT_SIGMA) ** 2)
        W[i] = g @ WQ[side] / g.sum()
    # the thong, ankle strap and heel edges lie on the legging and foot: their weights at the nearest point there, as a
    # part on a bending surface (the Gaussian let the instep's bend through the thong in the jump: 922 pairs)
    tags = np.zeros(len(sd.data.polygons), int)
    sd.data.attributes["KN_Region"].data.foreach_get("value", tags)
    on = np.unique(np.concatenate([list(p.vertices) for p, t in zip(sd.data.polygons, tags) if t in (2, 5, 6)]))
    on = on[SP[on, 2] > .014]                      # their ends in the sole stay with it
    srf = [Source(lg, dense(sl.vertex_weights(lg))), Source(fs, dense(sl.vertex_weights(fs)))]
    Wn, _ = nearer(SP[on], srf)
    W[on] = gauss(SP[on], Wn, .003)
    bk = np.unique(np.concatenate([list(p.vertices) for p, t in zip(sd.data.polygons, tags) if t == 6] or [np.zeros(0, int)]))
    if len(bk):                                     # the buckle: each point on the weights of the nearest strap point, so the
        st = np.unique(np.concatenate([list(p.vertices) for p, t in zip(sd.data.polygons, tags) if t == 2]))
        st = st[SP[st, 2] > .1]                     # threaded end moves with its bars; rigid, the strap bent past them, 0.2 mm
        kd = KDTree(len(st))                        # off, in every idle (1.0.0.17: 112 pairs in the human's, 215 the elf's)
        for k_, i_ in enumerate(st):
            kd.insert(Vector(SP[i_]), k_)
        kd.balance()
        for i_ in bk:
            W[i_] = W[st[kd.find(Vector(SP[i_]))[1]]]
    bind(sd, W)
    for o in (lg, fs, bpy.data.objects["KN_LegPiping"]):
        ws = sl.vertex_weights(o)
        s = sl.summary(o, ws)
        out(s, "(kept)")
        report[o.name] = s

# ==================================================================================================== Fan and Headband
if ONLY in (None, "accessories"):
    hb = bpy.data.objects["KN_Headband"]
    HP = verts(hb)
    W = np.zeros((len(HP), len(BONES)))
    W[:, IX["Head_M"]] = 1
    bind(hb, W)
    isl = sorted(islands(hb), key=len)
    knot = np.concatenate(isl[:-1])                 # the knot: everything but the band (the tied knot's core and wrap)
    KC = HP[knot].mean(0)
    KZ = HP[knot, 2].min()                          # the knot's bottom, where the tails come out

    sk = bpy.data.objects["KN_Skirt"]
    SKS = Source(sk, dense(sl.vertex_weights(sk)))
    land = [skin(lambda t, c: c.z > 1.12 and arm_ok(t, .5))]
    for n in ("KN_Top", "KN_TopBands", "KN_TopBow"):           # the strap is KN_Top since the drape
        o = bpy.data.objects[n]
        land.append(Source(o, dense(sl.vertex_weights(o))))
    for tail_name in ("KN_HeadbandTails",):
        tl = bpy.data.objects[tail_name]
        TP = verts(tl)
        LW, LD = nearer(TP, land)
        W = np.zeros((len(TP), len(BONES)))
        hang = {}
        for i in islands(tl):
            touch = i[LD[i] < .004]
            z_land = TP[touch, 2].max() if len(touch) else TP[i, 2].min()
            # Head_M at the knot, what lies in front of them (the neck, then the strap, bow and back) by HANG below the knot's bottom (9 cm: 2.5 and 5 crossed the knot more in falls, 895 and 736 pairs against 314). Blended
            # down to where they first touch (z 1.454), the head swept them through the nape bow in landings and falls (510-550 pairs)
            t = smooth((KZ - TP[i, 2]) / HANG)[:, None]
            head = np.zeros(len(BONES))
            head[IX["Head_M"]] = 1
            W[i] = (1 - t) * head + t * LW[i]
            hang["left" if TP[i, 0].mean() > 0 else "right"] = round(float(z_land), 3)
        out(tail_name, "first touch at z", hang, "(the knot at", round(float(KC[2]), 3), ")")
        report["tails_land_z" + ("_b" if tail_name.endswith("B") else "")] = hang
        bind(tl, gauss(TP, W, .004))
        # The tails are cloth (the user, 2026-12-04): pinned (KN_ClothFree 0) from the knot to PIN_DROP below its bottom,
        # free (1) below, nothing in between (references/cloth.md §12). Below the knot nothing is under them for 25 cm, so a
        # plumb drop clears the body from there. The weights above stay the drive's target for the free part.
        free = (TP[:, 2] < KZ - PIN_DROP).astype(np.float32)
        a = tl.data.attributes.get("KN_ClothFree") or tl.data.attributes.new("KN_ClothFree", "FLOAT", "POINT")
        a.data.foreach_set("value", free)
        out(f"{tail_name}: {int(free.sum())} of {len(free)} vertices free below z {KZ - PIN_DROP:.3f}")

    fc = bpy.data.objects["KN_FanCord"]
    FP = verts(fc)
    base, _ = nearer(FP, [SKS, skin(lambda t, c: .9 < c.z < 1.3 and arm_ok(t))])
    base = gauss(FP, base, CORD_SIGMA)
    back = FP[:, 1] < 0
    mid = back & (np.abs(FP[:, 0]) < .006)
    FAN_SET = base[mid].mean(0)
    s = np.where(back, smooth((np.abs(FP[:, 0]) - FAN_IN) / (FAN_OUT - FAN_IN)), 1.0)[:, None]
    WC = (1 - s) * FAN_SET + s * base
    # the knot and its tails (KN_Region 15, since 2026-12-06): they hang from the knot, so all take the cord's weights
    # where it is tied (the cord's vertices within 12 mm of the knot's ball), as the sash's bow and tails do
    rg = np.zeros(len(fc.data.polygons), np.int32)
    fc.data.attributes["KN_Region"].data.foreach_get("value", rg)
    hung = np.zeros(len(FP), bool)
    for poly, t_ in zip(fc.data.polygons, rg):
        if t_ == 15:
            hung[list(poly.vertices)] = True
    if hung.any():
        ball = FP[hung][np.argmax(FP[hung][:, 2])]                  # the knot's top
        near = (~hung) & (np.linalg.norm(FP - ball, axis=1) < .012)
        KSET = WC[near].mean(0)
        # The tails lie on the skirt's back from just under the knot: handed over from the knot's set to the skirt's
        # under them (HIP_TAIL); each end knot and tuft (an island under 12 mm) rigid at its centre. On the knot's set
        # all the way the skirt came through them in every loop (idle 35-50 pairs, sprint 576, 2026-12-06).
        isls = islands(fc)
        top = int(np.flatnonzero(hung)[np.argmax(FP[hung][:, 2])])
        kz = FP[next(i for i in isls if top in i), 2].min()            # the knot ball's bottom
        for isl in isls:
            isl = isl[hung[isl]]
            if not len(isl):
                continue
            Q = FP[isl]
            small = np.ptp(Q, axis=0).max() < .012
            Q = np.repeat(Q.mean(0)[None], len(isl), 0) if small else Q
            t = smooth((kz - Q[:, 2] - HIP_TAIL[0]) / (HIP_TAIL[1] - HIP_TAIL[0]))[:, None]
            WC[isl] = (1 - t) * KSET + t * SKS.many(Q)[0]
        out(f"hip cord knot and tails: {int(hung.sum())} vertices, the knot's weights ({int(near.sum())} cord vertices) "
            f"to the skirt's from {HIP_TAIL[0] * 1000:.0f} to {HIP_TAIL[1] * 1000:.0f} mm under the knot")
    W_CORD = bind(fc, WC)
    fan = bpy.data.objects["KN_Fan"]
    bind(fan, np.tile(finish(FAN_SET[None])[0], (len(fan.data.vertices), 1)))
    out("fan set:", {BONES[j]: round(float(x), 3) for j, x in enumerate(finish(FAN_SET[None])[0]) if x})

REPORT.parent.mkdir(parents=True, exist_ok=True)
old = json.loads(REPORT.read_text()) if REPORT.exists() else {}
old.update(report)
REPORT.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
