"""Kunoichi Outfit, stage 4: skin weights for all three items (HUM_F). Run after the create scripts, which rebuild their
pieces and so drop the weights:

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/skin_kunoichi.py -- [--save] [--only=clothes|footwear|accessories] [--mid-x=0.05] [--skirt-sigma=0.035]

Method: references/skinning.md of the bg3-outfit-blender skill. Each piece by what it is:

Top and Skirt (KN_Clothes)
- KN_Skirt hangs from the hips in panels, skinned (no cloth: decided 2026-12-03). The skin's weights at the nearest place,
  each side reading its own half of the body and never an arm or hand (the hands hang beside the side panels), averaged
  over SKIRT_SIGMA within each panel below the slits' tops (the panels part at the slits) [example: Dragon Officer tunic's
  skirt, 35 mm, passed in game]. Toward the centre line the apron and the back panel take the mean of their own weights
  and the other leg's, half and half at the centre, their own from MID_X out [example: Dragon Officer, 5 cm: "The
  clipping issue is largely resolved and I'm satisfied"].
- KN_SkirtPiping: the skirt's weights at its nearest point (a trim follows what it is bound on).
- KN_SkirtTassels: each tassel rigid, on the skirt's weights where it hangs (its loop's top).
- KN_Belt: the cord ring on the skirt's weights under it; the bow (knot and loops) rigid on the skirt's weights under the
  knot; its tails lie on the apron, handed over from the knot's set to the apron's own from TAIL_IN to TAIL_OUT from the
  knot; each tassel rigid on its tail's end.
- KN_Brief: the Aerobics leotard's own weights (the shell is its faces, cut; the leotard passed in game). The hip cords lie
  under the skirt's held part, always covered, so they take the skirt's weights: on the skin's they crossed it in the idle.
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
  alone, which ends at the toes' bases. The thong, ankle strap and heel edges lie on the legging and the foot: the
  weights at their nearest point there, averaged over 3 mm (their cross-sections move as one).

Fan and Headband (KN_Accessories)
- KN_Headband: Head_M only (Larian's circlets and headbands are; the Aerobics headband passed so). The export joins it
  to the tails, which follow other bones.
- KN_HeadbandTails hang from the knot: Head_M at the knot, the weights of what they lie on (skin, the top's strap and
  bow) from where they first touch it down, blended along the hang (references/skinning.md, "Hanging spans"). They are
  cloth (the user, 2026-12-04): KN_ClothFree is 0 to PIN_DROP below the knot, 1 below (tools/preview_kunoichi_tails.py).
- KN_FanCord: the nearer of the skirt and the skin, averaged along the cord; over the fan the fan's set, handed back to
  its own from FAN_IN to FAN_OUT off the centre line (a rigid part's hand-over over a wide band: the Sock Hop buckle).
- KN_Fan: rigid, the cord's weights where it crosses the fan's back (what hangs takes its support's weights).

Numbers: [example] a piece that passed in game, [mine] my choice.
"""
import json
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
TAIL_IN, TAIL_OUT = .015, .060                      # bow tails: the knot's set to here, their surface's from here [mine]
NAPE_TAIL = (.005, .025)                            # the nape bow's tails lie on the upper back from just under the knot:
                                                    # on the knot's set to 60 mm, the back came 16 mm through them with the
                                                    # head bowed (sneak_end, corpse; made-to-measure top) [mine]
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
        if len(i) in (96, 86, 61):
            small.append(i)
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
        _, t = min(ends, key=lambda e: e[0])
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
    sk = bpy.data.objects["KN_Skirt"]
    P = verts(sk)
    # panels: the parts below the slits' tops, by connectivity
    below = P[:, 2] < APEX - .001
    lab = -np.ones(len(P), int)
    par = np.arange(len(P))

    def fnd(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for e in sk.data.edges:
        a, b = e.vertices
        if below[a] and below[b]:
            ra, rb = fnd(a), fnd(b)
            if ra != rb:
                par[ra] = rb
    roots = np.array([fnd(i) for i in range(len(P))])
    for k, r in enumerate(np.unique(roots[below])):
        lab[below & (roots == r)] = k
    sizes = {k: int((lab == k).sum()) for k in np.unique(lab[lab >= 0])}
    out("skirt panels below the slits' tops:", sizes)
    SL = skin(lambda t, c: c.x > -.01 and .45 < c.z < 1.25 and arm_ok(t))
    SR = skin(lambda t, c: c.x < .01 and .45 < c.z < 1.25 and arm_ok(t))
    W = np.zeros((len(P), len(BONES)))
    left = P[:, 0] >= 0
    W[left] = SL.many(P[left])[0]
    W[~left] = SR.many(P[~left])[0]
    W = gauss(P, W, SKIRT_SIGMA, lab)
    # below the hip crease the panels turn with their thigh: the leg bones' share only, from LEG_FROM down, wholly from
    # LEG_FULL [example: the Pop Princess pleats, passed in game]. On the skin's own weights the apron and side panels went
    # into the thighs in the crouch and the fall, and their piping and tassels stayed outside in the air.
    legm = np.array([b.startswith(("Hip", "Knee")) for b in BONES])
    leg = W * legm
    ls = leg.sum(1, keepdims=True)
    leg = np.where(ls > 1e-6, leg / np.maximum(ls, 1e-9), W)
    g = smooth((LEG_FROM - P[:, 2]) / (LEG_FROM - LEG_FULL))[:, None] * (ls > 1e-6)
    W = (1 - g) * W + g * leg
    m = smooth((MID_X - np.abs(P[:, 0])) / (MID_X - .02))[:, None]
    W = (1 - m / 2) * W + (m / 2) * W[:, SWAP]
    W_SK = bind(sk, W)
    legs = np.array([b.startswith(("Hip", "Knee")) for b in BONES])
    for k in sizes:
        sel = lab == k
        lo = sel & (P[:, 2] < P[sel, 2].min() + .01)
        out(f"  panel {k}: centre x {P[sel, 0].mean():+.3f} y {P[sel, 1].mean():+.3f}; its lowest 1 cm {W_SK[lo][:, legs].sum(1).mean() * 100:.0f}% on the legs")
    SKS = Source(sk, W_SK)

    pp = bpy.data.objects["KN_SkirtPiping"]
    bind(pp, SKS.many(verts(pp))[0])

    ts = bpy.data.objects["KN_SkirtTassels"]
    TP = verts(ts)
    W = np.zeros((len(TP), len(BONES)))
    isl = islands(ts)
    cent = np.array([TP[i].mean(0)[:2] for i in isl])
    done = set()
    for a in range(len(isl)):
        if a in done:
            continue
        grp = [b for b in range(len(isl)) if np.linalg.norm(cent[b] - cent[a]) < .02]
        done.update(grp)
        vs = np.concatenate([isl[b] for b in grp])
        top = TP[vs[np.argmax(TP[vs, 2])]]
        W[vs] = SKS.at(top)[0]
    bind(ts, W)

    bt = bpy.data.objects["KN_Belt"]
    BP = verts(bt)
    base = gauss(BP, SKS.many(BP)[0], CORD_SIGMA)
    knot_sets(bt, BP, lambda c: SKS.at(c)[0])
    W, found, _, _ = bows(bt, BP, base)
    out("belt bow:", found)
    W_BELT = bind(bt, W)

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
    W[cordv] = SKS.many(RP[cordv])[0]           # the hip cords lie under the skirt's held part, always covered: they move with it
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
    on = np.unique(np.concatenate([list(p.vertices) for p, t in zip(sd.data.polygons, tags) if t in (2, 5)]))
    on = on[SP[on, 2] > .014]                      # their ends in the sole stay with it
    srf = [Source(lg, dense(sl.vertex_weights(lg))), Source(fs, dense(sl.vertex_weights(fs)))]
    Wn, _ = nearer(SP[on], srf)
    W[on] = gauss(SP[on], Wn, .003)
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
    knot = [i for i in islands(hb) if len(i) == 200][0]
    KC = HP[knot].mean(0)
    KZ = HP[knot, 2].min()                          # the knot's bottom, where the tails come out

    sk = bpy.data.objects["KN_Skirt"]
    SKS = Source(sk, dense(sl.vertex_weights(sk)))
    land = [skin(lambda t, c: c.z > 1.12 and arm_ok(t, .5))]
    for n in ("KN_Top", "KN_TopBands", "KN_TopBow"):           # the strap is KN_Top since the drape
        o = bpy.data.objects[n]
        land.append(Source(o, dense(sl.vertex_weights(o))))
    tl = bpy.data.objects["KN_HeadbandTails"]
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
    out("headband tails first touch at z", hang, "(the knot at", round(float(KC[2]), 3), ")")
    report["tails_land_z"] = hang
    bind(tl, gauss(TP, W, .004))
    # The tails are cloth (the user, 2026-12-04): pinned (KN_ClothFree 0) from the knot to PIN_DROP below its bottom,
    # free (1) below, nothing in between (references/cloth.md §12). Below the knot nothing is under them for 25 cm, so a
    # plumb drop clears the body from there. The weights above stay the drive's target for the free part.
    free = (TP[:, 2] < KZ - PIN_DROP).astype(np.float32)
    a = tl.data.attributes.get("KN_ClothFree") or tl.data.attributes.new("KN_ClothFree", "FLOAT", "POINT")
    a.data.foreach_set("value", free)
    out(f"headband tails: {int(free.sum())} of {len(free)} vertices free below z {KZ - PIN_DROP:.3f}")

    fc = bpy.data.objects["KN_FanCord"]
    FP = verts(fc)
    base, _ = nearer(FP, [SKS, skin(lambda t, c: .9 < c.z < 1.3 and arm_ok(t))])
    base = gauss(FP, base, CORD_SIGMA)
    back = FP[:, 1] < 0
    mid = back & (np.abs(FP[:, 0]) < .006)
    FAN_SET = base[mid].mean(0)
    s = np.where(back, smooth((np.abs(FP[:, 0]) - FAN_IN) / (FAN_OUT - FAN_IN)), 1.0)[:, None]
    W_CORD = bind(fc, (1 - s) * FAN_SET + s * base)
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
