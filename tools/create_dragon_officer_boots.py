"""Dragon Officer Outfit: the knee boots, for HUM_F (camp shoes, projects/dragon-officer-boots). Stage 3, the shell.

The plan (the user, 2026-12-02): brown leather knee boots with a low block heel and "a pointier toe" than the Sock Hop Mary
Janes; "I wouldn't go with a direct copy of Sock Hop or Harlequin"; built like Queen's Garments' tall heeled boots, rigid
from the knee over a reshaped lower leg ("we will probably need to go with a similar lower leg mesh").

A fork of tools/create_harlequin_boots.py for its structure only (shoelib's last, sole and heel; the reshaped leg as a skin
piece; the 3 degree drawn frame). What differs:
- the heel is low: the sole's underside and the insole are the high heel's lines scaled to HEEL (4 cm at the back) with a
  thin sole (6 mm under the heel seat, 9 mm under the ball), no platform;
- the leg is posed gently: calf strength CALF 0.40 (the ankle rises 3.4 cm, against 4.7 for the 10 cm heels);
- the box's top is lowered to that foot (6 cm at the counter, 2 cm at the toe box) and the toe is longer and drawn to a
  point (TOE, the half widths from the ball forward, the toe's exponent);
- the shaft runs to BOOT_TOP under the knee; a plain block heel, no stiletto; no strap, zip or stocking.
The cuff, the lacing, the toe cap and the gold trim are a later pass.

Objects (collection DO_BootsItem, face attribute DO_Region): DO_BootUpper, DO_BootSole (welt, sidewall, heel, toplift);
DO_Leg_Skin is the reshaped shins and knees (the bare knee above the rim).

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/create_dragon_officer_boots.py -- [--save] [--render=<folder>] [--calf=0.40] [--toe=45] [--heel=40]
Numbers marked [mine] are my choices.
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
REPORT = Path(OPT.get("report", ROOT / "projects/dragon-officer-boots/review/stage3-boots.json"))
MM = ml.MM
ss = ml.smoothstep_array
COLL, MAT, ATTR = "DO_BootsItem", "DO_Boots", "DO_Region"
REGIONS = dict(none=0, upper=90, collar=91, facing=92, edge=93, footbed=94, outsole=95, heel=96, toplift=97, strap=98,
               buckle=99, sock=100, cuff=101, lace=102, welt=103, keeper=104, sidewall=105, stocking=106, band=107, zip=108)
K = float(OPT.get("calf", .40))  # the calf strength that passed on the Sock Hop heels (the user's "a"); --calf to compare
BOOT_TOP = float(OPT.get("top", 0.44))   # under the knee [mine; Queen's Garments' run .46-.55]
HEEL = float(OPT.get("heel", 40)) * 0.001   # the sole's underside at the back [source: a low block heel, about 4 cm]
_BOOT_TOP_OLD = 0.255                # the boot's rim [source: 25 cm on her left boot, 30 on the nearer one]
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
# ---- from the 10 cm heel's lines to a low heel [mine]
_F = HEEL / 0.1010
_ZB0 = ZB_CTRL
ZB_CTRL = tuple((y, z * _F) for y, z in _ZB0)


def _thick(y):                                          # the sole: 6 mm under the heel seat, 9 mm from the ball forward
    return 0.006 + 0.003 * min(1.0, max(0.0, (y + 0.06) / 0.07))


ZI_CTRL = tuple((y, zb * _F + _thick(y)) for (y, zb) in _ZB0)
# behind and over the ankle the box only follows the leg down (1.3 cm lower than under the 10 cm heel); the instep and toe box lower more
_DROP = ((-0.160, 0.013), (-0.030, 0.013), (-0.010, 0.030), (0.000, 0.034), (0.008, 0.0375), (0.015, 0.037), (0.023, 0.030),
         (0.032, 0.024), (0.040, 0.019), (0.050, 0.015), (0.058, 0.014), (0.078, 0.015), (0.100, 0.019), (0.130, 0.024))
# (2026-12-02: the first shell kept the high heel's peak over the ankle, z .146 at y 0, 1.3 cm lower: a hump on the boot's
# front where the shaft meets the vamp, which the user marked. The top line now only falls from the shin's front forward.)


def _drop(y):
    return float(np.interp(y, [p[0] for p in _DROP], [p[1] for p in _DROP])) * (0.1010 - HEEL) / 0.0610


ZT_CTRL = tuple((y, z - _drop(y)) for y, z in ZT_CTRL)
# A closed boot has no opening over the ankle: the dip in the box's top between the counter and the instep (the pump's
# topline) is filled level, or it shows as a dent in the boot's side where the box meets the shaft [mine].
ZT_CTRL = tuple((y, max(z, float(np.interp(y, [-0.100, -0.090, -0.020, -0.010, 0.000], [0.0, 0.135, 0.135, 0.130, 0.125]))) if -0.100 < y < 0.0 else z)
                for y, z in ZT_CTRL)
# the forefoot drawn to a point: half widths from the ball forward
A_CTRL = A_CTRL[:8] + ((0.030, 0.0465), (0.050, 0.0440), (0.066, 0.0385), (0.080, 0.0320), (0.092, 0.0255))
TOE_FROM = 0.0
TOE_ADD = float(OPT.get("toe", 45)) * MM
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
    Y_FOOT_BACK=Y_BACK, Y_HC=-0.096, Y_TC=Y_TC, Y_TIP=Y_TIP, PT=0.85, PT_H=0.55, NT=1.6, HW=4 * MM, HB=7 * MM,
    K_FILLET=float(OPT.get("fillet", 0.020)), FILLET_FADE=float(OPT.get("fade", 0.030)), SHAFT_OFF=lambda z: (SHAFT_MM + 6.0 * float(ss(0.30, 0.43, z))) * MM, Z_TUBE=0.165, SHAFT_Z0=0.145, SHAFT_N=int(round((BOOT_TOP - 0.145) / 0.006)) + 2, TUBE_LOW=float(OPT.get("tube-low", 0.040)),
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
    body, "DO_Leg_Skin", LEG_REGIONS, weight, reshape=pump, collection=COLL, codes=CODE,
    # a knee boot is rigid from the knee (Queen's Garments' tall boots: Knee_L/Knee_R alone): the leg inside it moves with it,
    # and returns to the body's own weights over the 8 cm above the rim's height
    weights=lambda P0, W: ml.rigid_blend(P0, W, row(Knee_L=1.0), row(Knee_R=1.0), .40, .48))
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
LEG_TREE = BVHTree.FromPolygons(LVD, [t for t in LEFT_T if all(LVD[i].z < 0.52 for i in t)], all_triangles=True)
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
HEEL_BREAST, HEEL_GAP = -0.058, 0.25 * MM
TOPLIFT_H, HEEL_BEV, HEEL_N = 4 * MM, 0.8 * MM, 48
HEEL_LEVELS = (1.0, 0.96, 0.92, 0.88, 0.84, 0.80, 0.75, 0.70, 0.64, 0.57, 0.49, 0.40, 0.30, 0.20, 0.10)
HEEL_CAP, HEEL_CAP_CENTRE = ((0.85, 0.5 * MM), (0.66, 1.0 * MM), (0.33, 2.0 * MM)), 3.0 * MM
heel, info_h = sl.build_heel(shoe, sole, breast=HEEL_BREAST, grow=SOLE_OUT - 1.5 * MM, taper_x=1.0, gap=HEEL_GAP,
                             toplift_h=TOPLIFT_H, bevel=HEEL_BEV, sides=HEEL_N, levels=HEEL_LEVELS, cap=HEEL_CAP,
                             centre_drop=HEEL_CAP_CENTRE)
print("OUT heel", info_h)
sole.extend(heel)

# =============================================================================== the cuff, the eyelets, the laces
# Each is its own object set on the shaft's outer wall (the drawn frame; the front is +y). [source] = the user's picture,
# [painted] = the approved front view, the rest [mine].
up_tree, _ = ml.tree_any(uv, uf)


def wall_at(z, d, side=0.0):
    """The shaft's outer wall and its normal on a ray in toward the spine at height z from direction d, `side` metres
    along the horizontal across d."""
    across = Vector((-d.y, d.x, 0.0))
    o = Vector((xs_, ys_, z)) + across * side
    hit, nrm, _, _ = up_tree.ray_cast(o + d * 0.25, -d, 0.30)
    assert hit is not None, f"no shaft at z {z:.3f}"
    return hit, (nrm if nrm.dot(d) > 0 else -nrm)


# The cuff: a turned-down band standing 2.5 mm proud, 50 mm deep at the sides and back; in front its top dips in a V
# notch and its lower edge comes down to a point [source: a cuff with a V notch in front; painted: about 46 mm deep].
CUFF_T, CUFF_OFF, CUFF_N, CUFF_ROWS = 2.5 * MM, 0.5 * MM, 96, 7
CUFF_DEEP, CUFF_POINT, CUFF_NOTCH = 0.050, 0.032, 0.036
top, bot = [], []
for i in range(CUFF_N):
    a = math.tau * i / CUFF_N
    d = Vector((math.cos(a), math.sin(a), 0.0))
    ph = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)           # the angle from straight ahead
    z_t = BOOT_TOP - 0.005 - CUFF_NOTCH * max(0.0, 1 - ph / 0.46)
    z_l = BOOT_TOP - CUFF_DEEP - CUFF_POINT * max(0.0, 1 - ph / 0.60)
    tr, br = [], []
    for k in range(CUFF_ROWS):
        z = z_t + (z_l - z_t) * k / (CUFF_ROWS - 1)
        hit, n = wall_at(z, d)
        edge = 0.6 * MM if k in (0, CUFF_ROWS - 1) else 0.0                # the two edges eased in: a soft leather edge
        br.append(hit + n * CUFF_OFF)
        tr.append(hit + n * (CUFF_OFF + CUFF_T - edge))
    top.append(tr)
    bot.append(br)
cuff = ob.slab(top, bot, REGIONS["cuff"], REGIONS["cuff"], closed=True)
ob.weld(cuff)
print(f"OUT cuff: {1000 * CUFF_DEEP:.0f} mm deep, {1000 * (CUFF_DEEP + CUFF_POINT):.0f} at the front point, notch {1000 * CUFF_NOTCH:.0f} mm, {1000 * CUFF_T:.1f} mm proud")

# The lacing: LACE_ROWS pairs of ring eyelets either side of the front's middle line, from over the ankle to under the
# cuff's point, and a cord crossing between each pair and the next [source: about nine crossed pairs through rings].
LACE_ROWS, LACE_Z0, LACE_Z1, LACE_HALF = 9, 0.152, BOOT_TOP - CUFF_DEEP - CUFF_POINT - 0.014, 0.0175
EYE_R, EYE_T, CORD_R = 5.0 * MM, 1.25 * MM, 1.6 * MM
front = Vector((0.0, 1.0, 0.0))
eyes = ml.Part()
laces = ml.Part()
E = {}                                                   # (row, side) -> (centre, normal)
for r in range(LACE_ROWS):
    z = LACE_Z0 + (LACE_Z1 - LACE_Z0) * r / (LACE_ROWS - 1)
    for sd in (-1, 1):
        hit, n = wall_at(z, front, sd * LACE_HALF)
        c = hit + n * (EYE_T + 0.4 * MM)
        E[r, sd] = (c, n)
        u_ = n.cross(Vector((0, 0, 1))).normalized()
        w_ = n.cross(u_).normalized()
        V_, F_ = [], []
        NS_, NT_ = 14, 6
        for p in range(NS_):
            ph = math.tau * p / NS_
            rd = u_ * math.cos(ph) + w_ * math.sin(ph)
            for q in range(NT_):
                th = math.tau * q / NT_
                V_.append(c + rd * (EYE_R + EYE_T * math.cos(th)) + n * (EYE_T * math.sin(th)))
        for p in range(NS_):
            for q in range(NT_):
                fc = [p * NT_ + q, ((p + 1) % NS_) * NT_ + q, ((p + 1) % NS_) * NT_ + (q + 1) % NT_, p * NT_ + (q + 1) % NT_]
                ring_c = c + (u_ * math.cos(math.tau * (p + 0.5) / NS_) + w_ * math.sin(math.tau * (p + 0.5) / NS_)) * EYE_R
                F_.append(ml.orient(V_, fc, sum((V_[k] for k in fc), Vector()) / 4 - ring_c))
        eyes.add(V_, F_, [REGIONS["buckle"]] * len(F_))


def cord(r0, s0, r1, s1, lift):
    """A round cord from eyelet (row r0, side s0) to (r1, s1), lying on the shaft's wall all its length and bowed out by
    `lift` at its middle so two crossing cords pass each other. It starts and ends at the eyelets' rims, not their middles:
    two cords meet every eyelet, and through its middle both would cross the ring and each other."""
    NSEG, NSD = 12, 6
    z0 = LACE_Z0 + (LACE_Z1 - LACE_Z0) * r0 / (LACE_ROWS - 1)
    z1 = LACE_Z0 + (LACE_Z1 - LACE_Z0) * r1 / (LACE_ROWS - 1)
    a, b = np.array([s0 * LACE_HALF, z0]), np.array([s1 * LACE_HALF, z1])
    e = (b - a) / np.linalg.norm(b - a)
    a, b = a + e * (EYE_R + EYE_T + 0.4 * MM), b - e * (EYE_R + EYE_T + 0.4 * MM)
    pts = []
    for s in range(NSEG + 1):
        tt = s / NSEG
        sd, z = a * (1 - tt) + b * tt
        hit, n = wall_at(float(z), front, float(sd))
        pts.append((hit + n * (CORD_R + 0.35 * MM + lift * math.sin(math.pi * tt)), n))
    V_, F_ = [], []
    for k, (p, n) in enumerate(pts):
        ax = (pts[min(k + 1, NSEG)][0] - pts[max(k - 1, 0)][0]).normalized()
        bb = ax.cross(n).normalized()
        nn = bb.cross(ax).normalized()
        for q in range(NSD):
            th = math.tau * q / NSD
            V_.append(p + (nn * math.cos(th) + bb * math.sin(th)) * CORD_R)
    for s in range(NSEG):
        for q in range(NSD):
            fc = [s * NSD + q, (s + 1) * NSD + q, (s + 1) * NSD + (q + 1) % NSD, s * NSD + (q + 1) % NSD]
            mid = (pts[s][0] + pts[s + 1][0]) / 2
            F_.append(ml.orient(V_, fc, sum((V_[k] for k in fc), Vector()) / 4 - mid))
    laces.add(V_, F_, [REGIONS["lace"]] * len(F_))


for r in range(LACE_ROWS - 1):
    cord(r, -1, r + 1, 1, 0.0)                           # one of each pair passes under
    cord(r, 1, r + 1, -1, 4.0 * MM)                      # and one over
# the stud the lacing ends on, at the ankle [source: a gold stud under the lowest crossing]
hit, n = wall_at(LACE_Z0 - 0.022, front)
u_ = n.cross(Vector((0, 0, 1))).normalized()
w_ = n.cross(u_).normalized()
V_, F_ = [], []
SR, SL = 6.0 * MM, 4
for l in range(SL):
    el = (math.pi / 2) * l / SL
    for q in range(12):
        ph = math.tau * q / 12
        V_.append(hit + (u_ * math.cos(ph) + w_ * math.sin(ph)) * SR * math.cos(el) + n * (0.4 * MM + SR * 0.6 * math.sin(el)))
V_.append(hit + n * (0.4 * MM + SR * 0.6))
for l in range(SL - 1):
    for q in range(12):
        F_.append(ml.orient(V_, [l * 12 + q, l * 12 + (q + 1) % 12, (l + 1) * 12 + (q + 1) % 12, (l + 1) * 12 + q], n))
for q in range(12):
    F_.append(ml.orient(V_, [(SL - 1) * 12 + q, (SL - 1) * 12 + (q + 1) % 12, len(V_) - 1], n))
eyes.add(V_, F_, [REGIONS["buckle"]] * len(F_))
print(f"OUT lacing: {LACE_ROWS} pairs of eyelets {1000 * 2 * LACE_HALF:.0f} mm apart from z {LACE_Z0:.3f} to {LACE_Z1:.3f}; {2 * (LACE_ROWS - 1)} cords {2000 * CORD_R:.1f} mm thick")

# =============================================================================== objects and checks
PIECES = {"DO_BootUpper": (upper, None), "DO_BootSole": (sole, 50), "DO_BootCuff": (cuff, 50), "DO_BootEyelets": (eyes, None),
          "DO_BootLaces": (laces, None)}
COLOURS = {"DO_BootCuff": (0.50, 0.32, 0.18), "DO_BootEyelets": (0.85, 0.68, 0.25), "DO_BootLaces": (0.62, 0.45, 0.25),
           "DO_BootUpper": (0.42, 0.26, 0.15), "DO_BootSole": (0.25, 0.16, 0.10), "DO_Leg_Skin": (0.87, 0.70, 0.60),
           "DO_ReviewBody": (0.78, 0.72, 0.68)}
SHARP_TAGS = {"DO_BootUpper": [(REGIONS["upper"], REGIONS["collar"])]}
tris = {}
for name, (part, sharp) in PIECES.items():
    part.verts = sl.tilt(part.verts, TILT, TILT_AT)     # back to the leg: the profile toe-up by 3 degrees
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp,
                                   provisional_uv="render" not in OPT, sharp_tags=SHARP_TAGS.get(name, ()))
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in PIECES}
own, pairs = ml.crossings(meshes)
print("OUT tris", tris, sum(tris.values()), "crossings: self", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()})
leg_t = BVHTree.FromPolygons(LV, LT, all_triangles=True)
leg_x = len(BVHTree.FromPolygons(*meshes["DO_BootUpper"], all_triangles=True).overlap(leg_t))
_uv, _uf = meshes["DO_BootUpper"]
_xz = sorted({(round(sum(_uv[k].y for k in _uf[i]) / 3, 2), round(sum(_uv[k].z for k in _uf[i]) / 3, 2)) for i, _ in BVHTree.FromPolygons(_uv, _uf, all_triangles=True).overlap(leg_t)})
print("OUT boot x leg places (y, z):", _xz[:40])
allz = [v.z for n in PIECES for v in meshes[n][0]]
_shoe = [v for n in PIECES for v in meshes[n][0] if v.x > 0 and v.z < 0.10]     # the foot, not the calf above it
_up = [v for v in meshes["DO_BootUpper"][0] if v.x > 0]
length = dict(shoe_y_mm=[round(min(v.y for v in _shoe) / MM, 1), round(max(v.y for v in _shoe) / MM, 1)],
              shoe_length_mm=round((max(v.y for v in _shoe) - min(v.y for v in _shoe)) / MM, 1), bare_foot_mm=248,
              bare_foot_y_mm=[-105, 146])
widths = {f"y {y:+.2f}": round((max(v.x for v in _up if abs(v.y - y) < 0.006) - min(v.x for v in _up if abs(v.y - y) < 0.006)) / MM, 1)
          for y in (0.02, 0.06, 0.10, 0.13) if any(abs(v.y - y) < 0.006 for v in _up)}
_c = [v for v in _uv if v.x > 0 and abs(v.x - 0.098) < 0.012]
_zs = [round(z, 2) for z in np.arange(0.30, 0.055, -0.02)]
_front = [max((v.y for v in _c if abs(v.z - z) < 0.011), default=float("nan")) for z in _zs]
_bend = [(_front[i - 1] - 2 * _front[i] + _front[i + 1]) / MM for i in range(1, len(_front) - 1)]
print("OUT front profile down the middle, y in mm every 2 cm from z .30:", " ".join(f"{y / MM:.0f}" for y in _front),
      "; bend (a hump is a negative then a positive run):", " ".join(f"{b:+.0f}" for b in _bend))
print(f"OUT boot x reshaped leg: {leg_x} crossings; lowest z {min(allz):.4f}, rim {max(allz):.4f}; {length}; upper's width by y (mm) {widths}")
report = dict(tris=tris, total_tris=sum(tris.values()), crossings_self=own, crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()},
              upper_x_leg=leg_x, sole=info_s, heel=info_h, upper=info_u, length=length, widths=widths, calf=K, heel_m=HEEL,
              boot_top=BOOT_TOP, lowest_z=round(min(allz), 5))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")

# =============================================================================== review
if "render" in OPT:
    import render_sock_hop_shoes as rv
    names = [*PIECES]
    rv.review(OPT["render"], names, COLOURS)
    keep = [tuple(t.vertices) for t in body.data.loop_triangles if all(min(abs(CODE[i] - c) for c in (150, 36, 15)) > 2 for i in t.vertices)]
    me_ = bpy.data.meshes.new("DO_ReviewBody")
    me_.from_pydata([tuple(p) for p in BV], [], keep)
    for p_ in me_.polygons:
        p_.use_smooth = True
    rb = bpy.data.objects.new("DO_ReviewBody", me_)
    scene.collection.objects.link(rb)
    rv.MM_PX = 0.62e-3
    rv.VIEWS = {"legs_front": ((0, 1, 0), (1100, 1600)), "legs_side": ((1, 0, 0), (800, 1600)), "legs_back": ((0, -1, 0), (1100, 1600)),
                "legs_threeq": ((0.75, 0.60, 0.15), (1100, 1600))}
    rv.review(OPT["render"], names + ["DO_ReviewBody", "DO_Leg_Skin"], COLOURS, centre=Vector((0.0, -0.02, 0.33)))
    bpy.data.objects.remove(rb)
    bpy.data.meshes.remove(me_)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
