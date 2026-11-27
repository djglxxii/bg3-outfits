"""Dorothy clothes v2: skin weights for the fifteen DOR_Garment pieces (stage 4 of the redo).

Run after the create_dorothy_* scripts, which rebuild their pieces and so drop the weights:

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/skin_dorothy_outfit.py -- [--save] [--only=DOR_Stockings]
  blender.cmd --background reference/game/workbench/dorothy-fs.blend --python-exit-code 1
      --python tools/skin_dorothy_outfit.py -- --body=HUM_FS [--source=<Body Type 1 workbench>]
      [--map=<map_HUM_F_HUM_FS.npz>] [--save]   (see "Other bodies" below BODY)
  blender.cmd --background reference/game/workbench/dorothy-gno.blend --python-exit-code 1
      --python tools/skin_dorothy_outfit.py -- --body=GNO_F [--save]   (the gnome: its own rules below SMOOTH)
  blender.cmd --background reference/game/workbench/dorothy-hfl.blend --python-exit-code 1
      --python tools/skin_dorothy_outfit.py -- --body=HFL_F [--save]   (the halfling: the gnome's rules)
  blender.cmd --background reference/game/workbench/dorothy-dwr.blend --python-exit-code 1
      --python tools/skin_dorothy_outfit.py -- --body=DWR_F [--save]   (the dwarf: the halfling's settings,
      and the buckle on one weight set)
  blender.cmd --background reference/game/workbench/dorothy-hrc.blend --python-exit-code 1
      --python tools/skin_dorothy_outfit.py -- --body=HRC_F [--save]   (the half-orc: Body Type 3's settings,
      a knot per side and 1 stocking pass)
  Trials (any body): --stocking-passes=N, --vest-passes=N, --drape-blend=near,far, --one-weight=A,B,
  --one-weight-each=A,B, --knot-per-side; without --save they change nothing.

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib (review/stage1-redo-plan.md §6:
"pieces on skin, pieces on other pieces, distance blends for frill and garters"). Kinds:
- BODY pieces lie on the skin and copy the body's weights at the nearest allowed skin point: stockings
  and garter straps read only their own leg, the shorts never an arm or hand, the corset and vest the
  shoulder skin under the armholes but not the forearms (v1 lessons, docs/outfit-art-workflow.md
  "Skinning layered clothes"). The garter strap is new in v2: it lies 1.5 mm off the thigh, so it reads
  the leg like the stocking it ends on (v1's garter tab hung off the shorts and blended).
- FOLLOW pieces sit on other pieces and copy their weights at the nearest point: the thigh bows' band,
  knot and loops on the stocking; garter clip and slider on the strap or the stocking welt, whichever is nearer; belt, loops,
  buckle and buttons on the shorts; side lace on the corset; studs and shoulder bows on the vest.
- FRILL: the shorts' lace takes the shorts' weights within 1 mm of them and the thigh's from 8 mm.
- BOW: each shoulder bow's knot and loops move as one, on the vest's weights under the knot's centre. Its
  tails lie on the vest, then on the upper arm (plan Q3: "weighted to what they lie on"): they copy
  whichever of the vest and the arm's skin is nearer, smoothed along the tail so the change from vest to
  arm is not a step, and blended in from the knot's weights over the first 4-30 mm.
- THIGH BOW (2026-11-19 ribbon revision): the band, knot and loops follow the stocking; the tails hang free
  of it (create_dorothy_stocking_bows.py HANG, shaped by tools/bake_dorothy_thigh_tails.py) and move rigidly
  with their knot, on the stocking's weights under the knot's centre. Copying the nearest stocking point would
  hand the tips, which hang below the knee joint, the shin's weights. The tails were cloth in game in
  1.0.0.8-1.0.0.11; since 1.0.0.12 they ship skinned with these weights (tools/export_dorothy.py), because
  the HUM_F body's leg capsules push a thigh tail's cloth out into an L (docs/validation.md).
Each vertex keeps at most four influences, weights under 0.01 dropped, normalized (skinlib.finish).

Pose residue the body itself causes (v1, docs §5): behind the knee, the front hip crease in sit, crouch and
kneel, and arm into chest from about 90 degrees forward.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS

RIG = "Armature"
# Other bodies (Body Type 3 plan, stage D, 2026-11-20): --body=HUM_FS weights the pieces refitted to that body
# (reference/game/workbench/dorothy-fs.blend, tools/refit_to_body.py) from its own skin. Every rule below
# stays Body Type 1's and is read at the same place on the garment or the body, not at the same height:
# - garment tests (the smoothing zones) and garment distances along a piece (the bow tails' blend from
#   the knot, their smoothing along the tail, the frill's blend off the shorts) use the Body Type 1 rest
#   position of the same vertex, from --source (the refit keeps every piece's mesh);
# - body tests (each leg below the hips, the upper arm for the bow tails) use the Body Type 1 point of
#   the same spot on the shared base mesh, through --map (tools/body_map.py).
# The weights themselves are copied at this body's positions. --only=A,B skins just those pieces; a source
# not skinned in the same run (the shell under a trim, the vest under a bow) is read from its bound weights.
BODY_TYPE = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--body=")), "HUM_F")
BODY = f"{BODY_TYPE}_NKD_Body_A_Mesh"
SOURCE = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--source=")),
              "reference/game/workbench/dorothy.blend")
MAP = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--map=")),
           f"reference/game/bodies/map_HUM_F_{BODY_TYPE}.npz")
ONLY = next((set(a.split("=", 1)[1].split(",")) for a in ARGS if a.startswith("--only=")), None)
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")
FOREARM_BONES = ("Elbow", "Wrist", "Finger")
FRILL_BLEND = (0.001, 0.008)     # the lace: the shorts' weights within 1 mm of them, the thigh's from 8 mm (v1
                                 # used 2-12; with the seat's smoothed weights the frill then trailed the
                                 # thigh in stride) [mine]
TAIL_SIGMA = 0.006               # bow tails: Gaussian smoothing of the vest/arm choice along the tail [mine]
BOW_TAIL_REGION = 4              # both bows' region tag of the tails (create_dorothy_vest.py BOW_REGION)
# Laplacian smoothing of body weights where a joint folds the garment (Primal Furs lesson), as v1:
# piece: (vertex test on rest position, iterations, factor)
def _shorts_smooth(p):
    """v2 (2026-11-18). The shell bridges the crease under the buttock, where the body's weights change from
    pelvis to thigh in a narrow band, and folded on itself when the leg went back (walk, stride, leg-back:
    22-58 crossings at x 0.03-0.05, y -0.08, z 0.92); the crotch seam folded in contrapposto; the leg
    panel bridging the groin folded in stride (13 at x 0.03-0.04, y 0.08, z 0.98). The outer front hip
    crease keeps the body's own weights. Smoothing the fly as well (|x| < 0.05, z 1.0-1.18) did not clear
    the placket's 0.26 mm edge wall in pelvis-tilt and made a button cross the front by 1.8 mm [mine]."""
    back = p.z < 0.97 and p.y < -0.01
    crotch = p.z < 0.96 and abs(p.x) < 0.035
    groin = p.z < 1.01 and p.y > 0 and abs(p.x) < 0.06
    return back or crotch or groin


def _shorts_smooth_fs(p):
    """Body Type 3 (stage D, 2026-11-20): also the centre back seam up the seat, within 4 cm of it (Body Type 1
    places). With Body Type 1's zones the seat pinched into a vertical groove beside the seam in walk and
    stride, and the seam crossed itself in stride (9 pairs; 5 with this). 6 cm looked the same [mine]."""
    return _shorts_smooth(p) or (abs(p.x) < 0.04 and p.y < -0.05 and p.z < 1.10)


SMOOTH = {
    # Over the masked knee region [v1: 0.40-0.56]. The v2 stocking folded on itself just above that behind
    # the knee in walk, stride and leg-back (29-78 at z 0.57-0.59, y -0.05 to -0.07), so up to 0.62 at the
    # back only: up to 0.62 all round, the inner knee sank 4 mm into the visible thigh in stride [mine].
    "DOR_Stockings": (lambda p: 0.40 < p.z < 0.56 or (0.40 < p.z < 0.62 and p.y < -0.04), 12, 0.5),
    # 1.0.0.5's values. The v3 fold pass (1.0.0.6) refined the rows under the seat and at the front hip crease
    # for its modelled folds, and needed 20 iterations and the groin zone out to |x| 0.10 (stride crossed the
    # shell 51 times under the seat with 10). Since v4 (2026-11-19) the shorts are the 1.0.0.5 shell again
    # (create_dorothy_shorts.py MESH_FOLDS), so its approved smoothing is back [mine].
    "DOR_Shorts": (_shorts_smooth, 10, 0.5),
    # The back armhole's facing crossed the shell in arms-raised (4) [mine].
    "DOR_Vest": (lambda p: abs(p.x) > 0.10 and 1.30 < p.z < 1.50, 8, 0.5),
}
# The half-orc (half-orc plan stage D, 2026-11-23) is Body Type 3's skeleton and mesh reshaped, and her clothes
# were carried from Body Type 3's, so she starts from Body Type 3's settings [mine].
if BODY_TYPE in ("HUM_FS", "HRC_F"):
    SMOOTH["DOR_Shorts"] = (_shorts_smooth_fs, 10, 0.5)
    # Body Type 3 in game, 1.1.0.1 (2026-11-20): when running, thigh skin showed through the stockings behind
    # the knee. Its knees mask ends 36 mm below the knee joint (Body Type 1: 21), so more visible skin folds
    # there, and the game's run bends the knee 95 degrees (tools/anim_poses.py). The same zone smoothed 4
    # times instead of 12 lets the stocking follow that skin: exposed skin in the run's swing frames
    # 7,400-9,500 -> 3,700-5,100 mm2 (Body Type 1 as shipped: 2,700-6,200), walk and leg-back still free of
    # stocking folds. No back extension at all exposed less (2,800-3,400) but folded the stocking in walk (17
    # crossings) [mine]. Body Type 3 plan §17.
    SMOOTH["DOR_Stockings"] = (SMOOTH["DOR_Stockings"][0], 4, 0.5)
if BODY_TYPE == "HRC_F":
    # The half-orc (half-orc plan stage D, 2026-11-23): her sprint bends the knee 135 degrees (Body Type 3's 116), and
    # with Body Type 3's 4 passes more skin showed behind her knee than behind Body Type 3's in its own loops (most in
    # a frame, both knees: walk 4,937 / 3,428 mm2, run 7,446 / 5,830, sprint 9,228 / 5,482). With 1 pass: walk 3,180,
    # run 4,338, sprint 5,579; the stocking's folds in the loops rose 3-12% (sprint 283 -> 291 pairs), and the walk and
    # leg-back test poses stay free of them. 2 passes: sprint 6,556; 0 passes folded the stocking in the walk pose
    # (21 pairs), as v1 did [mine].
    SMOOTH["DOR_Stockings"] = (SMOOTH["DOR_Stockings"][0], 1, 0.5)
if BODY_TYPE == "HFL_F":
    # The halfling (halfling plan stage D, 2026-11-22): her walk bends the knee 90 degrees (the gnome's 73), near the
    # 95 of Body Type 3's run, and Body Type 3's 4 passes cut her skin showing behind the knee by about 15% (worst
    # knee in a frame: run 4,198 -> 3,499 mm2, sprint 3,968 -> 3,313, walk 3,087 -> 2,621); the stocking's folds
    # inside the knee rose about 10% (run 209 -> 228 pairs) [mine].
    SMOOTH["DOR_Stockings"] = (SMOOTH["DOR_Stockings"][0], 4, 0.5)
if BODY_TYPE == "DWR_F":
    # The dwarf (dwarf plan stage D, 2026-11-23) starts from the halfling's tunings: her walk bends the knee as far
    # as the halfling's (dwarf plan stage A) [mine].
    SMOOTH["DOR_Stockings"] = (SMOOTH["DOR_Stockings"][0], 4, 0.5)
if any(a.startswith("--stocking-passes=") for a in ARGS):   # trials of the stockings' knee smoothing
    SMOOTH["DOR_Stockings"] = (SMOOTH["DOR_Stockings"][0],
                               int(next(a for a in ARGS if a.startswith("--stocking-passes=")).split("=")[1]), 0.5)
# The halfling (halfling plan stage D, 2026-11-22) has the gnome's skeleton and a short torso too, and takes the
# gnome's rules: this vest zone, the cord on the shell and a knot per side.
# The dwarf (dwarf plan stage D, 2026-11-23) starts from them too: her corset is x0.77 of Body Type 1's height.
GNOME_RULES = BODY_TYPE in ("GNO_F", "HFL_F", "DWR_F")
if GNOME_RULES:
    # The gnome (plan stage D, 2026-11-21): her torso is about 0.6 of Body Type 1's height, so the skin's weights
    # change from Spine1 to Chest over a short span, and the vest's lower front (Body Type 1's z 1.25-1.29 by the
    # front edge, over the corset) folded on itself in bend-forward-36 (92 pairs) and side-bend-24 (39), its
    # studs with it. Smoothed there too, at Body Type 1's places [zone mine].
    _vest_zone = SMOOTH["DOR_Vest"][0]
    SMOOTH["DOR_Vest"] = (lambda p: _vest_zone(p) or (p.y > 0.04 and p.z < 1.33), 8, 0.5)
if any(a.startswith("--vest-passes=") for a in ARGS):   # trials of the vest's smoothing (dwarf plan stage D)
    SMOOTH["DOR_Vest"] = (SMOOTH["DOR_Vest"][0], int(next(a for a in ARGS if a.startswith("--vest-passes=")).split("=")[1]),
                          0.5)

# Trims inside a piece copy the piece's own outer shell at the nearest point instead of reading the skin:
# piece: (trim region tags, shell region tags). Read off the skin, the shorts' turned hem facing and the
# placket slid against the shell over them at the back of the leg hem in walk, stride and leg-back (up to
# 121 self-crossings, none of the body's own within 3 cm), and the vest's armhole facing in arms-raised
# (first v2 run, 2026-11-18). Tags: create_dorothy_shorts.py (waist facing 4, hem facings 5, placket 6 on
# waistband 1, seat and front 2, legs 3) and create_dorothy_vest.py (binding 4, facings 5, tab 6 on back 1,
# front 2, hem band 3).
TRIM_FOLLOWS_SHELL = {
    "DOR_Shorts": ({4, 5, 6}, {1, 2, 3}),
    "DOR_Vest": ({4, 5, 6}, {1, 2, 3}),
}
# Body Type 3 only (stage D, 2026-11-20): the corset's cup-seam cord (create_dorothy_corset.py REGION cord 8)
# follows the shell under it (cup 1, centre 2, side front 3, side back 4, busk 5). Read off the skin, it crossed
# the shell under the bust in bend-forward-36 (76 pairs) and side-bend-24 (4): under the fuller bust the cord's
# and the shell's nearest skin points carry different weights. Body Type 1's released weights are unchanged.
# The gnome too (stage D, 2026-11-21): the cord crossed the cups and sides in bend-back-24 (150 pairs), side-bend-24
# (86) and bend-forward-36 (43).
TRIM_FOLLOWS_SHELL.update({"HUM_FS": {"DOR_Corset": ({8}, {1, 2, 3, 4, 5})},
                           "GNO_F": {"DOR_Corset": ({8}, {1, 2, 3, 4, 5})},
                           "HFL_F": {"DOR_Corset": ({8}, {1, 2, 3, 4, 5})},
                           "DWR_F": {"DOR_Corset": ({8}, {1, 2, 3, 4, 5})},
                           "HRC_F": {"DOR_Corset": ({8}, {1, 2, 3, 4, 5})}}.get(BODY_TYPE, {}))
TAIL_FROM_KNOT = (0.004, 0.030)  # bow tails: the knot's (vest) weights within 4 mm of the knot, the surface's
                                 # from 30 mm (v2: the tails settled onto the surface 5-32 mm from the knot; since
                                 # 2026-11-19 they run lifted along it, 13 mm off median) [mine]
BOW_KNOT_REGION = 2
# The shoulder bows' knots take the vest's weights under the centre of both knots together, which lies at the back
# of the neck: Chest_M 0.95 on Body Type 1, where the vest under each knot is Scapula 0.67, Chest 0.25. Body Types 1
# and 2 shipped so and passed in game. On the gnome her walk and run move the shoulder blades enough that the knots
# and loops sank up to 30 mm into her shoulders (walk-1.00: 957 vertices), so each knot reads the vest under its own
# centre, as the thigh bows do (gnome plan stage D, 2026-11-21).
# The half-orc too (half-orc plan stage D, 2026-11-23): on the shared centre (Chest_M 0.82, Neck_M 0.18 on her)
# her bigger shoulders took the knots and loops in, in her walk (up to 255 bow vertices, 11.8 mm) and sprint (628,
# 20.7 mm); Body Type 3's own walk 38, 4.9 mm. Per side (Scapula 0.47, Chest 0.42, Neck 0.10): walk 1, run 0, sprint 7
# (4.0 mm), and her test poses unchanged. --knot-per-side for trials on other bodies.
KNOT_PER_SIDE = GNOME_RULES or BODY_TYPE == "HRC_F" or "--knot-per-side" in ARGS
# The corset's side lace hangs from the hem; where it comes down over the belt or the shorts it takes their weights:
# within 2 mm of them all theirs, from 12 mm all the corset's [mine]. Distances at this body's own positions: on the
# gnome's short waist the lace drapes over the belt's top edge (1 mm off it) and crossed it in every bend (up to 156
# pairs, 5.2 mm) on the corset's weights (gnome plan stage D, 2026-11-21). On Body Types 1 and 3 it stays 16 and
# 20 mm clear of them, so their weights are unchanged.
DRAPE_BLEND = (0.002, 0.012)
# The halfling (halfling plan stage D, 2026-11-22): her sprint folds the waist until the corset's hem comes down
# onto the belt, and the lace, on the corset's weights down to 12 mm off the belt, went into the belt and shorts in
# every frame (up to 270 pairs, 5.7 mm) and in side-bend-24 (107). From 25 mm it rides with the belt: 0 in her
# sprint, run and the bends. 40 mm pulled the lace into her body (77 pairs, 3.5 mm) [25 mine].
if BODY_TYPE in ("HFL_F", "DWR_F"):   # the dwarf starts from the halfling's (dwarf plan stage D)
    DRAPE_BLEND = (0.002, 0.025)
DRAPE_BLEND = next((tuple(float(x) for x in a.split("=", 1)[1].split(",")) for a in ARGS
                    if a.startswith("--drape-blend=")), DRAPE_BLEND)   # --drape-blend=near,far (metres): trials
# Follow pieces that move as one rigid part: every vertex takes the source's weights under the piece's centre,
# so the part can't bend (the skill's rule for stiff parts). --one-weight=A,B for trials (dwarf plan stage D).
# The dwarf (dwarf plan stage D, 2026-11-23): her buckle, on the shorts' weights vertex by vertex, crossed itself
# in every loop frame where her waist folds (walk 13 pairs, run 15, sprint 30, twist-36 21), its frame against its
# bar. On one weight set it can't: 0 in all of them; it still touches the belt at 0.0-0.1 mm in the sprint and the
# bends, as before. Body Types 1 and 3, the gnome and the halfling keep their released weights.
ONE_WEIGHT = {"DOR_Buckle"} if BODY_TYPE == "DWR_F" else set()
ONE_WEIGHT |= next((set(a.split("=", 1)[1].split(",")) for a in ARGS if a.startswith("--one-weight=")), set())
# The same for a piece of many small rigid parts (studs): each loose part takes the source's weights under its own
# centre. --one-weight-each=A,B for trials (dwarf plan stage D). Tried on the dwarf's studs, where the vest's lower
# front corner folds in her sprint: the studs stopped folding (sprint 39 self-crossing pairs -> 0, depth into the
# vest 5.4 -> 2.3 mm), but the vest bends under a rigid stud, so they crossed it in every walk and run frame (up to
# 37 and 59 pairs, against 2) and in twist-36 (57) and side-bend-24 (31). Not used.
ONE_WEIGHT_EACH = set()
ONE_WEIGHT_EACH |= next((set(a.split("=", 1)[1].split(",")) for a in ARGS if a.startswith("--one-weight-each=")), set())


def loose_parts(obj):
    """Vertex index lists of the mesh's loose parts (connected by edges)."""
    parent = list(range(len(obj.data.vertices)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for e in obj.data.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b:
            parent[a] = b
    parts = {}
    for i in range(len(parent)):
        parts.setdefault(find(i), []).append(i)
    return list(parts.values())

# name: (kind, source). Order matters: a piece's source is bound before it.
PIECES = {
    "DOR_Stockings": ("body", "leg"),
    "DOR_Garters": ("body", "leg"),
    "DOR_Shorts": ("body", "lower"),
    "DOR_Corset": ("body", "upper"),
    "DOR_Vest": ("body", "upper"),
    "DOR_StockingBows": ("thighbow", "DOR_Stockings"),
    "DOR_GarterHardware": ("follow", ["DOR_Garters", "DOR_Stockings"]),
    "DOR_ShortsLace": ("frill", "DOR_Shorts"),
    "DOR_Belt": ("follow", ["DOR_Shorts"]),
    "DOR_BeltLoops": ("follow", ["DOR_Shorts"]),
    "DOR_Buckle": ("follow", ["DOR_Shorts"]),
    "DOR_Buttons": ("follow", ["DOR_Shorts"]),
    "DOR_CorsetLace": ("drape", ("DOR_Corset", ["DOR_Belt", "DOR_BeltLoops", "DOR_Shorts"])),
    "DOR_Studs": ("follow", ["DOR_Vest"]),
    "DOR_VestBows": ("bow", "DOR_Vest"),
}

rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
for name in PIECES:
    assert bpy.data.objects[name].get("dor_v2"), f"{name} is not the v2 piece: run its create script first"

# ------------------------------------------------------------------ Body Type 1 places (other bodies)
BW = sl.vertex_weights(body)
BV = sl.world_verts(body)
if BODY_TYPE == "HUM_F":
    REST1 = {n: sl.world_verts(bpy.data.objects[n]) for n in PIECES}
    BODY1 = None
else:
    import numpy as np
    sys.path.insert(0, str(ROOT / "tools"))
    import refit_to_body as rb  # noqa: E402
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(ROOT / SOURCE), link=False) as (_, into):
        into.objects = list(PIECES)
    REST1 = {}
    for n, o in zip(PIECES, into.objects):
        REST1[n] = sl.world_verts(o)
        assert len(REST1[n]) == len(bpy.data.objects[n].data.vertices), f"{n}: {SOURCE} has another mesh"
        assert [len(p.vertices) for p in o.data.polygons] == [len(p.vertices) for p in bpy.data.objects[n].data.polygons]
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    _m = np.load(ROOT / MAP)
    _sa = rb.Surface(rb.to_blender(_m["pos_a"]), _m["tris"])
    _sb = rb.Surface(rb.to_blender(_m["pos_b"]), _m["tris"])
    body.data.calc_loop_triangles()
    _c = np.array([tuple(sum((BV[i] for i in t.vertices), Vector()) / 3) for t in body.data.loop_triangles])
    BODY1 = [Vector(p) for p in rb.carry(_c, _sb, _sa)[0]]
    print(f"OUT {BODY_TYPE}: garment rules at Body Type 1's places ({SOURCE}), body rules through {MAP}")


def at1(tri, c):
    """A body triangle's centre at the same spot of Body Type 1's skin."""
    return c if BODY1 is None else BODY1[tri.index]


# ------------------------------------------------------------------ body sources


def share(i, bones):
    return sum(x for b, x in BW[i].items() if b.startswith(bones))


def no(bones):
    return lambda tri, c: max(share(i, bones) for i in tri.vertices) < 0.5


no_arm, no_forearm = no(ARM_BONES), no(FOREARM_BONES)
SOURCES = {
    "upper": sl.SkinSource(body, no_forearm, BW, BV),
    "lower": sl.SkinSource(body, no_arm, BW, BV),
    "L": sl.SkinSource(body, lambda t, c: no_arm(t, c) and c.x > 0 and at1(t, c).z < 1.0, BW, BV),
    "R": sl.SkinSource(body, lambda t, c: no_arm(t, c) and c.x < 0 and at1(t, c).z < 1.0, BW, BV),
    # The shoulder bows' tails: the upper arm and shoulder on their own side, never the forearm.
    "armL": sl.SkinSource(body, lambda t, c: no_forearm(t, c) and at1(t, c).x > 0.06 and at1(t, c).z > 1.25,
                          BW, BV),
    "armR": sl.SkinSource(body, lambda t, c: no_forearm(t, c) and at1(t, c).x < -0.06 and at1(t, c).z > 1.25,
                          BW, BV),
}


def body_weights(p, src):
    if src == "leg":
        src = "L" if p.x > 0 else "R"
    return sl.finish(SOURCES[src].weights_at(p))


class Union:
    """Nearest point over several bound pieces: their weights there, and the distance."""

    def __init__(self, names):
        # a source skinned in this run gives its new weights; under --only, the weights it is bound with
        self.parts = [sl.SkinSource(bpy.data.objects[n], weights=results.get(n)) for n in names]

    def nearest(self, p):
        best = None
        for s in self.parts:
            q, _, k, d = s.tree.find_nearest(p)
            if best is None or d < best[0]:
                best = (d, sl.interp(q, s.tris[k], s.verts, s.weights))
        return best


def smooth_weights(obj, weights, test, iters, alpha):
    """Laplacian smoothing over the mesh's edges for the vertices whose Body Type 1 rest position passes
    test."""
    V = REST1[obj.name]
    nb = [[] for _ in V]
    for e in obj.data.edges:
        a, b = e.vertices
        nb[a].append(b)
        nb[b].append(a)
    sel = [i for i, p in enumerate(V) if test(p) and nb[i]]
    w = list(weights)
    for _ in range(iters):
        new = {}
        for i in sel:
            avg = {}
            for j in nb[i]:
                sl.add(avg, w[j], 1.0 / len(nb[i]))
            new[i] = sl.add(sl.add({}, w[i], 1.0 - alpha), avg, alpha)
        for i, x in new.items():
            w[i] = x
    return [sl.finish(x) for x in w]


def region_verts(obj, tags):
    tag = obj.data.attributes["DOR_Region"]
    out = set()
    for poly, t in zip(obj.data.polygons, tag.data):
        if t.value in tags:
            out |= set(poly.vertices)
    return out


def trim_follows_shell(obj, weights, trim_tags, shell_tags):
    """Vertices only on trim faces copy the shell faces' weights at the nearest shell point."""
    V = sl.world_verts(obj)
    shell = region_verts(obj, shell_tags)
    trim = region_verts(obj, trim_tags) - shell
    tag = obj.data.attributes["DOR_Region"]
    obj.data.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in obj.data.loop_triangles if tag.data[t.polygon_index].value in shell_tags]
    src = sl.SkinSource(obj, keep=lambda t, c: tag.data[t.polygon_index].value in shell_tags,
                        weights=weights, verts=V)
    assert len(src.tris) == len(tris)
    out = list(weights)
    for i in trim:
        out[i] = sl.finish(src.weights_at(V[i]))
    print(f"OUT {obj.name}: {len(trim)} trim vertices follow the shell")
    return out


def bow_weights(obj, vest_name):
    """Knot and loops take the vest's weights under the knot's centre. Each tail vertex copies whichever of
    the vest and the arm skin is nearer, a Gaussian average along the tail evens the switch from vest to
    arm, and the result is blended in from the knot's weights by the distance from the knot."""
    from mathutils.kdtree import KDTree
    V, V1 = sl.world_verts(obj), REST1[obj.name]
    vest = Union([vest_name])
    tail = region_verts(obj, {BOW_TAIL_REGION})
    knot = sorted(region_verts(obj, {BOW_KNOT_REGION}))
    kd = KDTree(len(knot))                     # distances from the knot along the tail: Body Type 1's
    for j, i in enumerate(knot):
        kd.insert(V1[i], j)
    kd.balance()
    # The knot and loops move as one: the vest's weights under the knot's centre. Per-vertex copies bent the
    # knot round the shoulder in arms-up-100 and its slit closed on the tails (12-44 crossings).
    if KNOT_PER_SIDE:
        w_side = {}
        for s in (1, -1):
            kv = [V[i] for i in knot if V[i].x * s > 0]
            w_side[s] = sl.finish(vest.nearest(sum(kv, Vector()) / len(kv))[1])
            print(f"OUT DOR_VestBows knot ({'left' if s > 0 else 'right'}) on the vest's weights "
                  f"{ {b: round(x, 3) for b, x in w_side[s].items()} }")
        knot_w = lambda p: w_side[1 if p.x > 0 else -1]
    else:
        centre = sum((V[i] for i in knot), Vector()) / len(knot)   # both knots: the back of the neck (see KNOT_PER_SIDE)
        w_knot = sl.finish(vest.nearest(centre)[1])
        knot_w = lambda p: w_knot
    out, surface, on_arm = [], {}, 0
    for i, p in enumerate(V):
        out.append(dict(knot_w(p)))
        if i in tail:
            dv, wv = vest.nearest(p)
            arm = SOURCES["armL" if p.x > 0 else "armR"]
            q, _, k, da = arm.tree.find_nearest(p)
            surface[i] = sl.finish(sl.interp(q, arm.tris[k], arm.verts, arm.weights) if da < dv else wv)
            on_arm += da < dv
    # Smooth the surface choice along the tail first, then blend it in from the knot, so a tail leaves the
    # knot with exactly the knot's weights (smoothing after the blend pulled arm weights into the knot's
    # slit, and the knot and tails crossed in arms-up-100).
    tail = sorted(tail)
    smoothed = sl.spatial_smooth([V1[i] for i in tail], [surface[i] for i in tail], TAIL_SIGMA)
    for i, ws in zip(tail, smoothed):
        t = sl.smooth((kd.find(V1[i])[2] - TAIL_FROM_KNOT[0]) / (TAIL_FROM_KNOT[1] - TAIL_FROM_KNOT[0]))
        out[i] = sl.finish(sl.add(sl.add({}, out[i], 1.0 - t), ws, t))
    print(f"OUT DOR_VestBows tails: {on_arm} of {len(tail)} vertices nearer the arm than the vest")
    return out


def thigh_bow_weights(obj, stocking_name):
    """Band, knot and loops copy the stocking's weights at the nearest point; each tail takes the stocking's
    weights under its own knot's centre (left and right knots apart)."""
    V = sl.world_verts(obj)
    u = Union([stocking_name])
    out = [sl.finish(u.nearest(p)[1]) for p in V]
    tail = region_verts(obj, {BOW_TAIL_REGION})
    knot = region_verts(obj, {BOW_KNOT_REGION})
    for side in (1, -1):
        kv = [V[i] for i in knot if V[i].x * side > 0]
        w_knot = sl.finish(u.nearest(sum(kv, Vector()) / len(kv))[1])
        for i in tail:
            if V[i].x * side > 0:
                out[i] = dict(w_knot)
        print(f"OUT DOR_StockingBows tails ({'left' if side > 0 else 'right'}) on the knot's weights "
              f"{ {b: round(x, 3) for b, x in w_knot.items()} }")
    return out


# ------------------------------------------------------------------ weights per piece, bound in order
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
results = {}
for name, (kind, src) in PIECES.items():
    if ONLY is not None and name not in ONLY:
        continue
    obj = bpy.data.objects[name]
    V = sl.world_verts(obj)
    if kind == "body":
        w = [body_weights(p, src) for p in V]
        if name in SMOOTH:
            w = smooth_weights(obj, w, *SMOOTH[name])
        if name in TRIM_FOLLOWS_SHELL:
            w = trim_follows_shell(obj, w, *TRIM_FOLLOWS_SHELL[name])
    elif kind == "follow":
        u = Union(src)
        if name in ONE_WEIGHT:
            c = sum(V, Vector()) / len(V)
            w = [sl.finish(u.nearest(c)[1]) for _ in V]
            print(f"OUT {name}: one weight set, the source's under its centre {dict(sorted(w[0].items()))}")
        elif name in ONE_WEIGHT_EACH:
            parts = loose_parts(obj)
            w = [None] * len(V)
            for part in parts:
                ws = sl.finish(u.nearest(sum((V[i] for i in part), Vector()) / len(part))[1])
                for i in part:
                    w[i] = dict(ws)
            print(f"OUT {name}: {len(parts)} loose parts, each on the source's weights under its centre")
        else:
            w = [sl.finish(u.nearest(p)[1]) for p in V]
    elif kind == "frill":
        u = Union([src])
        so = bpy.data.objects[src]                 # the blend's distance off the shorts: Body Type 1's
        so.data.calc_loop_triangles()
        tree1 = BVHTree.FromPolygons(REST1[src], [tuple(t.vertices) for t in so.data.loop_triangles],
                                     all_triangles=True)
        w = []
        for p, p1 in zip(V, REST1[name]):
            ws = u.nearest(p)[1]
            d = tree1.find_nearest(p1)[3]
            t = sl.smooth((d - FRILL_BLEND[0]) / (FRILL_BLEND[1] - FRILL_BLEND[0]))
            w.append(sl.finish(sl.add(sl.add({}, ws, 1.0 - t), body_weights(p, "leg"), t) if t > 0 else ws))
    elif kind == "drape":
        top, under = Union([src[0]]), Union(src[1])
        w, near = [], 0
        for p in V:
            wt = top.nearest(p)[1]
            d, wu = under.nearest(p)
            t = sl.smooth((d - DRAPE_BLEND[0]) / (DRAPE_BLEND[1] - DRAPE_BLEND[0]))
            near += t < 1
            w.append(sl.finish(sl.add(sl.add({}, wu, 1.0 - t), wt, t)) if t < 1 else sl.finish(wt))
        print(f"OUT {name}: {near} of {len(V)} vertices within {DRAPE_BLEND[1] * 1000:.0f} mm of what it hangs over")
    elif kind == "bow":
        w = bow_weights(obj, src)
    elif kind == "thighbow":
        w = thigh_bow_weights(obj, src)
    results[name] = w
    sl.bind(obj, rig, w)
    print("OUT", sl.summary(obj, w)[:240])

if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
