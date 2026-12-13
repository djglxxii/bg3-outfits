"""Tangerine Tide block-out (reference-pack step 6): measure the BLK_ shells at rest and in the game's loops. Never saves.

  tools/bin/blender.cmd --background reference/game/workbench/tangerine-tide.blend --python-exit-code 1
      --python tools/check_tangerine_tide_blockout.py -- [step=0.0667] [render=1]
  python tools/check_tangerine_tide_blockout.py compose        (outside Blender: the worst-frames sheet, with labels)

Rest (mm): the skirt's stand-off from the body (nearest skin, and the horizontal gap straight in toward the body's
middle) at the waist, the widest hip, the fullest seat, under the seat and the hem, front, sides and back; the skirt's
front-view half-width against the orange outline read from the painted front.png; the boot shaft's stand-off at its top.
Loops: anim_poses.loop_files("HUM_F") (human and elf idle, walk, run, sprint; a missing loop is an error). Per frame:
each hand's (wrist, palm, fingers: the body's own vertices) least distance to the rings and to the skirt, and how deep
it goes in (inside a ring's wire, or behind the skirt's surface); how far the thigh skin near the hem stands out past
the skirt's front and back, with the skirt on its throwaway weights and again on the pelvis alone (Root_M: the cut
with no help from weights); the legs' girth at the hem's height against the hem's length; boot to boot and boot to the
other leg. Writes projects/tangerine-tide/review/blockout.json (keeps its "rest_build" block) and renders the worst
frames into build-tangerine-tide-blockout/ for the compose step.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTJ = ROOT / "projects/tangerine-tide/review/blockout.json"
_o = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--")) if "--" in sys.argv else {}
if "json" in _o:                                               # a sweep run: its own file, nothing merged
    OUTJ = Path(_o["json"])
TILES = ROOT / "reference/game/workbench/build-tangerine-tide-blockout"
SHEET = ROOT / "projects/tangerine-tide/reference/blockout-loops.png"


def compose():
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    man = json.loads((TILES / "manifest.json").read_text(encoding="utf-8"))
    tiles = [(ImageOps.mirror(Image.open(TILES / t["file"]).convert("RGB")), t["label"]) for t in man]   # mirror-handed bench
    w, h = tiles[0][0].size
    cols = 4
    rows = math.ceil(len(tiles) / cols)
    sheet = Image.new("RGB", (cols * w, rows * (h + 46)), "white")
    try:
        font = ImageFont.truetype("arial.ttf", 17)
    except OSError:
        font = ImageFont.load_default()
    d = ImageDraw.Draw(sheet)
    for k, (im, label) in enumerate(tiles):
        x, y = (k % cols) * w, (k // cols) * (h + 46)
        sheet.paste(im, (x, y + 46))
        for n, line in enumerate(label.split("\n")[:2]):
            d.text((x + 6, y + 4 + 20 * n), line, fill=(0, 0, 0), font=font)
    sheet.save(SHEET)
    print("OUT sheet", SHEET, sheet.size)


if "bpy" not in sys.modules and __name__ == "__main__" and sys.argv[1:2] == ["compose"]:
    compose()
    sys.exit(0)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
STEP = float(opts.get("step", 1 / 15))                        # every second frame at 30 fps
ST = json.loads((ROOT / "projects/tangerine-tide/reference/pack/pieces.json").read_text(encoding="utf-8"))["stations"]
HEM, WAIST_LO, WAIST_HI, BOOT_TOP = ST["skirt_hem"], *ST["waistband"], ST["boot_top"]
MM = 1000.0
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def out(*a):
    print("OUT", *a, flush=True)


def load(o):
    me = o.data
    me.calc_loop_triangles()
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    names = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                W[v.index, IX[names[g.group]]] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return dict(P=P, T=T, W=W, o=o)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


B = load(body)
SOLE = B["P"][:, 2].min()


def zw(cm): return SOLE + cm / 100


SK = load(bpy.data.objects["BLK_Skirt"])
RINGS = [load(o) for o in bpy.data.objects if o.name.startswith("BLK_Ring_")]
BOOT = {s: load(bpy.data.objects["BLK_Boot_" + s]) for s in "LR"}
W_RIGID = np.zeros_like(SK["W"])
W_RIGID[:, IX["Root_M"]] = 1.0
ring_T = np.vstack([r["T"] + sum(len(q["P"]) for q in RINGS[:k]) for k, r in enumerate(RINGS)])
ring_P0 = np.vstack([r["P"] for r in RINGS])
ring_W = np.vstack([r["W"] for r in RINGS])


def wsum(keys, side):
    cols = [IX[b] for b in BONES if (b.endswith("_" + side) or f"_{side}_" in b) and any(k in b for k in keys)]
    return B["W"][:, cols].sum(1)


codes = ml.body_region_codes(body, 150)
FEET = np.abs(codes - 150) <= 2
ARMW = sum(wsum(("Shoulder", "Elbow", "Wrist", "Finger"), s) for s in "LR")
HAND = {s: np.flatnonzero(wsum(("Wrist", "Finger"), s) > 0.5) for s in "LR"}
LEGW = {s: wsum(("Hip", "Knee", "Ankle", "Toes"), s) for s in "LR"}
THIGH = np.flatnonzero((sum(LEGW.values()) > 0.5) & (B["P"][:, 2] > zw(HEM - 5)) & (B["P"][:, 2] < zw(HEM + 12)))
OTHER_LEG = {s: np.flatnonzero((LEGW["R" if s == "L" else "L"] > 0.5) & (B["P"][:, 2] < zw(60)) & ~FEET) for s in "LR"}
LEGS_ALL = np.flatnonzero((sum(LEGW.values()) > 0.3) & (ARMW < 0.1))
trunk_T = B["T"][ARMW[B["T"]].max(1) < 0.5]
out(f"hand verts L {len(HAND['L'])} R {len(HAND['R'])}, thigh verts {len(THIGH)}, skirt {len(SK['P'])} verts")

# skirt faces by rest angle round the body's middle, and near-hem faces
c0 = np.array([0.0, -0.0199])
cent = SK["P"][SK["T"]].mean(1)
ang = np.degrees(np.arctan2(cent[:, 0] - c0[0], cent[:, 1] - c0[1]))           # 0 front, +90 the _L side
SIDE_F = np.flatnonzero(np.abs(np.abs(ang) - 90) < 45)
HEM_F = np.flatnonzero(cent[:, 2] < zw(HEM + 8))
hem_v = np.flatnonzero(np.abs(SK["P"][:, 2] - zw(HEM)) < 1e-4)
hem_order = hem_v[np.argsort(np.arctan2(SK["P"][hem_v, 0] - c0[0], SK["P"][hem_v, 1] - c0[1]))]
HEM_LEN = float(np.sum(np.linalg.norm(np.diff(np.r_[SK["P"][hem_order, :2], SK["P"][hem_order[:1], :2]], axis=0), axis=1)))

# normal sign of the skirt's base surface (outward expected): test a point 5 cm in front of the centre front at z 100
tsk = tree(SK["P"], SK["T"])
q, n, _, _ = tsk.find_nearest(Vector((0, 0.2, zw(100))))
SK_SIGN = 1.0 if n.y > 0 else -1.0
out("skirt normal sign", SK_SIGN, "hem length mm", round(HEM_LEN * MM))


def hull2(p):
    p = np.unique(p.round(5), axis=0)
    p = p[np.lexsort((p[:, 1], p[:, 0]))]

    def half(pts):
        h = []
        for q_ in pts:
            while len(h) >= 2 and np.cross(h[-1] - h[-2], q_ - h[-2]) <= 0:
                h.pop()
            h.append(q_)
        return h
    lo, up = half(p), half(p[::-1])
    return np.array(lo[:-1] + up[:-1])


def signed(tr, p, sign=1.0, maxd=0.08):
    """(distance, signed offset along the face normal: + outside) to the nearest face, and whether the offset lies along
    the normal (not off an edge)."""
    q_, n_, i_, d_ = tr.find_nearest(Vector(p), maxd)
    if q_ is None:
        return None
    off = (Vector(p) - q_).dot(n_) * sign
    return d_, off, abs(off) > 0.8 * d_, i_


# ------------------------------------------------------------------------------------------------- rest
res = json.loads(OUTJ.read_text(encoding="utf-8")) if OUTJ.exists() and "json" not in opts else {}
choices = json.loads(bpy.data.objects["BLK_Skirt"].get("blk_choices", "{}"))
Z_HIP, Z_SEAT = choices.get("z_hip_widest_cm", 97.5), choices.get("z_seat_fullest_cm", 100.5)
tb_rest = tree(B["P"], trunk_T)
# under the seat: below the fullest seat, where the body's back pulls in fastest (the gluteal fold)
back = []
for z in np.arange(HEM, Z_SEAT, 0.5):
    s = B["P"][(np.abs(B["P"][:, 2] - zw(z)) < 0.01) & (ARMW < 0.5) & (np.abs(B["P"][:, 0]) < 0.12)]
    if len(s):
        back.append((z, float(s[:, 1].min())))
back = np.array(back)
grad = np.gradient(back[:, 1], back[:, 0])
Z_UNDER = float(back[int(np.argmax(grad)), 0])                # back's y rises (pulls in) fastest going down


def skirt_point(zcm, deg):
    """The skirt's base surface where the plane z meets the ray from the middle at angle deg (horizontal)."""
    d = np.array([math.sin(math.radians(deg)), math.cos(math.radians(deg)), 0.0])
    o = np.array([c0[0], c0[1], zw(zcm)])
    hit, _, _, _ = tsk.ray_cast(Vector(o), Vector(d), 1.0)
    return None if hit is None else np.array(hit)


tb_all = tree(B["P"], B["T"][ARMW[B["T"]].max(1) < 0.5])
standoff = {}
for label, z in (("waist", (WAIST_LO + WAIST_HI) / 2), ("hip_widest", Z_HIP), ("seat_fullest", Z_SEAT), ("under_seat", Z_UNDER), ("hem", HEM + 0.05)):
    row = {"z_cm": round(z, 1)}
    for dname, deg in (("front", 0), ("side_L", 90), ("side_R", -90), ("back", 180)):
        p = skirt_point(z, deg)
        if p is None:
            row[dname] = None
            continue
        _, _, _, dn = tb_all.find_nearest(Vector(p))
        d = np.array([math.sin(math.radians(deg)), math.cos(math.radians(deg)), 0.0])
        hit, _, _, dr = tb_all.ray_cast(Vector(p), Vector(-d), 0.3)
        row[dname] = dict(nearest_mm=round(dn * MM, 1), straight_in_mm=None if hit is None else round(dr * MM, 1))
    standoff[label] = row
out("standoff", json.dumps(standoff))

# front-view half-width: block-out against the painted orange outline
img = bpy.data.images.load(str(ROOT / "projects/tangerine-tide/reference/pack/front.png"))
W_, H_ = img.size
px = np.empty(W_ * H_ * 4, dtype=np.float32)
img.pixels.foreach_get(px)
px = px.reshape(H_, W_, 4)[::-1]                                # top row first
Rr, Gg, Bb = px[..., 0] * 255, px[..., 1] * 255, px[..., 2] * 255
ORANGE = (Rr > 150) & (Rr - Bb > 90) & (Gg < Rr - 30)
half = {}
for z in (100, 95, 90, 86):
    y = int(round(H_ / 2 - (z - 91.65) * 13))
    xs = np.flatnonzero(ORANGE[y])
    # painted: the picture's left is her right (flipped views); centre column = the body's middle (legs read at 1023.5)
    pr, pl = (1024 - xs.min()) / 1.3, (xs.max() + 1 - 1024) / 1.3
    sec = SK["P"][np.abs(SK["P"][:, 2] - zw(z)) < 0.0026]
    bl, br = sec[:, 0].max() * MM, -sec[:, 0].min() * MM
    half[str(z)] = dict(blockout_L_mm=round(bl, 1), blockout_R_mm=round(br, 1), painted_L_mm=round(pl, 1), painted_R_mm=round(pr, 1),
                        blockout_minus_painted_mm=round((bl + br) / 2 - (pl + pr) / 2, 1))
out("half-widths", json.dumps(half))

boot_top = {}
for s, bt in BOOT.items():
    top = bt["P"][np.abs(bt["P"][:, 2] - zw(BOOT_TOP)) < 1e-4]
    leg_T = B["T"][(LEGW[s][B["T"]].min(1) > 0.5)]
    tl = tree(B["P"], leg_T)
    d = [tl.find_nearest(Vector(p))[3] * MM for p in top]
    boot_top[s] = dict(min_mm=round(min(d), 1), median_mm=round(float(np.median(d)), 1), max_mm=round(max(d), 1), n=len(d))
out("boot top standoff", json.dumps(boot_top))

# ------------------------------------------------------------------------------------------------- loops
skel = ap.Skeleton("HUM_F")
RUNS = ap.loop_files("HUM_F")                                 # human and elf idle/walk/run/sprint; raises if one is missing
loops = {}
worst = {}


def keep_worst(key, val, where, smaller=True):
    w = worst.get(key)
    if w is None or (val < w["v"] if smaller else val > w["v"]):
        worst[key] = dict(v=round(val, 1), at=where)


for label, tag, rigname, path in RUNS:
    an = ap.Animation(path)
    L = dict(frames=0, hand_ring_min_mm={}, hand_skirt_min_mm={}, hand_skirtside_min_mm={}, hand_ring_pen_frames=0,
             hand_skirt_pen_frames=0, hand_ring_pen_mm=0.0, hand_skirt_pen_mm=0.0, thigh_out_mm={}, thigh_out_rigid_mm={},
             thigh_frames={}, girth_ratio_max=0.0, boot_boot_min_mm=1e9, boot_leg_min_mm=1e9, boot_boot_overlap_frames=0,
             boot_leg_overlap_frames=0)
    for t in np.arange(0, an.length, STEP):
        X = sl.game_mats(ap.world_deltas(skel, an, float(t)), BONES)
        Vb = sl.deform(B["P"], B["W"], X)
        Vs = sl.deform(SK["P"], SK["W"], X)
        Vr = sl.deform(ring_P0, ring_W, X)
        Vsr = sl.deform(SK["P"], W_RIGID, X)
        ts, tr = tree(Vs, SK["T"]), tree(Vr, ring_T)
        tside = tree(Vs, SK["T"][SIDE_F])
        where = f"{label}@{t:.2f}s"
        L["frames"] += 1
        hit_r = hit_s = False
        for s in "LR":
            hv = Vb[HAND[s]]
            dr, ds, dss, pr, ps, pf = 9.0, 9.0, 9.0, 0.0, 0.0, None
            for p in hv:
                a = signed(tr, p, 1.0, 0.3)
                if a:
                    dr = min(dr, a[0])
                    if a[1] < 0 and a[0] < 0.005:             # inside the metal: a thin ring's far faces misread
                        pr = max(pr, -a[1])
                b = signed(ts, p, SK_SIGN, 0.3)
                if b:
                    ds = min(ds, b[0])
                    if b[1] < 0 and b[2] and -b[1] > ps:
                        ps, pf = -b[1], b[3]
                c = tside.find_nearest(Vector(p), 0.3)
                if c[0] is not None:
                    dss = min(dss, c[3])
            ht = tree(Vb, B["T"][np.isin(B["T"], HAND[s]).all(1)])
            ov_r, ov_s = len(ht.overlap(tr)), len(ht.overlap(ts))
            L["hand_ring_min_mm"][s] = round(min(L["hand_ring_min_mm"].get(s, 9e3), dr * MM), 1)
            L["hand_skirt_min_mm"][s] = round(min(L["hand_skirt_min_mm"].get(s, 9e3), ds * MM), 1)
            L["hand_skirtside_min_mm"][s] = round(min(L["hand_skirtside_min_mm"].get(s, 9e3), dss * MM), 1)
            keep_worst(f"hand_{s}_ring_min_mm", dr * MM, where)
            keep_worst(f"hand_{s}_skirt_min_mm", ds * MM, where)
            if ov_r or pr > 0.0005:
                hit_r = True
                L["hand_ring_pen_mm"] = round(max(L["hand_ring_pen_mm"], pr * MM), 1)
                keep_worst("hand_ring_pen_mm", pr * MM, where + f" {s} hand", smaller=False)
            if ov_s or ps > 0.0005:
                hit_s = True
                L["hand_skirt_pen_mm"] = round(max(L["hand_skirt_pen_mm"], ps * MM), 1)
                loc = "" if pf is None else f" (skirt at {ang[pf]:+.0f} deg from the front, z {(cent[pf, 2] - SOLE) * 100:.1f} cm)"
                keep_worst("hand_skirt_pen_mm", ps * MM, where + f" {s} hand" + loc, smaller=False)
                L.setdefault("hand_skirt_pen_at", []).append(where + f" {s} {ps * MM:.1f} mm" + loc)
        L["hand_ring_pen_frames"] += hit_r
        L["hand_skirt_pen_frames"] += hit_s
        if opts.get("parts") == "hands":
            continue
        # thighs past the skirt near the hem: + is outside the cloth
        for key, VV in (("thigh_out_mm", Vs), ("thigh_out_rigid_mm", Vsr)):
            th = tree(VV, SK["T"][HEM_F])
            best = {"front": 0.0, "back": 0.0, "side": 0.0}
            for p in Vb[THIGH]:
                a = signed(th, p, SK_SIGN, 0.25)
                if a and a[2] and a[1] > 0:
                    an_ = ang[HEM_F[a[3]]]
                    part = "front" if abs(an_) < 45 else "back" if abs(an_) > 135 else "side"
                    best[part] = max(best[part], a[1])
            for part, v in best.items():
                k = f"{part}"
                L[key][k] = round(max(L[key].get(k, 0.0), v * MM), 1)
                if v > 0.0005:
                    L["thigh_frames"][f"{key}:{part}"] = L["thigh_frames"].get(f"{key}:{part}", 0) + 1
                keep_worst(f"{key}_{part}", v * MM, where, smaller=False)
        # legs' girth at the hem's height (the cut: no weights can stretch a hem round more than its own length)
        hz = float(Vs[hem_v, 2].mean())
        sl_ = Vb[LEGS_ALL][np.abs(Vb[LEGS_ALL, 2] - hz) < 0.01][:, :2]
        if len(sl_) > 6:
            h = hull2(sl_)
            ratio = float(np.sum(np.linalg.norm(np.diff(np.r_[h, h[:1]], axis=0), axis=1))) / HEM_LEN
            L["girth_ratio_max"] = round(max(L["girth_ratio_max"], ratio), 3)
            keep_worst("legs_girth_over_hem_length", ratio, where, smaller=False)
        # boots
        Vbl, Vbr = (sl.deform(BOOT[s]["P"], BOOT[s]["W"], X) for s in "LR")
        tl, trr = tree(Vbl, BOOT["L"]["T"]), tree(Vbr, BOOT["R"]["T"])
        if tl.overlap(trr):
            L["boot_boot_overlap_frames"] += 1
        dbb = min(trr.find_nearest(Vector(p))[3] for p in Vbl[::3])
        L["boot_boot_min_mm"] = round(min(L["boot_boot_min_mm"], dbb * MM), 1)
        keep_worst("boot_boot_min_mm", dbb * MM, where)
        dbl, ovl = 9.0, 0
        for s, tb_ in (("L", tl), ("R", trr)):
            ol = OTHER_LEG[s]
            tleg = tree(Vb, B["T"][np.isin(B["T"], ol).all(1)])
            ovl += len(tb_.overlap(tleg))
            dbl = min(dbl, min(tb_.find_nearest(Vector(p))[3] for p in Vb[ol][::2]))
        if ovl:
            L["boot_leg_overlap_frames"] += 1
        L["boot_leg_min_mm"] = round(min(L["boot_leg_min_mm"], dbl * MM), 1)
        keep_worst("boot_leg_min_mm", dbl * MM, where)
    for k in ("hand_ring_min_mm", "hand_skirt_min_mm", "hand_skirtside_min_mm"):
        L[k] = {s: (v if v < 300 else ">300") for s, v in L[k].items()}
    loops[label] = L
    out(f"{label:12s} {L['frames']} fr: ring min L {L['hand_ring_min_mm']['L']} R {L['hand_ring_min_mm']['R']}, "
        f"ring pen {L['hand_ring_pen_frames']}fr {L['hand_ring_pen_mm']}mm; skirt min {L['hand_skirt_min_mm']}, "
        f"skirt pen {L['hand_skirt_pen_frames']}fr {L['hand_skirt_pen_mm']}mm; thigh out {L['thigh_out_mm']} rigid "
        f"{L['thigh_out_rigid_mm']}; boots {L['boot_boot_min_mm']} / leg {L['boot_leg_min_mm']}")
for k, w in sorted(worst.items()):
    out("WORST", k, w)
res["choices_mine"] = dict(note="choices made by the block-out (create_tangerine_tide_blockout.py), not measurements", **choices)
res.update(measured_rest=dict(standoff_mm=standoff, front_half_width_mm=half, boot_top_standoff_mm=boot_top,
                              z_under_seat_cm=Z_UNDER, hem_length_mm=round(HEM_LEN * MM)),
           measured_loops=dict(step_s=round(STEP, 4), loops=loops, worst=worst, rigs=sorted({r for _, _, r, _ in RUNS})))
OUTJ.parent.mkdir(parents=True, exist_ok=True)
OUTJ.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
out("wrote", OUTJ)

# ------------------------------------------------------------------------------------------------- worst frames
if opts.get("render", "1") == "1":
    picks = []
    for key, view in (("hand_ring_pen_mm", "side"), ("hand_L_ring_min_mm", "side"), ("hand_R_ring_min_mm", "side"),
                      ("hand_skirt_pen_mm", "side"), ("thigh_out_mm_front", "side"), ("thigh_out_mm_back", "side"),
                      ("thigh_out_mm_side", "front"), ("legs_girth_over_hem_length", "front"), ("boot_boot_min_mm", "front"),
                      ("boot_leg_min_mm", "side")):
        if key in worst and not any(p_[1] == worst[key]["at"] and p_[2] == view for p_ in picks):
            picks.append((key, worst[key]["at"], view))
    files = {lab: f for lab, _, _, f in RUNS}
    scene = bpy.context.scene
    show = [body] + [o for o in bpy.data.objects if o.name.startswith("BLK_")]
    for o in bpy.data.objects:
        o.hide_render = o not in show and o.type == "MESH"
        for m in o.modifiers:
            m.show_viewport = True
    COL = {"BLK_Tee": (0.92, 0.92, 0.94, 1), "BLK_Skirt": (0.86, 0.42, 0.14, 1), "BLK_Ring": (0.30, 0.30, 0.95, 1),
           "BLK_Boot": (0.66, 0.42, 0.24, 1), "HUM_F": (0.66, 0.66, 0.66, 1)}
    for o in show:
        m = bpy.data.materials.new("blk_" + o.name)
        m.diffuse_color = next(c for k, c in COL.items() if o.name.startswith(k))
        o.data.materials.clear()
        o.data.materials.append(m)
    import bmesh                                              # the feet are masked in game (region 150): hide them here too
    bmf = bmesh.new()
    bmf.from_mesh(body.data)
    bmesh.ops.delete(bmf, geom=[f for f in bmf.faces if all(FEET[v.index] for v in f.verts)], context="FACES")
    bmf.to_mesh(body.data)
    bmf.free()
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "MATERIAL", True
    scene.display.render_aa = "8"
    scene.world = scene.world or bpy.data.worlds.new("w")
    scene.world.use_nodes = False
    scene.world.color = (1, 1, 1)
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 520, 700, 100
    scene.render.image_settings.file_format = "PNG"
    cd = bpy.data.cameras.new("blk")
    cd.type = "ORTHO"
    cam = bpy.data.objects.new("blk", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam
    TILES.mkdir(parents=True, exist_ok=True)
    manifest = []
    for k, (key, where, view) in enumerate(picks):
        lab, ts_ = where.split(" ")[0].split("@")
        an = ap.Animation(files[lab])
        ap.apply(rig, ap.world_deltas(skel, an, float(ts_.rstrip("s"))))
        boots = key.startswith("boot")
        zc, scale = (zw(22), 0.62) if boots else (zw(100), 0.95)
        side = "R" if " R hand" in where or "_R_" in key else "L"
        d = Vector((0, 1, 0)) if view == "front" else Vector((1 if side == "L" else -1, 0, 0))
        cd.ortho_scale = scale
        cam.location = Vector((0, 0, zc)) + d * 5
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        f = f"{k:02d}_{key}.png"
        scene.render.filepath = str(TILES / f)
        bpy.ops.render.render(write_still=True)
        val = worst[key]["v"]
        manifest.append(dict(file=f, label=f"{key} = {val}\n{where} ({view}" + ("" if view == "front" else f", from the {side} side") + ")"))
    (TILES / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    out("tiles", len(manifest), TILES)
