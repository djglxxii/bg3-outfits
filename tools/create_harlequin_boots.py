"""Harlequin Outfit: the heels and stockings, for HUM_F (camp shoes, projects/harlequin-boots). Stage 3.

The plan (the user, 2026-12-01): gold patent platform stiletto ankle boots with an ankle strap and buckle and an inner zip,
over thigh-high stockings (her right purple, her left black) with wide gold top bands; "these are high heels so we want pump
calves"; the stockings belong to this item ("Go with A, stockings in the boots item").

A fork of tools/create_sock_hop_shoes.py, the nearest shoe that passed in game (a 10 cm heel on a 2.8 cm platform over the
reshaped lower leg, the shoe on the shin 80% and the foot 20%, tilted 3 degrees toe-up): its last, its platform sole and its
reshaped leg are kept as they passed there. What is new here:
- the upper is a closed ankle boot: shoelib's own collar at BOOT_TOP, no Mary Jane opening;
- the heel is a stiletto: shoelib's block heel under the same seat, drawn in below it (STILETTO);
- no skin piece: the stocking covers the whole reshaped leg, so the reshaped leg is only a form (HQ_Leg_Form, not exported)
  and no race needs a skin twin. The stocking is its own smooth tube of rings round the leg's middle line, 1.5 mm off the
  form, from inside the boot to the band's top; the gold band is the same tube standing 0.8 mm prouder;
- an ankle strap round the shaft with a buckle on the outer side, and a zip tape with a pull down the inner side.

Objects (collection HQ_BootsItem, material HQ_Boots, face attribute HQ_Region), each holding both feet:
  HQ_BootUpper (90 upper, 91 collar), HQ_BootSole (welt, sidewall, outsole, heel, toplift), HQ_BootStrap (98),
  HQ_BootBuckle (99), HQ_BootZip (108), HQ_Stocking (106 stocking, 107 band); HQ_Leg_Form is the form only.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/create_harlequin_boots.py -- [--save] [--render=<folder>] [--calf=0.55] [--toe=25]
The numbers marked [mine] are my choices; [source] are read off the source picture at about 1.1 mm a pixel.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mp_objlib as ob  # noqa: E402
import shoelib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/harlequin-boots/review/stage3-boots.json"))
MM = ml.MM
ss = ml.smoothstep_array
COLL, MAT, ATTR = "HQ_BootsItem", "HQ_Boots", "HQ_Region"
REGIONS = dict(none=0, upper=90, collar=91, facing=92, edge=93, footbed=94, outsole=95, heel=96, toplift=97, strap=98,
               buckle=99, sock=100, cuff=101, lace=102, welt=103, keeper=104, sidewall=105, stocking=106, band=107, zip=108)
K = float(OPT.get("calf", .55))  # the calf strength that passed on the Sock Hop heels (the user's "a"); --calf to compare
BOOT_TOP = 0.255                # the boot's rim [source: 25 cm on her left boot, 30 on the nearer one]
STOCKING_TOP, BAND_Z0 = 0.849, 0.807   # the gold band [reference pack, as the Motley's garter clip is set: CLIP_Z .847]
TILT = math.radians(3)          # toe up about the ankle joint, as the rough test (temp/poodle/tilt.py)
TILT_AT = (-.056, .073)         # the ankle joint (y, z)

# ------------------------------------------------------------------------------- the shoe's profile (drawn frame, metres)
# Two references. shoe8.png (the turnaround's shoe, 0.2146 mm a pixel, a view from a little above) set the first version; the
# user's side photo (temp/poodle/shoe-side.webp, 2026-11-26: the heel "needs to be moved further back. there shouldn't be a hump
# like that") sets the back half. Read against the leg, which is the game's [measured]: 0.365 mm a pixel from the heel's height
# and the leg's depth, both agreeing; its leg's back at x 658 (y_px 200) on HUM_F's at y -.0892, z .2336; its cuff top lands at
# .223 against ours .2235. So y = -.0892 - (x - 658) * .000365, z = (840 - y_px) * .000365.
Y_TIP, Y_BACK = 0.1075, -0.1220
# The sole's underside and the insole line: the first version's curves moved forward to the photo's arch (equal heights, its
# heel seat to its counter's back at y -.1224): the arch within 1 mm of the photo's, the seat raised to its .101 [measured].
ZB_CTRL = ((-0.130, 0.1010), (-0.122, 0.1010), (-0.115, 0.0970), (-0.105, 0.0910), (-0.095, 0.0865), (-0.085, 0.0815),
           (-0.075, 0.0748), (-0.065, 0.0695), (-0.055, 0.0646), (-0.045, 0.0568), (-0.035, 0.0459), (-0.025, 0.0316),
           (-0.015, 0.0153), (-0.005, 0.0047), (0.005, 0.0), (0.092, 0.0), (0.100, 0.0030), (0.106, 0.0090), (0.112, 0.0180))
ZI_CTRL = ((-0.130, 0.1070), (-0.122, 0.1070), (-0.115, 0.1036), (-0.105, 0.0983), (-0.095, 0.0943), (-0.085, 0.0909),
           (-0.075, 0.0868), (-0.065, 0.0826), (-0.055, 0.0782), (-0.045, 0.0726), (-0.035, 0.0660), (-0.025, 0.0571),
           (-0.015, 0.0478), (-0.005, 0.0406), (0.005, 0.0344), (0.020, 0.0298), (0.045, 0.0280), (0.095, 0.0280), (0.112, 0.0290))
# The box's centre and half width, from the table, but at the waist centred on the ankle and 1.5 mm or more outside its tube,
# which runs straight down to the sole there: poking out of the box (4 mm on the inner side at y -.045), it made a concave
# corner the sole could not sweep round [measured 2026-11-26, scratch tube_vs_box.py] [mine]
XC_CTRL = ((-0.15, 0.0985), (-0.10, 0.0985), (-0.06, 0.0975), (-0.04, 0.0980), (0.00, 0.1010), (0.05, 0.1040), (0.09, 0.1030),
           (0.12, 0.1000))
A_CTRL = ((-0.12, 0.0300), (-0.095, 0.0325), (-0.070, 0.0350), (-0.055, 0.0378), (-0.045, 0.0395), (-0.030, 0.0405),
          (-0.015, 0.0425), (0.005, 0.0450), (0.030, 0.0470), (0.055, 0.0470), (0.075, 0.0455), (0.090, 0.0440))
# The box's top. Behind the ankle the photo's counter: its back straight up to z .113 at y -.1224, then rounding forward to its
# top edge at the leg (the photo: (-.1202, .128), (-.1166, .135), (-.1133, .142), (-.1093, .150), (-.1067, .157), the edge at
# (-.0991, .1635)), kept 1-3 mm under the top line so the cup stays closed behind the leg. From the leg's back forward, 4 mm
# or more over the top line, so the quarter's edge is cut from the box's wall and not from the ankle's tube above it: 9 mm of
# tube between a lower cup and the edge was the hump. In front of the leg the instep: on a high heel the foot stands steep, the
# shin's front running on into it (Queen's Garments' heel foot, HUM_F_NKD_Feet_Heels: its front within 1 cm of plumb from z
# .29 down to .06 [measured]). The photo's sock over it [measured]: (+.005, .157), (+.014, .150), (+.023, .128), (+.032, .113),
# (+.041, .099), (+.047, .091), the vamp's edge at (+.058, .082), the toe box .070 at y .078, .063 at .100. A flat instep at
# z .07-.08 below a plumb ankle read as "a malformed foot" (user, 2026-11-26).
ZT_CTRL = ((-0.150, 0.100), (-0.122, 0.113), (-0.1205, 0.125), (-0.118, 0.132), (-0.1155, 0.1385), (-0.112, 0.145),
           (-0.108, 0.151), (-0.104, 0.1555), (-0.100, 0.1590), (-0.096, 0.1615), (-0.090, 0.1620), (-0.080, 0.1540),
           (-0.068, 0.1445), (-0.055, 0.1335), (-0.045, 0.1265), (-0.030, 0.1260), (-0.020, 0.1350), (-0.010, 0.1500),
           (0.000, 0.1590), (0.008, 0.1555), (0.015, 0.1470), (0.023, 0.1300), (0.032, 0.1140), (0.040, 0.1010),
           (0.045, 0.0940), (0.050, 0.0880), (0.058, 0.0820), (0.065, 0.0770), (0.078, 0.0710), (0.090, 0.0690),
           (0.100, 0.0670), (0.120, 0.0630))
# The opening's edge, by y: the photo's near side [measured], a straight rise from the throat to the top of the counter at the
# leg's back, flat behind it over the closed cup. The throat's front moved 1.2 cm forward of the first version's (y .034), half
# way to the photo's (.058): the toe "a bit too projected but I wouldn't make it as short as the reference" (user) [mine].
TOPLINE_PTS = ((-0.160, 0.1655), (-0.100, 0.1655), (-0.095, 0.1615), (-0.090, 0.1580), (-0.080, 0.1500),
                    (-0.068, 0.1405), (-0.055, 0.1295), (-0.045, 0.1215), (-0.030, 0.1085), (-0.015, 0.0955), (-0.006, 0.0870),
                    (0.000, 0.0820), (0.010, 0.0750), (0.020, 0.0695), (0.030, 0.0665), (0.040, 0.0655), (0.044, 0.0680),
                    (0.050, 0.0850), (0.056, 0.1300), (0.066, 0.2000))
# --toe=<mm>: the forefoot stretched forward by that much at the tip, from TOE_FROM (the arch's end, where the sole meets the
# floor) to the tip, the throat with it in proportion; the heel, the arch and the strap stay. The user on 1.0.0.20 (2026-11-27):
# "the toe area should extend out a bit more. It kind of looks like she has the feet of a child". The back moved 2 cm forward to
# the side photo at r12 and the tip stayed, so the shoe got 2 cm shorter: 238 mm heel to toe against the game's bare foot's 248.
# Shown +15, +25 and +35 (the sole's tip at the bare flat foot's); the user: "the `+35 mm` looks the most natural to me", the
# default in 1.0.0.21-1.0.0.27. Then, the shoes approved, the user went back to +25 (2026-11-27): "I would like to go back on
# the shoe decison and go from the 35mm to 25mm", the default since 1.0.0.28. --toe=0 rebuilds 1.0.0.20's shoe.
TOE_FROM = 0.0
TOE_ADD = float(OPT.get("toe", 25)) * MM
_K = (Y_TIP + TOE_ADD - TOE_FROM) / (Y_TIP - TOE_FROM)


def fore(table):
    return tuple((y if y <= TOE_FROM else TOE_FROM + (y - TOE_FROM) * _K, *rest) for y, *rest in table)


ZB_CTRL, ZI_CTRL, XC_CTRL, A_CTRL, ZT_CTRL, TOPLINE_PTS = (fore(t) for t in (ZB_CTRL, ZI_CTRL, XC_CTRL, A_CTRL, ZT_CTRL, TOPLINE_PTS))
Y_TC = TOE_FROM + (0.072 - TOE_FROM) * _K
Y_TIP = Y_TIP + TOE_ADD
TOPLINE = ml.pchip(TOPLINE_PTS)
SHAFT_MM = 5.5                  # the shoe's shell off the leg, mm (the rough test's) [mine]
SHOE = dict(
    REGIONS=REGIONS, ZI_CTRL=ZI_CTRL, ZB_CTRL=ZB_CTRL, XC_CTRL=XC_CTRL, A_CTRL=A_CTRL, ZT_CTRL=ZT_CTRL,
    Y_FOOT_BACK=Y_BACK, Y_HC=-0.096, Y_TC=Y_TC, Y_TIP=Y_TIP, PT=0.70, PT_H=0.55, NT=2.4, HW=4 * MM, HB=7 * MM,
    K_FILLET=0.020, FILLET_FADE=0.030, SHAFT_OFF=lambda z: SHAFT_MM * MM, Z_TUBE=0.165, SHAFT_Z0=0.145, SHAFT_N=24, TUBE_LOW=0.100,
    COLLAR_BACK=BOOT_TOP, COLLAR_FRONT=BOOT_TOP, Z_SPINE_TOP=BOOT_TOP - 0.010, Z_ARC=0.150, COLLAR_PAD=0.0, TONGUE=0.0, FRONT_FULL=0.0,
    # a thin leather rim: a 1 mm bead, the facing turned in 1.6 mm and down 8 mm [mine]
    ROLL=((0.3 * MM, 0.5 * MM), (-0.6 * MM, 1.0 * MM), (-1.4 * MM, 0.5 * MM)), COLLAR_T=1.6 * MM, COLLAR_FACING=0.008, N_COLLAR_MID=1,
    BULGE_BACK=3 * MM, BULGE_SIDE=1 * MM, COLS=96, RING_STEP_SHAFT=0.006, RING_STEP_FOOT=0.0055, RING_STEP_ARC_OUT=0.0060,
    TOE_STEP=0.0045, OVER_T=1.2 * MM, SOLE_STEP=3.0 * MM, ARC_STEP=3.0 * MM, ACROSS=8, FOOT_TOE_Y=0.146, FOOT_HEEL_Y=-0.103)

# ------------------------------------------------------------------------------- scene data
scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
GROUPS = [g.name for g in body.vertex_groups]
GI = {n: i for i, n in enumerate(GROUPS)}


def row(**w):
    out = np.zeros(len(GROUPS))
    for n, x in w.items():
        out[GI[n]] = x
    return out


def weight(o, W):
    W = np.array(W)
    order = np.argsort(-W, axis=1)
    for i in range(len(W)):
        W[i, order[i, 4:]] = 0
    W[W < .004] = 0
    W /= W.sum(1, keepdims=True)
    for j, n in enumerate(GROUPS):
        sel = np.flatnonzero(W[:, j] > 0)
        if len(sel):
            vg = o.vertex_groups.new(name=n)
            for i in sel:
                vg.add([int(i)], float(W[i, j]), "REPLACE")
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    o.modifiers.new("Armature", "ARMATURE").object = rig


CODE = ml.body_region_codes(body)


# =============================================================================== the reshaped lower leg (the rough test's, unchanged)
def leg_sections(sign):
    """The middle of the leg's section at each height, cut through the body's edges."""
    zs = np.arange(.112, .631, .008)
    out = []
    ends = np.array([e.vertices[:] for e in body.data.edges])
    a, b = BV[ends[:, 0]], BV[ends[:, 1]]
    leg = (np.minimum(a[:, 0] * sign, b[:, 0] * sign) > .005) & (np.maximum(np.abs(a[:, 0]), np.abs(b[:, 0])) < .22)
    for z in zs:
        m = leg & ((a[:, 2] - z) * (b[:, 2] - z) < 0)
        p = a[m] + (b[m] - a[m]) * ((z - a[m, 2]) / (b[m, 2] - a[m, 2]))[:, None]
        out.append(((p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2))
    c = np.array(out)
    for _ in range(10):
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    return zs, c


SECT = {s: leg_sections(s) for s in (1, -1)}


def pump(P, k=K):
    """Strength k of the reshaped calf: the ankle rises, the shin up to z .46 shortens, the lower part slims and the
    calf's two heads bunch; nothing moves above about z .50 (temp/poodle/fig5.py)."""
    P = P.copy()
    g = lambda z, c, w: np.exp(-((z - c) / w) ** 2)               # noqa: E731
    for sign in (1, -1):
        m = P[:, 0] * sign > 0
        zs, c = SECT[sign]
        z = P[m, 2]
        cx, cy = np.interp(z, zs, c[:, 0]), np.interp(z, zs, c[:, 1])
        dx, dy = (P[m, 0] - cx) * sign, P[m, 1] - cy
        r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
        back = np.clip(-np.sin(a), 0, 1) ** 1.3
        heads = 1 - .30 * np.exp(-((np.abs(((a - 1.5 * math.pi) + math.pi) % (2 * math.pi) - math.pi)) / .22) ** 2)
        side = np.cos(a) ** 2 * ss(.55, .15, np.sin(a))
        r2 = r * (1 - .07 * k * g(z, .20, .08)) + k * .0085 * g(z, .385, .050) * back * heads + k * .0030 * g(z, .385, .055) * side
        P[m, 0] = cx + sign * r2 * np.cos(a)
        P[m, 1] = cy + r2 * np.sin(a)
        P[m, 2] = z + .085 * k * (1 - ss(.16, .46, z))
    return P


# The body's shins and knees as a skin piece (meshlib.skin_piece: the body's UVs, its outer edges whole), reshaped by
# `pump`, on the knee 80% and ankle 20% below z .25 blending to the body's own weights by .40, as the shoe is weighted.
# As the rough test built it (1.0.0.1, the user: "Lower leg looks great").
LEG_REGIONS = (36, 15)          # shins, knees: the regions the shoes mask over the leg
LEG_OBJ, LEG_P0, LEG_P, LEG_INFO = ml.skin_piece(
    body, "HQ_Leg_Form", LEG_REGIONS, weight, reshape=pump, collection=COLL, codes=CODE,
    weights=lambda P0, W: ml.rigid_blend(P0, W, row(Knee_L=.8, Ankle_L=.2), row(Knee_R=.8, Ankle_R=.2), .25, .40))
print(f"OUT leg piece: {LEG_INFO['vertices']} vertices, {LEG_INFO['triangles']} triangles, {LEG_INFO['rounded']} midpoints "
      f"rounded, z {LEG_P[:, 2].min():.3f}..{LEG_P[:, 2].max():.3f}")
print("OUT leg piece's join", LEG_INFO["join"])
LV, LT = ml.world_mesh(LEG_OBJ, triangles=True)
_left = LEG_P[LEG_P[:, 0] > 0]
print(f"OUT leg piece's lowest point (left): z {_left[:, 2].min():.4f}; at the back {_left[_left[:, 1] < -0.04][:, 2].min():.4f}")


# =============================================================================== the drawn frame
# Everything is built in the drawn frame, where the profile tables hold: the leg turned 3 degrees toe-down about the ankle
# joint (sl.tilt, about TILT_AT; +TILT lifts the toe). Turned back at the end, the shoe and sock fit the leg and the profile
# is tilted toe-up, as the rough test shipped.
LVD = sl.tilt(LV, -TILT, TILT_AT)
LEFT_T = [t for t in LT if all(LVD[i].x > 0.02 for i in t)]
LEG_TREE = BVHTree.FromPolygons(LVD, [t for t in LEFT_T if all(LVD[i].z < 0.40 for i in t)], all_triangles=True)
LEG_ALL = BVHTree.FromPolygons(LVD, LEFT_T, all_triangles=True)
_edges = {}
for t in LEFT_T:
    for a, b in zip(t, t[1:] + t[:1]):
        k = (min(a, b), max(a, b))
        _edges[k] = _edges.get(k, 0) + 1
_bottom = [LVD[i].z for k, n in _edges.items() if n == 1 for i in k if LVD[i].z < 0.2]
_hits = sum(1 for k in range(360) if LEG_TREE.ray_cast(Vector((0.096, -0.056, SHOE["SHAFT_Z0"])),
                                                       Vector((math.cos(k * math.tau / 360), math.sin(k * math.tau / 360), 0)), 0.2)[0])
print(f"OUT leg's bottom edge in the drawn frame z {min(_bottom):.4f}..{max(_bottom):.4f}; rays hitting at the lowest section "
      f"(z {SHOE['SHAFT_Z0']}) {_hits} of 360")
assert _hits == 360, "the shaft's lowest section lies below the leg's bottom edge"

# =============================================================================== the boot's upper
sl.configure(**SHOE)
shoe = sl.Solid(LEG_TREE)
uv, uf, ut, rows, spine, info_u = sl.build_upper(shoe)
print("OUT upper rings", info_u)
upper = ml.Part()
upper.add(uv, uf, ut)
xs_, ys_ = spine
print(f"OUT upper: {len(uv)} vertices, {len(uf)} faces; rim at z {max(v.z for v in uv):.4f}")

# =============================================================================== the platform sole
SOLE_OUT, SOLE_INNER = 2.5 * MM, 2.0 * MM   # the platform's edge past the upper (shoe8.png: 3-4 mm at the toe) [mine]
SOLE_BANDS = ["welt"] * 3 + ["sidewall"] * 6
# sl.platform_profile: a ledge, a rounded top edge, a wall that bulges a little, a groove at 38% of the height (shoe8.png's
# line round the platform) and a rounded bottom edge [mine]
sole, sole_outline, info_s, lm_s = sl.build_sole(shoe, uv, uf, sl.platform_profile(SOLE_OUT, SOLE_INNER), SOLE_BANDS, 4,
                                                 ref_span=3)
print("OUT sole", info_s)

# =============================================================================== the stiletto heel
# shoelib's block heel under the sole (its top fitted to the sole's underside, its hidden cap), then drawn in below the
# seat: a vertex at the fraction u of the way up from the ground keeps its place at u >= .97 and is scaled toward the heel's
# back line below it, to a tip 9 mm across; the back line leans 8 mm forward on the way down [mine, after the source's heels]
HEEL_BREAST, HEEL_GAP = -0.064, 0.25 * MM
TOPLIFT_H, HEEL_BEV, HEEL_N = 4 * MM, 0.8 * MM, 48
HEEL_LEVELS = (1.0, 0.96, 0.92, 0.88, 0.84, 0.80, 0.75, 0.70, 0.64, 0.57, 0.49, 0.40, 0.30, 0.20, 0.10)
HEEL_CAP, HEEL_CAP_CENTRE = ((0.85, 0.5 * MM), (0.66, 1.0 * MM), (0.33, 2.0 * MM)), 3.0 * MM
STILETTO = dict(tip=0.17, u0=0.50, u1=0.97, power=2.0, lean=0.008)
heel, info_h = sl.build_heel(shoe, sole, breast=HEEL_BREAST, grow=SOLE_OUT - 1.5 * MM, taper_x=1.0, gap=HEEL_GAP,
                             toplift_h=TOPLIFT_H, bevel=HEEL_BEV, sides=HEEL_N, levels=HEEL_LEVELS, cap=HEEL_CAP,
                             centre_drop=HEEL_CAP_CENTRE)
_hy = [v.y for v in heel.verts]
_hx = [v.x for v in heel.verts]
_yb, _cx = min(_hy), (min(_hx) + max(_hx)) / 2
for v in heel.verts:
    u = min(1.0, max(0.0, v.z / max(sl.z_b(v.y) - HEEL_GAP, 1e-6)))
    w = float(ss(STILETTO["u0"], STILETTO["u1"], u)) ** STILETTO["power"]
    s = STILETTO["tip"] + (1 - STILETTO["tip"]) * w
    back = _yb + STILETTO["lean"] * (1 - w)
    v.y = back + (v.y - _yb) * s
    v.x = _cx + (v.x - _cx) * s
_tip = [v for v in heel.verts if v.z < 0.002]
info_h["stiletto_tip_mm"] = [round((max(v.x for v in _tip) - min(v.x for v in _tip)) / MM, 1),
                             round((max(v.y for v in _tip) - min(v.y for v in _tip)) / MM, 1)]
info_h["tip_y"] = round(sum(v.y for v in _tip) / len(_tip), 4)
print("OUT heel", info_h)
sole.extend(heel)

# =============================================================================== the ankle strap, the buckle, the zip
up_tree, _ = ml.tree_any(uv, uf)


def wall(z, d, across, ks):
    """The upper's outer wall on rays in toward the spine at height z, direction d (horizontal, unit), at the offsets ks
    along `across`."""
    out = []
    for k in ks:
        o = Vector((xs_, ys_, z)) + across * k
        hit = up_tree.ray_cast(o + d * 0.20, -d, 0.25)[0]
        assert hit is not None, f"no upper at z {z:.3f}"
        out.append(hit)
    return out


# The strap: a band round the shaft 12 mm wide and 1.5 mm thick, its middle 27 mm under the rim [source: the strap sits just
# under the rim; sizes mine]
STRAP_W, STRAP_T, STRAP_Z, STRAP_OFF, STRAP_N = 12 * MM, 1.5 * MM, BOOT_TOP - 0.027, 0.3 * MM, 144
ks = np.linspace(-STRAP_W / 2, STRAP_W / 2, 5)
top, bot = [], []
for i in range(STRAP_N):
    a = math.tau * i / STRAP_N
    d = Vector((math.cos(a), math.sin(a), 0.0))
    hits = wall(STRAP_Z, d, Vector((0, 0, 1)), ks)
    bot.append([h + d * STRAP_OFF for h in hits])
    top.append([h + d * (STRAP_OFF + STRAP_T - (0.35 * MM if k in (0, 4) else 0.0)) for k, h in enumerate(hits)])
strap = ob.slab(top, bot, REGIONS["strap"], REGIONS["strap"], closed=True)
strap_tree, _ = ml.tree_any(strap.verts, strap.faces)

# The buckle: a rectangular frame with a middle bar on the strap's outer side, 15 x 17 mm [mine]
BK_L, BK_W, BK_B, BK_H = 15 * MM, 17 * MM, 2.2 * MM, 1.6 * MM
def buckle_frame(C, T, B, N, lift):
    A_ = [-BK_L / 2, -BK_L / 2 + BK_B, -BK_B / 2, BK_B / 2, BK_L / 2 - BK_B, BK_L / 2]
    W_ = [-BK_W / 2, -BK_W / 2 + BK_B, BK_W / 2 - BK_B, BK_W / 2]
    solid = lambda ia, ic: 0 <= ia < 5 and 0 <= ic < 3 and not (ia in (1, 3) and ic == 1)     # noqa: E731
    idx, V, F = {}, [], []

    def node(ia, ic, lv):
        if (ia, ic, lv) not in idx:
            idx[ia, ic, lv] = len(V)
            V.append(C + T * A_[ia] + B * W_[ic] + N * (lift + lv * BK_H))
        return idx[ia, ic, lv]
    for ia in range(5):
        for ic in range(3):
            if not solid(ia, ic):
                continue
            F.append(ml.orient(V, [node(ia, ic, 1), node(ia + 1, ic, 1), node(ia + 1, ic + 1, 1), node(ia, ic + 1, 1)], N))
            F.append(ml.orient(V, [node(ia, ic, 0), node(ia + 1, ic, 0), node(ia + 1, ic + 1, 0), node(ia, ic + 1, 0)], -N))
            for (da, dc), e0, e1, out in (((-1, 0), (ia, ic), (ia, ic + 1), -T), ((1, 0), (ia + 1, ic), (ia + 1, ic + 1), T),
                                          ((0, -1), (ia, ic), (ia + 1, ic), -B), ((0, 1), (ia, ic + 1), (ia + 1, ic + 1), B)):
                if not solid(ia + da, ic + dc):
                    F.append(ml.orient(V, [node(*e0, 0), node(*e1, 0), node(*e1, 1), node(*e0, 1)], out))
    return V, F


ib = max(range(STRAP_N), key=lambda i: top[i][2].x)                    # the outer side of the left boot, where the shaft is widest
Cb = top[ib][2].copy()
Tb = (top[(ib + 2) % STRAP_N][2] - top[ib - 2][2]).normalized()
Nb = Tb.cross(Vector((0, 0, 1))).normalized()
Nb = Nb if Nb.x > 0 else -Nb
Bb = Tb.cross(Nb)
bk_lift = 0.3 * MM
for _ in range(40):
    BV_, BF_ = buckle_frame(Cb, Tb, Bb, Nb, bk_lift)
    t_, _ = ml.tree_any(BV_, BF_)
    if not any(t_.overlap(tr) for tr in (strap_tree, up_tree)):
        break
    bk_lift += 0.2 * MM
buckle = ml.Part()
buckle.add(BV_, BF_, [REGIONS["buckle"]] * len(BF_))
print(f"OUT strap at z {STRAP_Z:.3f}; buckle at ({Cb.x:.4f}, {Cb.y:.4f}, {Cb.z:.4f}), {bk_lift / MM:.1f} mm over the strap")

# The zip: a tape 6 mm wide standing 0.7 mm, down the inner side from under the rim to over the welt, passing under the
# strap's place (cut there), and a pull tab at its top [source: a zip line on the inner side; sizes mine]
ZIP_W, ZIP_H, ZIP_TOP, ZIP_LOW = 6 * MM, 0.7 * MM, BOOT_TOP - 0.006, 0.094
d_in = Vector((-1.0, 0.0, 0.0))
zip_part = ml.Part()


def tape(z0, z1, half, height, off=0.35 * MM):
    zs = np.linspace(z0, z1, max(2, int(round(abs(z1 - z0) / 0.002)) + 1))
    kk = np.linspace(-half, half, 3)
    t_, b_ = [], []
    for z in zs:
        hits = wall(float(z), d_in, Vector((0, 1, 0)), kk)
        b_.append([h + d_in * off for h in hits])
        t_.append([h + d_in * (off + height * (0.6 if k in (0, 2) else 1.0)) for k, h in enumerate(hits)])
    return ob.slab(t_, b_, REGIONS["zip"], REGIONS["zip"])


zip_part.extend(tape(ZIP_TOP - 0.010, STRAP_Z + STRAP_W / 2 + 0.0015, ZIP_W / 2, ZIP_H))
zip_part.extend(tape(STRAP_Z - STRAP_W / 2 - 0.0015, ZIP_LOW, ZIP_W / 2, ZIP_H))
zip_part.extend(tape(ZIP_TOP, ZIP_TOP - 0.009, 2.2 * MM, 1.5 * MM, off=0.35 * MM))   # the pull, over the tape's top end
print(f"OUT zip from z {ZIP_TOP:.3f} to {ZIP_LOW:.3f}")

# =============================================================================== the stockings (the true frame, not the drawn one)
# The form: the body's left leg with the reshaped calf (pump moves nothing above z .50), feet left out.
FP = pump(BV)
body.data.calc_loop_triangles()
FORM_T = [tuple(t.vertices) for t in body.data.loop_triangles
          if all(BV[i][0] > 0.004 and BV[i][2] < 0.97 and abs(CODE[i] - 150) > 2 for i in t.vertices)]
FORM = BVHTree.FromPolygons([tuple(p) for p in FP], FORM_T, all_triangles=True)
FORM_FILE = ROOT / "reference/game/workbench/build-harlequin/boots-form.npz"      # the reshaped body, for the skin script
FORM_FILE.parent.mkdir(parents=True, exist_ok=True)
np.savez_compressed(FORM_FILE, P=FP, calf=K)
ST_OFF, BAND_OUT, ST_LOW, ST_COLS, ST_STEP = 2.0 * MM, 0.8 * MM, 0.190, 48, 0.0078      # [mine]
st_z = list(np.linspace(ST_LOW, BAND_Z0, int(round((BAND_Z0 - ST_LOW) / ST_STEP)) + 1))
st_off = [ST_OFF] * len(st_z)
for z, o in ((BAND_Z0 + 0.0015, ST_OFF + BAND_OUT), (0.814, ST_OFF + BAND_OUT), (0.821, ST_OFF + BAND_OUT), (0.828, ST_OFF + BAND_OUT),
             (0.835, ST_OFF + BAND_OUT), (0.842, ST_OFF + BAND_OUT), (STOCKING_TOP - 0.0015, ST_OFF + BAND_OUT),
             (STOCKING_TOP, ST_OFF + BAND_OUT - 0.4 * MM), (STOCKING_TOP + 0.0004, 1.9 * MM)):
    st_z.append(z)
    st_off.append(o)
n_band0 = int(round((BAND_Z0 - ST_LOW) / ST_STEP))                    # the first band row's index - 1
# the leg's middle line, smoothed
cen = []
o = (0.096, -0.056)
for z in st_z:
    for _ in range(2):
        pts = []
        for k in range(72):
            a = math.tau * k / 72
            hit = FORM.ray_cast(Vector((o[0], o[1], z)), Vector((math.cos(a), math.sin(a), 0.0)), 0.25)[0]
            if hit is not None:
                pts.append((hit.x, hit.y))
        o = ml.poly_centroid(ml.hull2d(pts))
    cen.append(o)
cen = np.array(cen)
for _ in range(12):
    cen[1:-1] = (cen[:-2] + 2 * cen[1:-1] + cen[2:]) / 4
R = np.zeros((len(st_z), ST_COLS))
for r, z in enumerate(st_z):
    for j in range(ST_COLS):
        a = math.tau * j / ST_COLS
        hit = FORM.ray_cast(Vector((cen[r][0], cen[r][1], z)), Vector((math.cos(a), math.sin(a), 0.0)), 0.25)
        assert hit[0] is not None, f"no leg at z {z:.3f}, column {j}"
        R[r, j] = hit[3]
# The rays pass between the form's vertices: where a vertex stands further out than the rays round it found (a ridge of
# the knee, the thigh's facets), the four rings and columns round it are raised to it, or the skin shows through as slivers.
_zs, _n = np.array(st_z[:n_band0 + 8]), 0
for _pass in range(2):
    for i in sorted({i for t in FORM_T for i in t}):
        x, y, z = FP[i]
        if not (_zs[0] < z < _zs[-1]):
            continue
        r1 = int(np.searchsorted(_zs, z))
        r0 = r1 - 1
        fz = (z - _zs[r0]) / (_zs[r1] - _zs[r0])
        cx, cy = cen[r0][0] * (1 - fz) + cen[r1][0] * fz, cen[r0][1] * (1 - fz) + cen[r1][1] * fz
        rr, a = math.hypot(x - cx, y - cy), math.atan2(y - cy, x - cx) % math.tau
        j0 = int(a / math.tau * ST_COLS) % ST_COLS
        j1, fa = (j0 + 1) % ST_COLS, a / math.tau * ST_COLS % 1.0
        here = ((R[r0, j0] * (1 - fa) + R[r0, j1] * fa) * (1 - fz) + (R[r1, j0] * (1 - fa) + R[r1, j1] * fa) * fz)
        if rr > here:                                                    # the tube, as interpolated at the vertex, is under it: lift its four corners
            for r_, j_ in ((r0, j0), (r0, j1), (r1, j0), (r1, j1)):
                R[r_, j_] += rr - here
            _n += 1
print(f"OUT stocking: {_n} ring points raised to a vertex of the form")
for r in range(len(_zs), len(st_z)):                                  # the rim's rows (their heights turn back): no closer than the row under them
    R[r] = np.maximum(R[r], R[len(_zs) - 1])
for r in range(n_band0 - 6, len(st_z)):                                # round the thigh, where the facets are widest: no point under its neighbours less 0.3 mm
    R[r] = np.maximum(R[r], np.maximum(np.roll(R[r], 1), np.roll(R[r], -1)) - 0.3 * MM)
Rs = R.copy()


def _smooth(A):
    A = (np.roll(A, 1, 1) + 2 * A + np.roll(A, -1, 1)) / 4
    A[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4
    return A


for _ in range(10):                                                    # its own smooth shape, over the form: a smooth cover, not the form's facets
    Rs = np.maximum(R, _smooth(Rs))
Rs = np.maximum(_smooth(Rs), R - 0.4 * MM)
st_rows = [[Vector((cen[r][0] + math.cos(math.tau * j / ST_COLS) * (Rs[r, j] + st_off[r]),
                    cen[r][1] + math.sin(math.tau * j / ST_COLS) * (Rs[r, j] + st_off[r]), st_z[r])) for j in range(ST_COLS)]
           for r in range(len(st_z))]
stocking = ml.Part()
sv_, sf_, stg = [p for row in st_rows for p in row], [], []
for r in range(len(st_rows) - 1):
    for j in range(ST_COLS):
        j1 = (j + 1) % ST_COLS
        f = [r * ST_COLS + j, r * ST_COLS + j1, (r + 1) * ST_COLS + j1, (r + 1) * ST_COLS + j]
        cq = sum((sv_[i] for i in f), Vector()) / 4
        if ml.newell(sv_, f).dot(Vector((cq.x - cen[r][0], cq.y - cen[r][1], 0))) < 0:
            f.reverse()
        sf_.append(tuple(f))
        stg.append(REGIONS["band"] if r >= n_band0 else REGIONS["stocking"])
stocking.add(sv_, sf_, stg)
_cl = ml.clearance([p for row in st_rows[:-2] for p in row], FORM)
print(f"OUT stocking: {len(st_rows)} rings of {ST_COLS}, z {ST_LOW:.3f}..{STOCKING_TOP:.3f}; off the form {_cl[0]:.2f} mm at the least; "
      f"round the thigh at the band {sum((st_rows[n_band0 + 3][j] - st_rows[n_band0 + 3][j - 1]).length for j in range(ST_COLS)) * 100:.1f} cm, "
      f"the calf at z .385 {2 * math.pi * float(Rs[int(np.argmin(np.abs(np.array(st_z) - .385)))].mean()) * 100:.1f} cm, "
      f"the ankle {2 * math.pi * float(Rs[:12].mean(1).min()) * 100:.1f} cm")

ob.weld(strap)                                                        # slabs come with a vertex per face corner: one island a face at stage 5
ob.weld(zip_part)
# =============================================================================== objects and checks
PIECES = {"HQ_BootUpper": (upper, None), "HQ_BootSole": (sole, 50), "HQ_BootStrap": (strap, 60), "HQ_BootBuckle": (buckle, 40),
          "HQ_BootZip": (zip_part, 50), "HQ_Stocking": (stocking, 60)}
TRUE_FRAME = {"HQ_Stocking"}
COLOURS = {"HQ_BootUpper": (0.80, 0.60, 0.16), "HQ_BootSole": (0.70, 0.52, 0.13), "HQ_BootStrap": (0.86, 0.66, 0.20),
           "HQ_BootBuckle": (0.95, 0.82, 0.40), "HQ_BootZip": (0.60, 0.45, 0.12), "HQ_Stocking": (0.30, 0.22, 0.50),
           "HQ_Leg_Form": (0.87, 0.70, 0.60), "HQ_ReviewBody": (0.78, 0.72, 0.68)}
SHARP_TAGS = {"HQ_BootUpper": [(REGIONS["upper"], REGIONS["collar"])], "HQ_Stocking": [(REGIONS["stocking"], REGIONS["band"])]}
tris = {}
for name, (part, sharp) in PIECES.items():
    if name not in TRUE_FRAME:
        part.verts = sl.tilt(part.verts, TILT, TILT_AT)     # back to the leg: the profile toe-up by 3 degrees
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp,
                                   provisional_uv="render" not in OPT, sharp_tags=SHARP_TAGS.get(name, ()))
LEG_OBJ.hide_render = True
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in PIECES}        # the form is not part of the item
own, pairs = ml.crossings(meshes)
print("OUT tris", tris, sum(tris.values()), "crossings: self", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()})
for (a, b) in pairs:
    ta, tb = (BVHTree.FromPolygons(*meshes[q], all_triangles=True) for q in (a, b))
    Va, Fa = meshes[a]
    cen_ = sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i, _ in ta.overlap(tb)})
    print(f"OUT   {a} x {b} at", [c for c in cen_ if c[0] > 0][:24])
# the body drawn under the item (everything but the feet, shins and knees it hides) against the stocking
_drawn = [tuple(t.vertices) for t in body.data.loop_triangles
          if all(BV[i][0] > 0.004 and BV[i][2] < 0.90 and min(abs(CODE[i] - c) for c in (150, 36, 15)) > 2 for i in t.vertices)]
_dt = BVHTree.FromPolygons([tuple(p) for p in BV], _drawn, all_triangles=True)
skin_x = len(BVHTree.FromPolygons(*meshes["HQ_Stocking"], all_triangles=True).overlap(_dt))
_sv, _sf = meshes["HQ_Stocking"]
_zz = sorted(round(sum(_sv[k].z for k in _sf[i]) / 3, 2) for i, _ in BVHTree.FromPolygons(_sv, _sf, all_triangles=True).overlap(_dt))
print("OUT stocking x the drawn skin (thigh):", skin_x, {z: _zz.count(z) for z in sorted(set(_zz))})
st_t = BVHTree.FromPolygons(*meshes["HQ_Stocking"], all_triangles=True)
gaps = dict(stocking_form_mm=round(_cl[0], 2),
            upper_stocking_mm=round(ml.clearance([v for v in meshes["HQ_BootUpper"][0] if v.z > 0.20 and v.x > 0], st_t)[0], 2))
allz = [v.z for n in PIECES for v in meshes[n][0]]
_shoe = [v for n in ("HQ_BootUpper", "HQ_BootSole") for v in meshes[n][0] if v.x > 0]
length = dict(shoe_y_mm=[round(min(v.y for v in _shoe) / MM, 1), round(max(v.y for v in _shoe) / MM, 1)],
              shoe_length_mm=round((max(v.y for v in _shoe) - min(v.y for v in _shoe)) / MM, 1), bare_foot_mm=248)
print(f"OUT gaps {gaps}; lowest z {min(allz):.4f}, highest {max(allz):.4f}; {length}")
report = dict(stocking_x_drawn_skin=skin_x, tris=tris, total_tris=sum(tris.values()), crossings_self=own,
              crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()}, gaps=gaps, sole=info_s, heel=info_h,
              upper=info_u, strap=dict(z=STRAP_Z, buckle_lift_mm=round(bk_lift / MM, 2)), length=length, calf=K,
              lowest_z=round(min(allz), 5))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")

# =============================================================================== review
if "render" in OPT:
    import render_sock_hop_shoes as rv
    names = [*PIECES]
    rv.review(OPT["render"], names, COLOURS)
    # the whole legs: the body without the regions the item hides (feet, shins, knees), so nothing hidden pokes through
    keep = [tuple(t.vertices) for t in body.data.loop_triangles if all(min(abs(CODE[i] - c) for c in (150, 36, 15)) > 2 for i in t.vertices)]
    me_ = bpy.data.meshes.new("HQ_ReviewBody")
    me_.from_pydata([tuple(p) for p in BV], [], keep)
    for p_ in me_.polygons:
        p_.use_smooth = True
    rb = bpy.data.objects.new("HQ_ReviewBody", me_)
    scene.collection.objects.link(rb)
    rv.MM_PX = 0.62e-3
    rv.VIEWS = {"legs_front": ((0, 1, 0), (1100, 1600)), "legs_side": ((1, 0, 0), (800, 1600)), "legs_back": ((0, -1, 0), (1100, 1600)),
                "legs_threeq": ((0.75, 0.60, 0.15), (1100, 1600))}
    rv.review(OPT["render"], names + ["HQ_ReviewBody"], COLOURS, centre=Vector((0.0, -0.02, 0.47)))
    bpy.data.objects.remove(rb)
    bpy.data.meshes.remove(me_)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
