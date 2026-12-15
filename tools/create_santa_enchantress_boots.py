"""Santa's Enchantress Outfit: the knee boots and sheer stockings, for HUM_F (camp shoes, projects/santa-enchantress-boots). Stage 3.

Route (pieces.json boot_shafts, boot_feet, boot_straps, stockings; the user, 2026-12-14: "Harlequin matched to Checkmate"):
a fork of tools/create_harlequin_boots.py (Harlequin's platform stiletto boots and stockings, passed in game), whose
upper is shoelib's closed boot with its collar at BOOT_TOP: here raised from Harlequin's 25.5 cm ankle to a knee boot.
The pointed toe, slim stiletto and the shaft's straight line from ankle to knee are studied on Obscen1ty's Checkmate
Reimagined boot (HUM_F_Check_Reim_Boots#04, study only, no mesh reused). What changes from Harlequin [pack heights, cm
above the sole + SOLE]:
- BOOT_TOP 49 cm [pack: boot_top]; the leg form read up to LEG_TOP so the shaft reaches it;
- the strap round the shaft 25 mm wide at 37.1-40.8 cm [pack], the square buckle 36 x 36 mm outside, 28 inside
  [pieces.json]; the inner zip from the heel to 20 mm under the strap [pieces.json: opens];
- the stocking ends under the fur band at 77.5 cm [pack: stocking_band 73.5-78.1], its band (the welt) hidden under it;
- the fur cuff and the stocking's fur band, bows and bells are other scripts.

Objects (collection SE_BootsItem, material SE_Boots, face attribute SE_Region), each holding both feet:
  SE_BootUpper (90 upper, 91 collar), SE_BootSole, SE_BootStrap (98), SE_BootBuckle (99), SE_BootZip (108),
  SE_Stocking (106 stocking, 107 band); SE_Leg_Form is the form only.

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_boots.py -- [--save] [--render=<folder>]
The numbers marked [mine] are my choices.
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
REPORT = Path(OPT.get("report", ROOT / "projects/santa-enchantress-boots/review/stage3-boots.json"))
MM = ml.MM
ss = ml.smoothstep_array
COLL, MAT, ATTR = "SE_BootsItem", "SE_Boots", "SE_Region"
REGIONS = dict(none=0, upper=90, collar=91, facing=92, edge=93, footbed=94, outsole=95, heel=96, toplift=97, strap=98,
               buckle=99, sock=100, cuff=101, lace=102, welt=103, keeper=104, sidewall=105, stocking=106, band=107, zip=108)
K = float(OPT.get("calf", 0.55))  # .55, the Sock Hop heels' reshaped calf: through 1.0.0.19 and again from 1.0.0.22, once the thigh band (1.0.0.21) left
# nothing of another item below the thigh (the user, 2026-12-07: "with this change they effectively become detached items");
# 0, the standard leg, in 1.0.0.20-1.0.0.21 (the user: "a version with a standard leg/foot"); --calf to compare
SOLE = -0.00676
BOOT_TOP = SOLE + 0.490          # the boot's rim [pack: boot_top 49 cm]
LEG_TOP = 0.56                  # the leg form is read up to here (Harlequin's .40 stopped under the knee)
STOCKING_TOP, BAND_Z0 = SOLE + 0.775, SOLE + 0.742   # the welt, under the fur band [pack: stocking_band 73.5-78.1]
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
# The user, 2026-12-14 (option 2): a thinner platform and an almond toe, after the source (a slim almond toe on a thin
# platform, about 1.5 cm) and Checkmate's steeper foot. The forefoot's insole and the toe box come down PLAT_DROP (28 mm of
# platform under the ball to about 16), easing in over the arch, so the heel's rise over the ball grows by as much [mine]
PLAT_DROP = float(OPT.get("plat-drop", 12)) * MM
_drop = lambda y: PLAT_DROP * float(ss(-0.030, 0.030, y))     # noqa: E731
ZI_CTRL = tuple((y, z - _drop(y)) for y, z in ZI_CTRL)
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
# the toe box over the lowered insole, and lower again toward the tip: an almond toe, not a round box (Harlequin's .069-.063
# over a 28 mm platform) [mine]
ZT_CTRL = tuple((y, z - (_drop(y) + 0.009 * float(ss(0.040, 0.120, y)) if y > -0.03 else 0.0)) for y, z in ZT_CTRL)
# narrower toward the toe: the almond's sides [mine]
A_CTRL = tuple((y, a - 0.013 * float(ss(0.015, 0.090, y))) for y, a in A_CTRL)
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
TOE_ADD = float(OPT.get("toe", 12)) * MM
_K = (Y_TIP + TOE_ADD - TOE_FROM) / (Y_TIP - TOE_FROM)


def fore(table):
    return tuple((y if y <= TOE_FROM else TOE_FROM + (y - TOE_FROM) * _K, *rest) for y, *rest in table)


ZB_CTRL, ZI_CTRL, XC_CTRL, A_CTRL, ZT_CTRL, TOPLINE_PTS = (fore(t) for t in (ZB_CTRL, ZI_CTRL, XC_CTRL, A_CTRL, ZT_CTRL, TOPLINE_PTS))
Y_TC = TOE_FROM + (0.072 - TOE_FROM) * _K
Y_TIP = Y_TIP + TOE_ADD
TOPLINE = ml.pchip(TOPLINE_PTS)
SHAFT_MM = float(OPT.get("shaft", 3.0))  # the shell off the leg, mm (Harlequin 5.5; a close knee boot after Checkmate, the source)                  # the shoe's shell off the leg, mm (the rough test's) [mine]
SHOE = dict(
    REGIONS=REGIONS, ZI_CTRL=ZI_CTRL, ZB_CTRL=ZB_CTRL, XC_CTRL=XC_CTRL, A_CTRL=A_CTRL, ZT_CTRL=ZT_CTRL,
    Y_FOOT_BACK=Y_BACK, Y_HC=-0.096, Y_TC=Y_TC, Y_TIP=Y_TIP, PT=0.70, PT_H=0.55, NT=2.4, HW=4 * MM, HB=7 * MM,
    K_FILLET=0.020, FILLET_FADE=0.030, SHAFT_OFF=lambda z: (SHAFT_MM + 2.0 * float(ss(BOOT_TOP - 0.035, BOOT_TOP - 0.005, z))) * MM, Z_TUBE=0.165, SHAFT_Z0=0.145, SHAFT_N=int(round((BOOT_TOP + 0.02 - 0.145) / 0.005)) + 1, TUBE_LOW=0.100,   # the leg read up past the rim (Harlequin: 24, to its ankle)
   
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


# The user, 2026-12-14: "slim the calf" (the boot 126 x 136 mm at z .40 against Checkmate's 116 x 121): Harlequin's pumped
# calf's bulge kept at 30%, and the leg under the boot slimmed 6% at the calf (hidden: the stocking and boot are the leg here,
# the body's shins and knees masked) [mine]
CALF_BULGE = float(OPT.get("calf-bulge", 0.3))
CALF_SLIM = float(OPT.get("calf-slim", 0.06))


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
        r2 = (r * (1 - .07 * k * g(z, .20, .08) - CALF_SLIM * g(z, .37, .07))
              + CALF_BULGE * (k * .0085 * g(z, .385, .050) * back * heads + k * .0030 * g(z, .385, .055) * side))
        P[m, 0] = cx + sign * r2 * np.cos(a)
        P[m, 1] = cy + r2 * np.sin(a)
        P[m, 2] = z + .085 * k * (1 - ss(.16, .46, z))
    return P


# The body's shins and knees as a skin piece (meshlib.skin_piece: the body's UVs, its outer edges whole), reshaped by
# `pump`, on the knee 80% and ankle 20% below z .25 blending to the body's own weights by .40, as the shoe is weighted.
# As the rough test built it (1.0.0.1, the user: "Lower leg looks great").
LEG_REGIONS = (36, 15)          # shins, knees: the regions the shoes mask over the leg
LEG_OBJ, LEG_P0, LEG_P, LEG_INFO = ml.skin_piece(
    body, "SE_Leg_Form", LEG_REGIONS, weight, reshape=pump, collection=COLL, codes=CODE,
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
# The knee boot's shaft runs past the shins and knees (the leg piece's regions) onto the back of the thigh above the knee's
# crease: the shaft is built round the whole reshaped body's left leg there, or it passes inside the thigh's back (the first
# build: 7.6 mm inside the stocking at z .45-.48, measured with --where)
_FPD = sl.tilt([Vector(tuple(p)) for p in pump(BV)], -TILT, TILT_AT)
body.data.calc_loop_triangles()
_LT_BODY = [tuple(t.vertices) for t in body.data.loop_triangles
            if all(_FPD[i].x > 0.02 and 0.14 < _FPD[i].z < LEG_TOP for i in t.vertices)]
LEG_TREE = BVHTree.FromPolygons(_FPD, _LT_BODY, all_triangles=True)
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

# The shaft as stiff patent bridges the leg's small hollows (garment review, 2026-12-06, fault 4: "the upper follows the
# Achilles hollows and the ankle bone like a sock"; the user: "go ahead with your picks", fix the boot back). Measured on
# 1.0.0.16's upper: round each slice the hollows are under 1 mm at the back, so the sock look is up the leg: the dip above
# the heel cup and the hollows round the ankle bone. A straight line from the heel to the collar would lift the back
# 11-20 mm and the instep 30-60 (a stovepipe), and a real ankle boot does narrow from the heel cup to the ankle. So the
# shell is smoothed on its own mesh, lift only: each vertex may move out along its normal toward its neighbours' average,
# never in (the welt envelope's rule, on the surface instead of a ring). SHAFT_PASSES sets how wide a hollow it bridges.
# The lift is capped at SHAFT_CAP, starts above the heel cup (SHAFT_Z) and leaves the instep (faces turned to the front,
# SHAFT_FRONT on the normal's y) alone. The collar's rows move with the shaft's top row, so the roll and facing keep
# their shape and thickness. A first try smoothed the radius round the spine in polar coordinates: the spine sits near
# the front, so every oval section read as hollow at its sides (4 mm lifted there, none at the back). Numbers are [mine].
# 60 passes, a 4 mm cap from z .115 left the ankle bone's bump and the hollow above it (the reviewer on 1.0.0.19's first
# renders); 150 passes, 7 mm from z .09 lift round the bump (outer 4-7 mm at z .09-.18, back 4.6) and cross nothing.
SHAFT_PASSES, SHAFT_CAP, SHAFT_Z, SHAFT_FRONT = 150, 7 * MM, (0.09, 0.115), (0.35, 0.65)
SHAFT_PASSES = int(OPT.get("shaft-passes", SHAFT_PASSES))                    # to compare settings without editing
SHAFT_CAP = float(OPT.get("shaft-cap", SHAFT_CAP / MM)) * MM
SHAFT_Z = tuple(float(x) for x in OPT["shaft-z"].split(",")) if "shaft-z" in OPT else SHAFT_Z
xs_, ys_ = spine
_cols = len(rows[0])
_a_top = 1 + len(sl.ROLL)                                        # rows before it: the facing and the roll
_nb = [set() for _ in uv]
for f in uf:
    for k_ in range(len(f)):
        _nb[f[k_]].add(f[k_ - 1])
        _nb[f[k_ - 1]].add(f[k_])
_P0 = np.array([tuple(v) for v in uv])
_Nv = np.zeros_like(_P0)
for f in uf:
    c_ = _P0[list(f)]
    nf = np.cross(c_[1] - c_[0], c_[2] - c_[0]) + (np.cross(c_[2] - c_[0], c_[3] - c_[0]) if len(f) == 4 else 0)
    _Nv[list(f)] += nf
_Nv /= np.maximum(np.linalg.norm(_Nv, axis=1, keepdims=True), 1e-12)
_shell = np.zeros(len(uv), bool)
_shell[_a_top * _cols:len(uv) - 1] = True                       # the outer shell from the collar line down (no apex)
_rad = _P0[:, :2] - np.array([xs_, ys_])
if float(np.mean(np.sum(_Nv[_shell, :2] * _rad[_shell], 1))) < 0:
    _Nv = -_Nv                                                   # outward
_w = (ss(SHAFT_Z[0], SHAFT_Z[1], _P0[:, 2]) * (1 - ss(SHAFT_FRONT[0], SHAFT_FRONT[1], _Nv[:, 1]))) * _shell
_nbs = [np.array([j for j in _nb[i] if _shell[j]], np.int64) for i in range(len(uv))]
_h = np.zeros(len(uv))
for _ in range(SHAFT_PASSES):
    P_ = _P0 + _Nv * _h[:, None]
    avg = np.array([P_[nb].mean(0) if len(nb) else P_[i] for i, nb in enumerate(_nbs)])
    want = np.sum((avg - _P0) * _Nv, 1)
    _h = np.where(_shell, np.clip(np.maximum(_h, want), 0, SHAFT_CAP), 0)
_h *= _w
_top = _P0[_a_top * _cols:(_a_top + 1) * _cols]
for a_ in range(_a_top):                                         # the collar's rows ride on the top row's lift
    for j_ in range(_cols):
        i_ = a_ * _cols + j_
        t_ = _a_top * _cols + j_
        _h[i_] = _h[t_]
        _Nv[i_] = _Nv[t_]
for i_, v in enumerate(uv):
    if _h[i_] > 1e-7:
        v += Vector(tuple(_Nv[i_] * _h[i_]))
_ang = np.degrees(np.arctan2(_rad[:, 1], _rad[:, 0])) % 360      # round the spine: 90 front, 270 back, 0 her left's outside
_rep = {}
for nm_, lo_, hi_ in (("back", 240, 300), ("outer", 330, 30), ("inner", 150, 210)):
    sec = (_ang >= lo_) & (_ang < hi_) if lo_ < hi_ else (_ang >= lo_) | (_ang < hi_)
    sec &= _shell & (_P0[:, 0] > 0)
    _rep[nm_] = [(round(z0, 2), round(float(_h[sec & (_P0[:, 2] >= z0) & (_P0[:, 2] < z0 + 0.03)].max(initial=0)) / MM, 1))
                 for z0 in (0.06, 0.09, 0.12, 0.15, 0.18, 0.21, 0.24)]
_mv = _h[_h > 1e-6]
print("OUT shaft bridged: vertices moved", len(_mv), "lift mm p50 %.2f p95 %.2f max %.2f" % (
    np.median(_mv) / MM, np.percentile(_mv, 95) / MM, _mv.max() / MM) if len(_mv) else "none", "| most by sector and height:", _rep)
upper = ml.Part()
upper.add(uv, uf, ut)
xs_, ys_ = spine
print(f"OUT upper: {len(uv)} vertices, {len(uf)} faces; rim at z {max(v.z for v in uv):.4f}")

# =============================================================================== the platform sole
SOLE_OUT, SOLE_INNER = 1.5 * MM, 1.5 * MM   # the platform's edge past the upper (shoe8.png: 3-4 mm at the toe) [mine]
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


def envelope(row, harmonics=8, passes=60):
    """A row's own smooth line round the leg that clears it everywhere: smoothed to `harmonics` waves round, lifted to the
    row wherever it dips under, smoothed again; it touches the facets' corners and bridges their flats."""
    def lowpass(v):
        F = np.fft.rfft(v)
        F[harmonics + 1:] = 0
        return np.fft.irfft(F, len(v))
    s = lowpass(row)
    for _ in range(passes):
        s = lowpass(np.maximum(s, row))
    return s + max(float((row - s).max()), 0.0)


_MID = {}


def mid(z):
    """The middle of the shaft's section at height z (the foot's spine sits near the front of the calf: rays from it graze
    the shaft's inner back, where a 25 mm strap folded on itself, 208 crossings)."""
    key = round(z, 4)
    if key not in _MID:
        pts = [v for v in uv if abs(v.z - z) < 0.004 and v.x > 0]
        _MID[key] = (sum(v.x for v in pts) / len(pts), sum(v.y for v in pts) / len(pts))
    return _MID[key]


def wall(z, d, across, ks):
    """The upper's outer wall on rays in toward the section's middle at height z, direction d (horizontal, unit), at the
    offsets ks along `across`."""
    out = []
    mx, my = mid(STRAP_Z)
    for k in ks:
        o = Vector((mx, my, z)) + across * k
        hit = up_tree.ray_cast(o + d * 0.20, -d, 0.25)[0]
        assert hit is not None, f"no upper at z {z:.3f}"
        out.append(hit)
    return out


# The strap (garment review, 2026-12-06: through 1.0.0.15 an endless ring with a frame laid on it: no prong, tip or keeper,
# nothing holding it to the shaft, and the boot could not open past it). Now a strap as made, 12 mm wide and 1.5 thick: its
# start sewn under the buckle's back bar on the outer side; round the back of the ankle through a carrier sewn to the shaft;
# round the inner side over the zip and the front; in under the buckle's front bar, up through the frame over the prong's
# hinge, the prong through it resting on the front bar; on over its own start to a rounded tip, through a keeper.
# Unbuckled it comes off the zip [source: a strap and buckle just under the rim; sizes and construction mine].
STRAP_W, STRAP_T, STRAP_Z, STRAP_OFF = 25 * MM, 1.5 * MM, SOLE + 0.3895, 0.3 * MM   # [pack: 37.1-40.8; pieces.json 25 mm]
BK_L, BK_W, BK_B, BK_H = 36 * MM, 36 * MM, 4.0 * MM, 2.5 * MM          # the frame: along the strap, across, bar, thickness
FRAME_Z0 = STRAP_OFF + STRAP_T + 0.2 * MM                              # the frame's underside over the upper: on the strap's start
OVER_BAR = FRAME_Z0 + BK_H + 0.2 * MM                                   # the tongue's underside where it passes over the back bar
LAYER2 = STRAP_OFF + STRAP_T + 0.2 * MM                                 # the tip's underside, over the strap's start
BKS = BK_L / (15 * MM)          # Harlequin's 15 mm buckle to ours: its strap's lengths round the buckle scale with it
S_START, S_TIP, TIP_ROUND = -6 * MM * BKS, -34 * MM * BKS, 9 * MM   # a 25 mm strap's round tip: scaled to 12 mm its last faces folded (4 crossings)                  # along the shaft from the buckle's middle, + toward the front
KEEPER_AT, KEEPER_L, LOOP_T, LOOP_EASE = -15 * MM * BKS, 5 * MM * BKS, 1.0 * MM, 0.5 * MM
CARRIER_L = 6 * MM * BKS
ks = np.linspace(-STRAP_W / 2, STRAP_W / 2, 5)
UP = Vector((0, 0, 1))
RING_M = 720
_ring_d = [Vector((math.cos(math.tau * i / RING_M), math.sin(math.tau * i / RING_M), 0.0)) for i in range(RING_M)]
_ring_c = [wall(STRAP_Z, d, UP, [0.0])[0] for d in _ring_d]
# The strap is one smooth curve round the shaft, not the upper's faces at the ankle: through 1.0.0.16's first run it lay
# on them and read as a polygon from above (the fresh-eyes review, 2026-12-06). Each ray's point is moved out to the
# envelope of the shaft's section at the strap's middle line
_ring_r = np.array([math.hypot(c.x - mid(STRAP_Z)[0], c.y - mid(STRAP_Z)[1]) for c in _ring_c])
_ring_lift = envelope(_ring_r) - _ring_r
print(f"OUT strap line off the upper's faces: median {np.median(_ring_lift) / MM:.2f}, max {_ring_lift.max() / MM:.2f} mm")


def ring_lift(d):
    a = math.atan2(d.y, d.x) % math.tau
    return float(np.interp(a / math.tau * RING_M, np.arange(RING_M + 1), np.append(_ring_lift, _ring_lift[0])))


_ring_c = [c + d * float(_ring_lift[i]) for i, (c, d) in enumerate(zip(_ring_c, _ring_d))]
_ring_s = np.concatenate([[0.0], np.cumsum([(_ring_c[(i + 1) % RING_M] - _ring_c[i]).length for i in range(RING_M)])])
RING_C = float(_ring_s[-1])
i_bk = max(range(RING_M), key=lambda i: _ring_c[i].x)                  # the buckle: the outer side of the left boot, where the shaft is widest
i_back = min(range(RING_M), key=lambda i: _ring_c[i].y)                # the carrier: the back of the heel


def ring_at(sv):
    """The angle's direction at sv metres along the strap's line from the buckle's middle (+ toward the front)."""
    t = (float(_ring_s[i_bk]) + sv) % RING_C
    a = math.tau * float(np.interp(t, _ring_s, np.arange(RING_M + 1))) / RING_M
    return Vector((math.cos(a), math.sin(a), 0.0))


def surf(sv, bv):
    """The upper's outer face at sv along the strap and bv above its middle line, and the way out there: square to the
    face along the strap (the rays from the shaft's middle line meet the outer side's face at a slant, so they won't do)."""
    d = ring_at(sv)
    w_ = lambda dd: wall(STRAP_Z, dd, UP, [bv])[0] + dd * ring_lift(dd)   # noqa: E731
    c = w_(d)
    t = w_(ring_at(sv + 0.5 * MM)) - w_(ring_at(sv - 0.5 * MM))
    n = t.cross(UP)
    n.z = 0.0
    n.normalize()
    return c, (n if n.dot(d) > 0 else -n)


def tongue_h(st):
    """The strap's underside over the upper where its tongue end runs, at st along the buckle (m)."""
    if st >= 4.5 * MM * BKS:
        return STRAP_OFF
    if st >= -BK_L / 2 + BK_B:
        return STRAP_OFF + (OVER_BAR - STRAP_OFF) * float(ss(4.5 * MM * BKS, -BK_L / 2 + BK_B, st))
    if st >= -BK_L / 2 - 0.5 * MM:
        return OVER_BAR
    return LAYER2 + (OVER_BAR - LAYER2) * float(ss(-11 * MM * BKS, -BK_L / 2 - 0.5 * MM, st))


_U = RING_C - (-S_START) + (-S_TIP)                                    # the strap's length, start to tip
# 1 mm stations where the strap bends over the buckle, the keeper and the tongue (its first 40 and last 45 mm), 3 mm
# round the shaft between (1 mm all along gave 12,160 triangles for the two straps with their undersides) [mine]
_us = sorted(set(np.round(np.concatenate([np.arange(0.0, 40 * MM * BKS, 1.0 * MM), np.arange(40 * MM * BKS, _U - 45 * MM * BKS, 3.0 * MM),
                                          np.arange(_U - 45 * MM * BKS, _U, 1.0 * MM), np.linspace(_U - TIP_ROUND, _U, 17), [_U]]), 7)))
st_top, st_bot = [], []
for u in _us:
    sv = S_START - u                                                     # the strap runs backward from its start
    tongue = u > RING_C - 30 * MM * BKS
    st = sv + RING_C if tongue else sv
    h = tongue_h(st) if tongue else STRAP_OFF
    wk = 1.0 if u < _U - TIP_ROUND else max(0.22, math.sqrt(max(0.0, 1 - ((u - (_U - TIP_ROUND)) / TIP_ROUND) ** 2)))
    rt, rb = [], []
    for k, kv in enumerate(ks):
        c, d = surf(st if tongue else sv, kv * wk)
        rb.append(c + d * h)
        rt.append(c + d * (h + STRAP_T - (0.35 * MM if k in (0, 4) else 0.0)))
    st_top.append(rt)
    st_bot.append(rb)
strap = ob.slab(st_top, st_bot, REGIONS["strap"], REGIONS["strap"])
strap.extend(ob.slab(st_bot, st_top, REGIONS["strap"], REGIONS["strap"], walls=""))     # its underside


def loop_band(sv, length, inner_h, b_half, tag, ends_h=0.1 * MM):
    """A keeper or carrier: a band LOOP_T thick lapped over the strap (its inner face at inner_h over the upper, b_half to
    each side of the strap's middle), its two sides running down to the upper (ends_h off it) across the strap's edges."""
    path = [(-b_half - LOOP_T, ends_h), (-b_half - LOOP_T, inner_h + LOOP_T), (b_half + LOOP_T, inner_h + LOOP_T),
            (b_half + LOOP_T, ends_h)]
    path_in = [(-b_half, ends_h), (-b_half, inner_h), (b_half, inner_h), (b_half, ends_h)]
    # finer rows across the top, so the band follows the shaft's curve
    def fine(pp):
        out = [pp[0]]
        for (b0, h0), (b1, h1) in zip(pp, pp[1:]):
            n = 6 if abs(b1 - b0) > 1 * MM else 2
            out += [(b0 + (b1 - b0) * t, h0 + (h1 - h0) * t) for t in np.linspace(0, 1, n + 1)[1:]]
        return out
    po, pi = fine(path), fine(path_in)
    top, bot = [], []
    for (bo, ho), (bi, hi) in zip(po, pi):
        rt, rb = [], []
        for x in np.linspace(sv - length / 2, sv + length / 2, 4):
            c, d = surf(x, bo)
            rt.append(c + d * ho)
            c, d = surf(x, bi)
            rb.append(c + d * hi)
        top.append(rt)
        bot.append(rb)
    part = ob.slab(top, bot, tag, tag)
    part.extend(ob.slab(bot, top, tag, tag, walls=""))
    return part


strap.extend(loop_band(KEEPER_AT, KEEPER_L, LAYER2 + STRAP_T + 0.2 * MM, STRAP_W / 2 + LOOP_EASE, REGIONS["keeper"]))
s_back = -((float(_ring_s[i_bk]) - float(_ring_s[i_back])) % RING_C)    # the back of the heel, going backward from the buckle
strap.extend(loop_band(s_back, CARRIER_L, STRAP_OFF + STRAP_T + 0.5 * MM, STRAP_W / 2 + LOOP_EASE + 0.5 * MM, REGIONS["keeper"]))   # eased: over the calf's back the 25 mm strap crossed it (8 faces)
strap_tree, _ = ml.tree_any(strap.verts, strap.faces)

# The buckle: a frame without a middle bar, 15 x 17 mm, on the strap's start, and its prong: a rod hinged on the back bar
# under the tongue, coming up through it and lying on toward the front bar [mine]
C0, N0 = surf(0.0, 0.0)
T0 = (surf(1 * MM, 0.0)[0] - surf(-1 * MM, 0.0)[0]).normalized()
N0 = (N0 - T0 * N0.dot(T0)).normalized()
B0 = T0.cross(N0).normalized()
B0 = B0 if B0.z > 0 else -B0


def buckle_frame(lift):
    """The frame curved to the shaft, as a shoe buckle is: each corner on the upper's face along the strap's line."""
    A_ = [-BK_L / 2, -BK_L / 2 + BK_B, -2.65 * MM * BKS, 0.0, 2.65 * MM * BKS, BK_L / 2 - BK_B, BK_L / 2]
    W_ = [-BK_W / 2, -BK_W / 2 + BK_B, 0.0, BK_W / 2 - BK_B, BK_W / 2]
    na, nc = len(A_) - 1, 4
    solid = lambda ia, ic: 0 <= ia < na and 0 <= ic < nc and not (0 < ia < na - 1 and ic in (1, 2))     # noqa: E731
    idx, V, F = {}, [], []
    T, B = T0, B0

    def node(ia, ic, lv):
        if (ia, ic, lv) not in idx:
            idx[ia, ic, lv] = len(V)
            c, d = surf(A_[ia], W_[ic])
            V.append(c + d * (FRAME_Z0 + lift + lv * BK_H))
        return idx[ia, ic, lv]
    for ia in range(na):
        for ic in range(nc):
            if not solid(ia, ic):
                continue
            N = surf(A_[ia], W_[ic])[1]
            F.append(ml.orient(V, [node(ia, ic, 1), node(ia + 1, ic, 1), node(ia + 1, ic + 1, 1), node(ia, ic + 1, 1)], N))
            F.append(ml.orient(V, [node(ia, ic, 0), node(ia + 1, ic, 0), node(ia + 1, ic + 1, 0), node(ia, ic + 1, 0)], -N))
            for (da, dc), e0, e1, out in (((-1, 0), (ia, ic), (ia, ic + 1), -T), ((1, 0), (ia + 1, ic), (ia + 1, ic + 1), T),
                                          ((0, -1), (ia, ic), (ia + 1, ic), -B), ((0, 1), (ia, ic + 1), (ia + 1, ic + 1), B)):
                if not solid(ia + da, ic + dc):
                    F.append(ml.orient(V, [node(*e0, 0), node(*e1, 0), node(*e1, 1), node(*e0, 1)], out))
    return V, F


PRONG_R = 1.2 * MM


def prong(lift):
    """From where it comes up out of the tongue (1.5 mm behind the buckle's middle) to its tip on the front bar."""
    sts = []
    for t in np.linspace(0.0, 1.0, 7):
        x = -1.5 * MM * BKS + (BK_L / 2 - BK_B / 2 + 1.5 * MM * BKS) * t
        c, d = surf(x, 0.0)
        slope = abs(tongue_h(x + 0.1 * MM) - tongue_h(x - 0.1 * MM)) / (0.2 * MM)
        clear = tongue_h(x) + STRAP_T + (PRONG_R + 0.15 * MM) * math.sqrt(1 + slope * slope)
        h0 = tongue_h(-1.5 * MM * BKS) + STRAP_T + (PRONG_R + 0.15 * MM) * 1.2
        h1 = FRAME_Z0 + lift + BK_H + PRONG_R + 0.05 * MM
        sts.append(c + d * max(h0 + (h1 - h0) * t, clear))
    st_ = []
    for i, c in enumerate(sts):
        along = (sts[min(i + 1, 6)] - sts[max(i - 1, 0)]).normalized()
        out = (C0 - C0 + N0 - along * N0.dot(along)).normalized()
        st_.append(dict(c=c, out=out, side=along.cross(out), along=along))
    return ml.tube(st_, PRONG_R, 8, tip=0.15)


bk_lift = 0.0
for _ in range(40):
    BV_, BF_ = buckle_frame(bk_lift)
    PV_, PF_ = prong(bk_lift)
    t_, _ = ml.tree_any(BV_, BF_)
    tp_, _ = ml.tree_any(PV_, PF_)
    _hits = {n: len(x.overlap(tr)) for n, x in (("frame", t_), ("prong", tp_)) for tr in (strap_tree, up_tree) if x.overlap(tr)}
    if not _hits:
        break
    print("OUT buckle lift", round(bk_lift / MM, 1), _hits)
    bk_lift += 0.1 * MM
buckle = ml.Part()
buckle.add(BV_, BF_, [REGIONS["buckle"]] * len(BF_))
buckle.add(PV_, PF_, [REGIONS["buckle"]] * len(PF_))
_own = ml.crossings({"s": (strap.verts, [t for f in strap.faces for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])])})[0]
_stt = [t for f in strap.faces for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])]
_st_tree = BVHTree.FromPolygons(strap.verts, _stt, all_triangles=True)
_sc = [tuple(round(c, 3) for c in sum((strap.verts[k] for k in _stt[i]), Vector()) / 3) for i, j in _st_tree.overlap(_st_tree)
       if not set(_stt[i]) & set(_stt[j])]
print("OUT strap self crossings at (left):", sorted({c for c in _sc if c[0] > 0})[:30])
print(f"OUT strap: {(_U) / MM:.0f} mm long (the shaft {RING_C / MM:.0f} round), z {STRAP_Z:.3f}; the buckle at ({C0.x:.4f}, {C0.y:.4f}, "
      f"{C0.z:.4f}), lifted {bk_lift / MM:.1f} mm more to clear; the carrier {-s_back / MM:.0f} mm behind it; strap self crossings {_own}")

# The zip: a tape 6 mm wide, down the inner side from under the rim to over the welt, passing under the strap's place
# (cut there), and a pull tab at its top [source: a zip line on the inner side; sizes mine]. Since 1.0.0.19 (garment
# review fault 3: "a raised strip, not set into a slit"; the user: "go ahead with your picks", paint it) it lies almost
# flush, 0.35 mm thick and 0.3 mm off the upper, and its maps draw the two leather edges meeting over the teeth (tools/texture_harlequin_boots.py).
ZIP_W, ZIP_H, ZIP_TOP, ZIP_LOW = 6 * MM, 0.35 * MM, STRAP_Z - STRAP_W / 2 - 0.020, 0.094   # to 20 mm under the strap [pieces.json]
d_in = Vector((-1.0, 0.0, 0.0))
zip_part = ml.Part()


def tape(z0, z1, half, height, off=0.3 * MM):        # at 0.2 mm the wall, bulging between the 3 rays, crossed it (5 pairs)
    zs = np.linspace(z0, z1, max(2, int(round(abs(z1 - z0) / 0.002)) + 1))
    kk = np.linspace(-half, half, 3)
    t_, b_ = [], []
    for z in zs:
        hits = wall(float(z), d_in, Vector((0, 1, 0)), kk)
        b_.append([h + d_in * off for h in hits])
        t_.append([h + d_in * (off + height * (0.6 if k in (0, 2) else 1.0)) for k, h in enumerate(hits)])
    return ob.slab(t_, b_, REGIONS["zip"], REGIONS["zip"])


# The tape at 0.35 mm still read as laid on (the reviewer: teeth proud, no leather lapping it, a fin edge-on), so since
# then the chain is no mesh at all: its centre line goes to ZIP_FILE and tools/texture_harlequin_boots.py paints the
# teeth, the groove, the leather edges and the bottom stop into the upper. Only the pull is built.
zip_part.extend(tape(ZIP_TOP, ZIP_TOP - 0.009, 2.2 * MM, 1.5 * MM, off=0.35 * MM))   # the pull, at the chain's top
ZIP_FILE = ROOT / "reference/game/workbench/build-harlequin/boots-zip.json"
_zc = []
for z in np.arange(ZIP_LOW, ZIP_TOP + 1e-6, 0.0005):
    c_, a_, b_ = wall(float(z), d_in, Vector((0, 1, 0)), [0.0, -1 * MM, 1 * MM])
    _zc.append((c_, b_ - a_))
_zp = sl.tilt([c for c, _ in _zc], TILT, TILT_AT)                  # in the item's frame, as the upper is tilted below
_ze = sl.tilt([c + a for c, a in _zc], TILT, TILT_AT)
ZIP_FILE.parent.mkdir(parents=True, exist_ok=True)
ZIP_FILE.write_text(json.dumps(dict(note="her left boot's zip centre line (x > 0); mirror x for her right", low=ZIP_LOW, top=ZIP_TOP,
                                    centre=[[round(float(c), 6) for c in p] for p in _zp],
                                    across=[[round(float(c), 6) for c in (e - p).normalized()] for p, e in zip(_zp, _ze)])),
                    encoding="utf-8")
print(f"OUT zip from z {ZIP_TOP:.3f} to {ZIP_LOW:.3f}: {len(_zp)} centre points to {ZIP_FILE.name}; mesh: the pull only")

# =============================================================================== the stockings (the true frame, not the drawn one)
# The form: the body's left leg with the reshaped calf (pump moves nothing above z .50), feet left out.
FP = pump(BV)
body.data.calc_loop_triangles()
FORM_T = [tuple(t.vertices) for t in body.data.loop_triangles
          if all(BV[i][0] > 0.004 and BV[i][2] < 0.97 and abs(CODE[i] - 150) > 2 for i in t.vertices)]
FORM = BVHTree.FromPolygons([tuple(p) for p in FP], FORM_T, all_triangles=True)
FORM_FILE = ROOT / "reference/game/workbench/build-santa-enchantress/boots-form.npz"      # the reshaped body, for the skin script
FORM_FILE.parent.mkdir(parents=True, exist_ok=True)
np.savez_compressed(FORM_FILE, P=FP, calf=K)
ST_OFF, BAND_OUT, ST_LOW, ST_COLS, ST_STEP = 2.0 * MM, 0.8 * MM, BOOT_TOP - 0.030, 48, 0.0078      # starts 30 mm inside the boot [pieces.json: 15 mm; mine, for the knee's bend]
# The welt grips (garment review, 2026-12-06: through 1.0.0.15 the band's rim stood 1.6-6.5 mm off the thigh, open, a stiff
# flared cuff with a hairline edge). It is a doubled knit WELT_T thick: its inner face WELT_IN off the raw form (not the
# smoothed tube, which stands up to 2.4 mm over the thigh's facets), its top a half round, the fold, turned down inside for
# WELT_DOWN. The band's outer face eases from 0.8 mm proud of the stocking at its foot to the welt's at the top [mine].
WELT_T, WELT_IN, WELT_DOWN = 1.8 * MM, 0.4 * MM, 0.006
Z_ROLL = STOCKING_TOP - WELT_T / 2
# each row: (z, kind, value): "tube" Rs + value; "band" eased from the tube's band to the welt's outer face; "roll" the fold at
# angle value (0 outside, pi inside); "inner" the welt's inner face
# inside the boot the hose lies closer (0.8 mm), so the boot's rim and its facing, 3.5 mm off the leg, clear it [mine]
ST_IN = 0.8 * MM
st_spec = [(float(z), "tube", ST_IN + (ST_OFF - ST_IN) * float(ss(BOOT_TOP + 0.003, BOOT_TOP + 0.016, float(z))))
           for z in np.linspace(ST_LOW, BAND_Z0, int(round((BAND_Z0 - ST_LOW) / ST_STEP)) + 1)]
st_spec += [(float(z), "band", 0.0) for z in np.linspace(BAND_Z0 + 0.0015, Z_ROLL - 0.0025, 7)]
st_spec += [(Z_ROLL + WELT_T / 2 * math.sin(t), "roll", t) for t in np.linspace(0.0, math.pi, 7)]
st_spec += [(Z_ROLL - 0.002, "inner", 0.0), (Z_ROLL - WELT_DOWN, "inner", 0.0)]
st_z = [s[0] for s in st_spec]
n_band0 = int(round((BAND_Z0 - ST_LOW) / ST_STEP))                    # the first band row's index - 1
n_mono = next(i for i in range(1, len(st_z)) if st_z[i] <= st_z[i - 1])   # rows up to the fold's crown rise; after it they turn down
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
R_RAY = R.copy()                                                      # the rays alone, for the welt's gripping face
# The rays pass between the form's vertices: where a vertex stands further out than the rays round it found (a ridge of
# the knee, the thigh's facets), the four rings and columns round it are raised to it, or the skin shows through as slivers.
_zs, _n = np.array(st_z[:n_mono]), 0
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
for r in range(len(_zs), len(st_z)):                                  # the rows past the crown (their heights turn back): the rising rows' form, raised as they are
    R[r] = np.maximum(R[r], [np.interp(st_z[r], _zs, R[:len(_zs), j]) for j in range(ST_COLS)])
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
# The welt's own face (garment review, 2026-12-06): an elastic band round the thigh is one smooth curve. Through 1.0.0.16's
# first run it was the raw form lightly bridged, so it copied the thigh's two dozen flat faces and its top read as a polygon
# from above (the fresh-eyes review). Now each welt row is its envelope: on the corners, over the flats
Rw = R.copy()
for r in range(n_band0 - 6, len(st_z)):
    Rw[r] = envelope(R[r], harmonics=16)
_w = (Rw - R_RAY)[n_mono - 1] / MM
print(f"OUT welt's own curve off the thigh's rays at the crown: median {np.median(_w):.2f} max {_w.max():.2f} mm")
R_IN = R_RAY.copy()
for r in range(n_band0 - 6, len(st_z)):
    R_IN[r] = Rw[r]
_d = (Rs[n_mono - 1] - Rw[n_mono - 1]) / MM
print(f"OUT the tube's smooth face over the welt's at the top: median {np.median(_d):.2f} max {_d.max():.2f} mm")
_z_band0, _z_band1 = st_spec[n_band0 + 1][0], Z_ROLL
# The drawn thigh (the body the game shows above the knee) must not come through the welt's inner face: where it does, that
# column of the welt is lifted 0.2 mm at a time until it clears [mine]. Both thighs: the right stocking is this one
# mirrored (ml.pair), and the body is not quite symmetric (30 crossings on her right only, 2026-12-06)
_drawn_t = [tuple(t.vertices) for t in body.data.loop_triangles
            if all(abs(BV[i][0]) > 0.004 and 0.70 < BV[i][2] < 0.90 and min(abs(CODE[i] - c) for c in (150, 36, 15)) > 2 for i in t.vertices)]
_drawn_tree = BVHTree.FromPolygons([tuple(p) for p in BV], _drawn_t, all_triangles=True)
LIFT = np.zeros(ST_COLS)


def stocking_rows(lift):
    rad = np.zeros_like(R)
    for r, (z, kind, val) in enumerate(st_spec):
        inner = R_IN[r] + WELT_IN + lift
        outer = np.maximum(Rw[r] + WELT_IN + lift, inner) + WELT_T
        if kind == "tube":
            rad[r] = Rs[r] + val
        elif kind == "band":
            f = float(ss(_z_band0, _z_band1, z))
            rad[r] = (1 - f) * (Rs[r] + ST_OFF + BAND_OUT) + f * outer
        elif kind == "roll":
            rad[r] = inner + (outer - inner) * (1 + math.cos(val)) / 2
        else:
            rad[r] = inner
    rows = [[Vector((cen[r][0] + math.cos(math.tau * j / ST_COLS) * rad[r, j],
                     cen[r][1] + math.sin(math.tau * j / ST_COLS) * rad[r, j], st_z[r])) for j in range(ST_COLS)]
            for r in range(len(st_z))]
    return rad, rows


for _it in range(40):
    RAD, st_rows = stocking_rows(LIFT)
    _r0 = n_band0 + 1
    _v = [p for row in st_rows[_r0:] for p in row]
    _f = [(r * ST_COLS + j, r * ST_COLS + (j + 1) % ST_COLS, (r + 1) * ST_COLS + (j + 1) % ST_COLS, (r + 1) * ST_COLS + j)
          for r in range(len(st_rows) - _r0 - 1) for j in range(ST_COLS)]
    _tris = [t for q in _f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]), (q[0], q[1], q[3]), (q[1], q[2], q[3]))]
    _hit = BVHTree.FromPolygons(_v, _tris, all_triangles=True).overlap(_drawn_tree)
    _hit += BVHTree.FromPolygons([Vector((-p.x, p.y, p.z)) for p in _v], _tris, all_triangles=True).overlap(_drawn_tree)
    cols = {_tris[i][k] % ST_COLS for i, _ in _hit for k in range(3)}
    if not cols:
        break
    for j in cols:
        LIFT[j] += 0.2 * MM
print(f"OUT welt lifted off the drawn thigh in {_it} passes: {np.count_nonzero(LIFT)} of {ST_COLS} columns, "
      f"at most {LIFT.max() / MM:.1f} mm; crossings left {len(_hit)}")
_top = st_rows[n_mono - 1]
_rim = st_rows[len(st_z) - 3]                                           # the fold's inner edge, against the drawn thigh
_rg = [(_drawn_tree.find_nearest(p)[3] or 0) / MM for p in _rim]
print("OUT welt fold's inner edge off the drawn thigh, by column from +x (her outer side) round:",
      [round(x, 1) for x in _rg[::3]], f"median {np.median(_rg):.2f} max {max(_rg):.2f}")
_gap = [ml.clearance([p], FORM)[0] for p in st_rows[-3]]               # the welt's inner face just under the fold, off the form
print(f"OUT welt: fold crown z {max(p.z for p in _top):.4f}; inner face off the form {min(_gap):.2f}..{max(_gap):.2f} mm "
      f"(median {np.median(_gap):.2f}); outer face at the fold {np.median((RAD[n_mono - 7] - R[n_mono - 7]) / MM):.2f} mm off the raw form")
stocking = ml.Part()
sv_, sf_, stg = [p for row in st_rows for p in row], [], []
_f0 = [0, 1, ST_COLS + 1, ST_COLS]
_c0 = sum((sv_[i] for i in _f0), Vector()) / 4
_flip = ml.newell(sv_, _f0).dot(Vector((_c0.x - cen[0][0], _c0.y - cen[0][1], 0))) < 0
for r in range(len(st_rows) - 1):
    for j in range(ST_COLS):
        j1 = (j + 1) % ST_COLS
        f = [r * ST_COLS + j, r * ST_COLS + j1, (r + 1) * ST_COLS + j1, (r + 1) * ST_COLS + j]
        if _flip:                                                     # one winding for the whole strip: past the fold it faces the leg
            f.reverse()
        sf_.append(tuple(f))
        stg.append(REGIONS["band"] if r >= n_band0 else REGIONS["stocking"])
stocking.add(sv_, sf_, stg)
_cl = ml.clearance([p for row in st_rows[:n_mono - 7] for p in row], FORM)
print(f"OUT stocking: {len(st_rows)} rings of {ST_COLS}, z {ST_LOW:.3f}..{STOCKING_TOP:.3f}; off the form {_cl[0]:.2f} mm at the least; "
      f"round the thigh at the band {sum((st_rows[n_band0 + 3][j] - st_rows[n_band0 + 3][j - 1]).length for j in range(ST_COLS)) * 100:.1f} cm, "
      f"the calf at z .385 {2 * math.pi * float(Rs[int(np.argmin(np.abs(np.array(st_z) - .385)))].mean()) * 100:.1f} cm, "
      f"the ankle {2 * math.pi * float(Rs[:12].mean(1).min()) * 100:.1f} cm")

ob.weld(strap)                                                        # slabs come with a vertex per face corner: one island a face at stage 5
ob.weld(zip_part)
# =============================================================================== objects and checks
PIECES = {"SE_BootUpper": (upper, None), "SE_BootSole": (sole, 50), "SE_BootStrap": (strap, 60), "SE_BootBuckle": (buckle, 40),
          "SE_BootZip": (zip_part, 50), "SE_Stocking": (stocking, 60)}
TRUE_FRAME = {"SE_Stocking"}
COLOURS = {"SE_BootUpper": (0.80, 0.60, 0.16), "SE_BootSole": (0.70, 0.52, 0.13), "SE_BootStrap": (0.86, 0.66, 0.20),
           "SE_BootBuckle": (0.95, 0.82, 0.40), "SE_BootZip": (0.60, 0.45, 0.12), "SE_Stocking": (0.30, 0.22, 0.50),
           "SE_Leg_Form": (0.87, 0.70, 0.60), "SE_ReviewBody": (0.78, 0.72, 0.68)}
SHARP_TAGS = {"SE_BootUpper": [(REGIONS["upper"], REGIONS["collar"])], "SE_Stocking": [(REGIONS["stocking"], REGIONS["band"])]}
tris = {}
for name, (part, sharp) in PIECES.items():
    if name not in TRUE_FRAME:
        part.verts = sl.tilt(part.verts, TILT, TILT_AT)     # back to the leg: the profile toe-up by 3 degrees
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp,
                                   provisional_uv="render" not in OPT, sharp_tags=SHARP_TAGS.get(name, ()))
LEG_OBJ.hide_render = True
# The knee boot's shaft over the stocking: shoelib's shaft, built for Harlequin's ankle, came 0-2 mm inside the stocking at
# z .29-.31 and at the back of the knee (measured with --where). Every vertex of the upper is moved out along the
# stocking's normal until UP_CLEAR off it, the moves smoothed over the mesh so the shaft stays smooth (lift only) [mine]
UP_CLEAR = 2.5 * MM
_uo = bpy.data.objects["SE_BootUpper"]
_sv, _sf = ml.world_mesh(bpy.data.objects["SE_Stocking"], triangles=True)
_st = BVHTree.FromPolygons(_sv, _sf, all_triangles=True)
_me = _uo.data
_UP = np.array([tuple(_uo.matrix_world @ v.co) for v in _me.vertices])
_nbr = [[] for _ in range(len(_UP))]
for e in _me.edges:
    a_, b_ = e.vertices
    _nbr[a_].append(b_)
    _nbr[b_].append(a_)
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
          if all(abs(BV[i][0]) > 0.004 and BV[i][2] < 0.90 and min(abs(CODE[i] - c) for c in (150, 36, 15)) > 2 for i in t.vertices)]
_dt = BVHTree.FromPolygons([tuple(p) for p in BV], _drawn, all_triangles=True)
skin_x = len(BVHTree.FromPolygons(*meshes["SE_Stocking"], all_triangles=True).overlap(_dt))
_sv, _sf = meshes["SE_Stocking"]
_zz = sorted(round(sum(_sv[k].z for k in _sf[i]) / 3, 2) for i, _ in BVHTree.FromPolygons(_sv, _sf, all_triangles=True).overlap(_dt))
print("OUT stocking x the drawn skin (thigh):", skin_x, {z: _zz.count(z) for z in sorted(set(_zz))})
st_t = BVHTree.FromPolygons(*meshes["SE_Stocking"], all_triangles=True)
gaps = dict(stocking_form_mm=round(_cl[0], 2),
            upper_stocking_mm=round(ml.clearance([v for v in meshes["SE_BootUpper"][0] if v.z > 0.20 and v.x > 0], st_t)[0], 2))
allz = [v.z for n in PIECES for v in meshes[n][0]]
_shoe = [v for n in ("SE_BootUpper", "SE_BootSole") for v in meshes[n][0] if v.x > 0]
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
    me_ = bpy.data.meshes.new("SE_ReviewBody")
    me_.from_pydata([tuple(p) for p in BV], [], keep)
    for p_ in me_.polygons:
        p_.use_smooth = True
    rb = bpy.data.objects.new("SE_ReviewBody", me_)
    scene.collection.objects.link(rb)
    rv.MM_PX = 0.62e-3
    rv.VIEWS = {"legs_front": ((0, 1, 0), (1100, 1600)), "legs_side": ((1, 0, 0), (800, 1600)), "legs_back": ((0, -1, 0), (1100, 1600)),
                "legs_threeq": ((0.75, 0.60, 0.15), (1100, 1600))}
    rv.review(OPT["render"], names + ["SE_ReviewBody"], COLOURS, centre=Vector((0.0, -0.02, 0.47)))
    bpy.data.objects.remove(rb)
    bpy.data.meshes.remove(me_)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)

if "--where" in ARGS:
    # the upper's inner face against the stocking, by height and side (left leg)
    uV, uF = meshes["SE_BootUpper"]
    sV, sF = meshes["SE_Stocking"]
    ut = BVHTree.FromPolygons(uV, uF, all_triangles=True)
    from collections import defaultdict
    worst = defaultdict(lambda: 9.0)
    for p in sV:
        if p.x < 0.02 or p.z > BOOT_TOP:
            continue
        q, n, _, d = ut.find_nearest(p)
        if q is None:
            continue
        s_ = (p - q).dot(n)
        key = (round(p.z, 2), "back" if p.y < -0.06 else ("front" if p.y > -0.03 else "side"))
        worst[key] = min(worst[key], s_ / MM if s_ < 0 else d / MM)
    print("OUT stocking to upper (mm; nearest, negative = outside the upper's face):",
          {k: round(v, 1) for k, v in sorted(worst.items()) if v < 3})

if "--where" in ARGS:
    # the upper's and the stocking's offset off the reshaped body at the back of the knee (left leg)
    for nm in ("SE_BootUpper", "SE_Stocking"):
        V_, F_ = meshes[nm]
        rows_ = {}
        for p in V_:
            if p.x < 0.02 or not (0.20 < p.z < 0.50):
                continue
            if "front" in OPT and p.y < -0.02:
                continue
            if "front" not in OPT and p.y > -0.06:
                continue
            q, n, _, d = FORM.find_nearest(p)
            s_ = (p - q).dot(n) / MM
            k_ = round(p.z, 2) if p.z > .38 else round(p.z, 1)
            rows_.setdefault(k_, []).append(s_)
        print("OUT", nm, "off the form at the back (min, median mm):", {k: (round(min(v), 1), round(float(np.median(v)), 1)) for k, v in sorted(rows_.items())})
