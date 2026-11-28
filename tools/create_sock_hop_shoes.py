"""Sock Hop Outfit: the shoes and socks, for HUM_F (camp shoes, projects/sock-hop-shoes). Stage 3.

The plan (agreed 2026-11-25, docs/validation.md "Sock Hop"): black patent Mary Jane heels over white lace-trimmed ankle socks,
the drawn 10 cm heel on a 2.8 cm platform (the user: "I would prefer we match the reference image as close as possible"), over
the reshaped lower leg the user picked ("Your "a" (light) example looks the most natural"); the shoe follows the shin 80% and
the foot 20%, tilted 3 degrees toe-up (the skill's references/footwear.md §1 and §4). The rough test's shoe (1.0.0.1-1.0.0.19,
tools/create_sock_hop_test.py) settled the fit; this is the real one.

Reference: the sheet's close-ups (sock-hop-turnaround.png, "Shoes" and "Socks") and temp/poodle/shoe8.png (the shoe close-up
at 0.2146 mm a pixel, scaled to a 25 cm shoe); the rough test's side profile (SHOE) was read off it. Glossy black patent upper,
round toe, one strap over the instep buckled on the outer side with a rectangular brass buckle, a platform sole and a chunky
block heel; a white sock with a ribbed fold-down cuff and a scalloped lace ruffle under it.

Method (shoelib, as the Y2K and Aerobics sneakers; references/modelling.md). The shoe's last is a signed field: the leg's
sections (the reshaped leg) as a tube, and a heeled foot box (a rounded box in each upright section, on the insole line
z_i(y)), in a smooth union. build_upper samples it in rings; the Mary Jane's opening is cut where z > TOPLINE(y), which rises
steeply ahead of the throat, so the throat comes out as a U over the dome of the vamp. A rolled edge and a facing turned in
run along the cut. The platform sole is swept round the upper's footprint (build_sole); the block heel takes the sole's
outline behind its breast and the sole's underside as its top. The sock is the same field set 2.5-3 mm inside, cut 12 mm
under the shoe's edge (hidden below). Left first; meshlib.pair mirrors.

Objects (collection SH_ShoesItem, material SH_Shoes, face attribute SH_Region), each holding both feet:
  SH_ShoeUpper   upper and its rolled edge and facing (90 upper, 91 edge, 92 facing)
  ...

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/create_sock_hop_shoes.py -- [--save]
The numbers marked [mine] are my choices, matched by eye to the references.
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
import shoelib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-shoes/review/stage3-shoes.json"))
MM = ml.MM
ss = ml.smoothstep_array
COLL, MAT, ATTR = "SH_ShoesItem", "SH_Shoes", "SH_Region"
REGIONS = dict(none=0, upper=90, collar=91, facing=92, edge=93, footbed=94, outsole=95, heel=96, toplift=97, strap=98,
               buckle=99, sock=100, cuff=101, lace=102, welt=103, keeper=104, sidewall=105)
K = .55                         # the calf strength the user picked (tools/create_sock_hop_test.py)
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
    K_FILLET=0.020, FILLET_FADE=0.030, SHAFT_OFF=lambda z: SHAFT_MM * MM, Z_TUBE=0.165, SHAFT_Z0=0.145, SHAFT_N=19, TUBE_LOW=0.100,
    COLLAR_BACK=0.215, COLLAR_FRONT=0.215, Z_SPINE_TOP=0.205, Z_ARC=0.150, COLLAR_PAD=0.0, TONGUE=0.0, FRONT_FULL=0.0,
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
LEG_OBJ, _, LEG_P, LEG_INFO = ml.skin_piece(
    body, "SH_Leg_Skin", LEG_REGIONS, weight, reshape=pump, collection=COLL, codes=CODE,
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

# =============================================================================== the shoe's upper
sl.configure(**SHOE)
shoe = sl.Solid(LEG_TREE)
uv, uf, ut, rows, spine, info_u = sl.build_upper(shoe)
print("OUT upper rings", info_u)
keep = [i for i, t in enumerate(ut) if t != REGIONS["collar"]]          # build_upper's own collar lies above the cut
uf, ut = [uf[i] for i in keep], [ut[i] for i in keep]


def g_open(p):
    """> 0 on the shoe, < 0 in the opening."""
    return TOPLINE(p.y) - p.z


uv, uf, ut, rim = sl.clip_field(uv, uf, ut, g_open)
RIM = sl.rim_loop(uv, uf, rim)
# a bound edge: a 1.3 mm bead over the cut, then a facing turned in 1.25 mm under the surface, down 8 mm [mine]
EDGE_PROFILE = ((0.35 * MM, 0.55 * MM), (0.15 * MM, 1.15 * MM), (-0.55 * MM, 1.35 * MM), (-1.10 * MM, 0.85 * MM),
                (-1.25 * MM, 0.0), (-1.25 * MM, -8.0 * MM))
EDGE_TAGS = [REGIONS["collar"]] * 4 + [REGIONS["facing"]] * 2
# the facing's lower edge stops 1.5 mm short of the shell where the waist turns in under it, and is 2 mm long at the
# least [mine]
uv, uf, ut, info_e = sl.rolled_edge(uv, uf, ut, RIM, g_open, EDGE_PROFILE, EDGE_TAGS, short_of=1.5 * MM, at_least=2.0 * MM)
print(f"OUT rolled edge: last row shortened at {info_e['shortened']} of {info_e['points']} points, to "
      f"{info_e['least_mm']:.1f} mm at the least")
upper = ml.Part()
upper.add(uv, uf, ut)
_rim = [uv[i] for i in RIM]
_thr = max(_rim, key=lambda v: v.y)
print(f"OUT upper: {len(uv)} vertices, {len(uf)} faces; rim of {len(RIM)} from y {min(v.y for v in _rim):.4f} to {_thr.y:.4f}, "
      f"throat at ({_thr.x:.4f}, {_thr.y:.4f}, {_thr.z:.4f})")

# =============================================================================== the platform sole
SOLE_OUT, SOLE_INNER = 2.5 * MM, 2.0 * MM   # the platform's edge past the upper (shoe8.png: 3-4 mm at the toe) [mine]
SOLE_BANDS = ["welt"] * 3 + ["sidewall"] * 6
# sl.platform_profile: a ledge, a rounded top edge, a wall that bulges a little, a groove at 38% of the height (shoe8.png's
# line round the platform) and a rounded bottom edge [mine]
sole, sole_outline, info_s, lm_s = sl.build_sole(shoe, uv, uf, sl.platform_profile(SOLE_OUT, SOLE_INNER), SOLE_BANDS, 4,
                                                 ref_span=3)
print("OUT sole", info_s)

# =============================================================================== the block heel
# The sole's outline behind the breast, 1.5 mm inside its wall, corners rounded; the top under the sole's underside (so it
# slopes, z .07 at the breast to .10 at the back); breast and back plumb (the side photo: the breast at y -.063 [measured],
# the block 5.5 cm long); the width tapered to the ground; a bevelled top-lift [mine].
HEEL_BREAST, HEEL_TAPER_X, HEEL_GAP = -0.064, 0.90, 0.25 * MM
TOPLIFT_H, HEEL_BEV, HEEL_N = 6 * MM, 1.0 * MM, 64
HEEL_LEVELS = (1.0, 0.75, 0.5, 0.25)
# Its outline 1.5 mm inside the sole's wall (SOLE_OUT - 1.5 mm off the footprint): 0.3 mm left the top edge up in the
# sole's bottom round, and its chords crossed it. The top cap under the sole's curved underside: three inner rings and a
# centre, each a little lower [mine].
HEEL_CAP, HEEL_CAP_CENTRE = ((0.85, 0.5 * MM), (0.66, 1.0 * MM), (0.33, 2.0 * MM)), 3.0 * MM
heel, info_h = sl.build_heel(shoe, sole, breast=HEEL_BREAST, grow=SOLE_OUT - 1.5 * MM, taper_x=HEEL_TAPER_X, gap=HEEL_GAP,
                             toplift_h=TOPLIFT_H, bevel=HEEL_BEV, sides=HEEL_N, levels=HEEL_LEVELS, cap=HEEL_CAP,
                             centre_drop=HEEL_CAP_CENTRE)
print("OUT heel", info_h)
sole.extend(heel)


# =============================================================================== the sock
class Level(sl.Solid):
    """The shoe's field moved in by d (> 0 inside), or with leg_only the leg's tube alone (the cuff and the ruffle, which
    must not bulge over the heel cup)."""

    def __init__(self, base, d, leg_only=False):
        self.__dict__.update(base.__dict__)
        self.d, self.leg_only = d, leg_only

    def f(self, p):
        if self.leg_only:
            return self.f_leg(p[0], p[1], p[2]) + self.d
        return sl.Solid.f(self, p) + self.d


# The sock: the shoe's field 3 mm in (2.5 mm off the leg above the foot), up to the rough test's top at z .2235, cut 12 mm
# under the shoe's edge (it is hidden below); then pushed out to 2 mm off the leg where the leg's bottom flares [mine].
SOCK_IN, SOCK_TOP, SOCK_HIDE, SOCK_CLEAR = 3.0 * MM, 0.2235, 0.012, 2.0 * MM
sl.configure(**{**SHOE, "Z_SPINE_TOP": 0.218, "COLLAR_BACK": SOCK_TOP, "COLLAR_FRONT": SOCK_TOP})
sock_solid = Level(shoe, SOCK_IN)
sv, sf, st, srows, sspine, info_k = sl.build_upper(sock_solid)
top_pts = [p.copy() for p in srows[1 + len(sl.ROLL)]]
keep = [i for i, t in enumerate(st) if t != REGIONS["collar"]]
sf, st = [sf[i] for i in keep], [REGIONS["sock"]] * len(keep)
sv, sf, st, _ = sl.clip_field(sv, sf, st, lambda p: p.z - TOPLINE(p.y) + SOCK_HIDE)
_push = []
for v in sv:
    if v.z < 0.18:
        q, n, _, _ = LEG_ALL.find_nearest(v)
        d = (v - q).dot(n)
        if d < SOCK_CLEAR and (v - q).length < 6 * MM:
            v += n * (SOCK_CLEAR - d)
            _push.append(SOCK_CLEAR - d)
print(f"OUT sock: {len(sv)} vertices, {len(sf)} faces; {len(_push)} pushed off the leg, at most {max(_push, default=0) / MM:.2f} mm")
sock = ml.Part()
sock.add(sv, sf, st)

# The cuff, folded down: from the sock's top over a 1.25 mm roll, down its outside 5 mm off the leg to z .1915, its hem
# turned in to 3.3 mm (the sheet: a ribbed cuff over the lace) [mine]. Columns are the sock's top row's; the cuff has its own
# vertices there, since a hairpin fold can't face out on both layers.
CUFF_OFF, HEM_OFF = 5.0 * MM, 3.3 * MM
CUFF_ZS = (SOCK_TOP, 0.2185, 0.2130, 0.2075, 0.2020, 0.1965, 0.1915)
xs_, ys_ = sspine


def level(off):
    """The leg's tube `off` off the leg."""
    return Level(shoe, SHAFT_MM * MM - off, leg_only=True)


def grid(part, rows, tag, closed=True, first=None):
    """Quads between consecutive rows of points (each a closed ring); row 0 may be existing vertices `first`. Wound so the
    faces point away from the spine. Returns the added faces' count."""
    base = len(part.verts)
    idx, vs = [], []
    for r, row in enumerate(rows):
        if r == 0 and first is not None:
            idx.append(list(first))
            continue
        idx.append([base + len(vs) + j for j in range(len(row))])
        vs += row
    part.verts += vs
    allv = part.verts
    n = len(rows[0])
    faces = []
    for r in range(len(rows) - 1):
        for j in range(n if closed else n - 1):
            j1 = (j + 1) % n
            faces.append((idx[r][j], idx[r][j1], idx[r + 1][j1], idx[r + 1][j]))
    probe = faces[(len(rows) // 2) * n]
    cen = sum((allv[i] for i in probe), Vector()) / 4
    if ml.newell(allv, list(probe)).dot(Vector((cen.x - xs_, cen.y - ys_, 0))) < 0:
        faces = [tuple(reversed(f)) for f in faces]
    part.faces += faces
    part.tags += [tag] * len(faces)
    return len(faces)


dirs = [Vector((p.x - xs_, p.y - ys_, 0)).normalized() for p in top_pts]
cuff_l, hem_l = level(CUFF_OFF), level(HEM_OFF)
outer = [[cuff_l.march(Vector((xs_, ys_, z)), d) for d in dirs] for z in CUFF_ZS]
hem = [hem_l.march(Vector((xs_, ys_, CUFF_ZS[-1] - 0.0005)), d) for d in dirs]
fold = []
for th in (45, 90, 135):
    c_, s_ = math.cos(math.radians(th)), math.sin(math.radians(th))
    fold.append([(a + b) / 2 + (a - b) / 2 * c_ + Vector((0, 0, (b - a).length / 2 * s_)) for a, b in zip(top_pts, outer[0])])
n_cuff = grid(sock, [top_pts] + fold + outer + [hem], REGIONS["cuff"])

# The lace ruffle under the cuff's hem: a flared band from 3 mm off the leg at z .1895 to 15 mm at .169, gathered into 22
# folds that deepen to the hem; its scallops and holes are the texture's alpha (shoe8.png: the ruffle from z .192 to .162;
# the rough test's flared 19.5 mm) [mine].
# its hem at z .169, the side photo's .170 [measured]: at .165 it lay on the counter's edge once that rose to the leg's back
RUFFLE = ((0.1895, 3.0, 0.0), (0.1868, 5.0, 0.4), (0.1830, 8.0, 1.2), (0.1785, 11.0, 2.0), (0.1735, 13.5, 2.7),
          (0.1690, 15.0, 3.2))                  # z, off the leg (mm), the folds' depth (mm)
RUFFLE_N, RUFFLE_LOBES = 220, 22
lv0 = level(RUFFLE[0][1] * MM)
ring0 = [lv0.march(Vector((xs_, ys_, RUFFLE[0][0])), Vector((math.cos(a), math.sin(a), 0)))
         for a in np.linspace(0, math.tau, 721)[:-1]]
cum = np.concatenate([[0.0], np.cumsum([(ring0[(i + 1) % 720] - ring0[i]).length for i in range(720)])])
rdirs = []
for j in range(RUFFLE_N):
    s = cum[-1] * j / RUFFLE_N
    i = min(719, int(np.searchsorted(cum, s, side="right")) - 1)
    w = (s - cum[i]) / max(cum[i + 1] - cum[i], 1e-12)
    p = ring0[i].lerp(ring0[(i + 1) % 720], w)
    rdirs.append(Vector((p.x - xs_, p.y - ys_, 0)).normalized())
rrows = []
for z, off, amp in RUFFLE:
    lv_ = level(off * MM)
    row = []
    for j, d in enumerate(rdirs):
        p = lv_.march(Vector((xs_, ys_, z)), d)
        e = 0.2 * MM
        gx = lv_.f(p + Vector((e, 0, 0))) - lv_.f(p - Vector((e, 0, 0)))
        gy = lv_.f(p + Vector((0, e, 0))) - lv_.f(p - Vector((0, e, 0)))
        nh = Vector((gx, gy, 0)).normalized()
        row.append(p + nh * (amp * MM * math.sin(RUFFLE_LOBES * math.tau * j / RUFFLE_N)))
    rrows.append(row)
n_ruffle = grid(sock, rrows, REGIONS["lace"])
print(f"OUT cuff {n_cuff} faces, ruffle {n_ruffle} faces")

# =============================================================================== the strap
# One strap over the instep, from the inner quarter to a buckle on the outer side: a band 15 mm wide on a plane through the
# ankle that rises 0.3 per unit forward (shoe8.png: the strap 1.5 cm wide, falling from the instep to the buckle), laid on
# whatever is outermost (the sock, or the quarter where it passes over it), bridging the quarter's edge at 1 in 2. It runs
# 15 mm onto the inner quarter and 28 mm past the outer edge; the buckle sits 9 mm ahead of that edge [mine].
STRAP_W, STRAP_T, STRAP_K = 15 * MM, 1.6 * MM, 0.30
STRAP_O = Vector((shoe.c[0][0], -0.055, 0.118))
STRAP_BACK_OUT, STRAP_PAST_IN, BUCKLE_AHEAD, BRIDGE = 0.028, 0.015, 0.009, 0.5
up_tree, _ = ml.tree_any(uv, uf)
sock_tree, _ = ml.tree_any(sock.verts, sock.faces)
env_tree, _ = ml.tree_any(list(uv) + list(sock.verts), list(uf) + [tuple(i + len(uv) for i in f) for f in sock.faces])
n_s, u_s, v_s = Vector((0, -STRAP_K, 1)).normalized(), Vector((1, 0, 0)), Vector((0, 1, STRAP_K)).normalized()
ACROSS_T = np.linspace(-STRAP_W / 2, STRAP_W / 2, 5)
dir_of = lambda ph: u_s * math.cos(ph) + v_s * math.sin(ph)            # noqa: E731
phis = np.radians(np.arange(-120, 300.01, 0.5))
dist = []
for ph in phis:
    d = dir_of(ph)
    row = []
    for t in ACROSS_T:
        hit = env_tree.ray_cast(STRAP_O + n_s * t + d * 0.20, -d, 0.25)
        row.append(np.nan if hit[0] is None else hit[3])
    dist.append(row)
dist = np.array(dist)
i90 = int(np.argmin(np.abs(phis - math.pi / 2)))
ok = ~np.isnan(dist).any(1)
lo_, hi_ = i90, i90
while lo_ > 0 and ok[lo_ - 1]:
    lo_ -= 1
while hi_ < len(phis) - 1 and ok[hi_ + 1]:
    hi_ += 1
phis, dist = phis[lo_:hi_ + 1], dist[lo_:hi_ + 1]
C_ = [STRAP_O + dir_of(ph) * (0.20 - dc) for ph, dc in zip(phis, dist[:, 2])]
s_c = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(C_, C_[1:])])])
h_c = np.array([c.z - TOPLINE(c.y) for c in C_])
i90 = int(np.argmin(np.abs(phis - math.pi / 2)))
i_o = max(i for i in range(i90) if h_c[i] < 0)                         # last point on the outer quarter
i_i = min(i for i in range(i90, len(phis)) if h_c[i] < 0)              # first point on the inner quarter
s_o = s_c[i_o] + (s_c[i_o + 1] - s_c[i_o]) * (-h_c[i_o]) / (h_c[i_o + 1] - h_c[i_o])
s_i = s_c[i_i - 1] + (s_c[i_i] - s_c[i_i - 1]) * h_c[i_i - 1] / (h_c[i_i - 1] - h_c[i_i])
bridged = np.array([[np.min(dist[:, k] + BRIDGE * np.abs(s_c - s)) for k in range(len(ACROSS_T))] for s in s_c])
assert s_o - STRAP_BACK_OUT > 0 and s_i + STRAP_PAST_IN < s_c[-1], "the strap runs past the rays that hit"
stations = np.arange(s_o - STRAP_BACK_OUT, s_i + STRAP_PAST_IN + 1e-9, 1.5 * MM)
secs, st_phi = [], []
for s in stations:
    ph = float(np.interp(s, s_c, phis))
    d = dir_of(ph)
    secs.append([(STRAP_O + n_s * t + d * (0.20 - float(np.interp(s, s_c, bridged[:, k]))), d) for k, t in enumerate(ACROSS_T)])
    st_phi.append(ph)
SV, SF, strap_lift, tops = ml.lay_strap(secs, [up_tree, sock_tree], STRAP_T)
strap = ml.Part()
strap.add(SV, SF, [REGIONS["strap"]] * len(SF))
_cs = [secs[i][2][0] for i in range(len(secs))]
print(f"OUT strap: {len(stations)} stations, {(stations[-1] - stations[0]) * 100:.1f} cm; crosses the outer edge at y "
      f"{float(np.interp(s_o, s_c, [c.y for c in C_])):.4f} and the inner at {float(np.interp(s_i, s_c, [c.y for c in C_])):.4f}; "
      f"front at z {C_[i90].z:.4f}; ends at y {_cs[0].y:.4f} (outer) and {_cs[-1].y:.4f} (inner); lifted {strap_lift} mm")

# =============================================================================== the buckle
# A rectangular frame with a middle bar, flat, on the strap's top 9 mm ahead of the outer quarter's edge: 18 x 21 mm, bars
# 2.4 mm wide and 1.8 mm thick (shoe8.png: a rectangular brass buckle a little wider than the strap) [mine].
BK_L, BK_W, BK_B, BK_H = 18 * MM, 21 * MM, 2.4 * MM, 1.8 * MM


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


ib = int(np.argmin(np.abs(stations - (s_o + BUCKLE_AHEAD))))
mid = lambda k: sum((p for p, _ in tops[k]), Vector()) / len(tops[k])      # noqa: E731
Cb = mid(ib)
Tb = (mid(ib + 2) - mid(ib - 2)).normalized()
Nb = dir_of(st_phi[ib])
Nb = (Nb - Tb * Nb.dot(Tb)).normalized()
Bb = Tb.cross(Nb)
strap_tree, _ = ml.tree_any(SV, SF)
bk_lift = 0.3 * MM
for _ in range(25):
    BV_, BF_ = buckle_frame(Cb, Tb, Bb, Nb, bk_lift)
    t_, _ = ml.tree_any(BV_, BF_)
    if not any(t_.overlap(tr) for tr in (strap_tree, up_tree, sock_tree)):
        break
    bk_lift += 0.2 * MM
buckle = ml.Part()
buckle.add(BV_, BF_, [REGIONS["buckle"]] * len(BF_))
print(f"OUT buckle at ({Cb.x:.4f}, {Cb.y:.4f}, {Cb.z:.4f}), {bk_lift / MM:.1f} mm over the strap")

# =============================================================================== objects and checks
PIECES = {"SH_ShoeUpper": (upper, None), "SH_ShoeSole": (sole, 50), "SH_ShoeStrap": (strap, 60), "SH_ShoeBuckle": (buckle, 40),
          "SH_Sock": (sock, None)}
COLOURS = {"SH_ShoeUpper": (0.05, 0.05, 0.06), "SH_ShoeSole": (0.13, 0.13, 0.14), "SH_ShoeStrap": (0.02, 0.02, 0.03),
           "SH_ShoeBuckle": (0.78, 0.60, 0.30), "SH_Sock": (0.93, 0.93, 0.95), "SH_Leg_Skin": (0.87, 0.70, 0.60)}
# the bound edge's fold: the upper and the bead each keep their own normals there
SHARP_TAGS = {"SH_ShoeUpper": [(REGIONS["upper"], REGIONS["collar"])]}
tris = {}
for name, (part, sharp) in PIECES.items():
    part.verts = sl.tilt(part.verts, TILT, TILT_AT)     # back to the leg: the profile toe-up by 3 degrees
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp,
                                   provisional_uv="render" not in OPT, sharp_tags=SHARP_TAGS.get(name, ()))
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in [*PIECES, "SH_Leg_Skin"]}
own, pairs = ml.crossings(meshes)
print("OUT tris", tris, sum(tris.values()), "crossings: self", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()})
def tri_tags(nm):
    me = bpy.data.objects[nm].data
    me.calc_loop_triangles()
    tg = [d.value for d in me.attributes[ATTR].data] if ATTR in me.attributes else [0] * len(me.polygons)
    return [tg[lt.polygon_index] for lt in me.loop_triangles]


for (a, b) in pairs:
    ta, tb = (BVHTree.FromPolygons(*meshes[q], all_triangles=True) for q in (a, b))
    Va, Fa = meshes[a]
    hits = ta.overlap(tb)
    cen = sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i, _ in hits})
    print(f"OUT   {a} x {b} at", [c for c in cen if c[0] > 0][:30])
    ga, gb = tri_tags(a), tri_tags(b)
    _by = {}
    for i, j in hits:
        _by[(ga[i], gb[j])] = _by.get((ga[i], gb[j]), 0) + 1
    print(f"OUT   {a} x {b} by region pair", _by)
for nm in own:
    if own[nm]:
        Va, Fa = meshes[nm]
        _t = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
        _k = ml.keyed(Va, Fa)
        _x = [tuple(round(c, 3) for c in sum((Va[k] for k in Fa[p]), Vector()) / 3) for p, q in _t.overlap(_t) if p < q and not (_k[p] & _k[q])]
        print(f"OUT   {nm} self crossings at", sorted({x for x in _x if x[0] > 0})[:20])
        _me = bpy.data.objects[nm].data
        _me.calc_loop_triangles()
        _tg = [d.value for d in _me.attributes[ATTR].data] if ATTR in _me.attributes else [0] * len(_me.polygons)
        _tt = [_tg[lt.polygon_index] for lt in _me.loop_triangles]
        _by = {}
        for p_, q_ in _t.overlap(_t):
            if p_ < q_ and not (_k[p_] & _k[q_]):
                kk = tuple(sorted((_tt[p_], _tt[q_])))
                _by[kk] = _by.get(kk, 0) + 1
        print(f"OUT   {nm} self crossings by region pair", _by)
leg_tree = BVHTree.FromPolygons(*meshes["SH_Leg_Skin"], all_triangles=True)
sock_t = BVHTree.FromPolygons(*meshes["SH_Sock"], all_triangles=True)
gaps = dict(sock_leg_mm=round(ml.clearance(meshes["SH_Sock"][0], leg_tree)[0], 2),
            upper_sock_mm=round(ml.clearance([v for v in meshes["SH_ShoeUpper"][0] if v.z > 0.06], sock_t)[0], 2))
allz = [v.z for n in PIECES for v in meshes[n][0]]
print(f"OUT gaps {gaps}; lowest z {min(allz):.4f}, highest {max(allz):.4f}")
report = dict(tris=tris, total_tris=sum(tris.values()), crossings_self=own,
              crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()}, gaps=gaps, sole=info_s, heel=info_h,
              upper=info_u, strap=dict(lift_mm=strap_lift, buckle_lift_mm=round(bk_lift / MM, 2)),
              lowest_z=round(min(allz), 5))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")

# =============================================================================== review
if "render" in OPT:
    import render_sock_hop_shoes as rv
    rv.review(OPT["render"], [*PIECES, "SH_Leg_Skin"], COLOURS)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
