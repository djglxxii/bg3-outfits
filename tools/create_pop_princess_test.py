"""Pop Princess Outfit, rough test build 1.0.0.5 (2026-12-02): a stand-in pleated skirt and the briefs, not the item's art.

1.0.0.5: the user's run screenshots of 1.0.0.3 yellow circled white slivers at the back centre of the seat and a dark
notch at her right front hip with that knee up, and asked "can the skirt material be made thicker? Could part of the
problem we're experiencing is making it paper thin?" Reproduced in the run: both are the skirt crossing itself (the leg-
weighted lower front rides up over the held part as the thigh lifts 80 degrees; the two legs' pleats cross at the back
centre); the thong never comes out; 1.0.0.3's skin at the front hip is gone on 1.0.0.4's weights. Wider shared middles
(4-8 cm) and a longer turn into the legs moved the crossings, didn't remove them (projects/pop-princess/review/
fold-variants*.json). A single sheet on the two-sided shader shows its own back where it folds (Hello Owlie's shards,
handbook 2026-11-30). Both items wear 1.0.0.4's skirt and weights:
- A (yellow): one sheet, two-sided, as 1.0.0.4;
- B (blue): 3 mm thick (pl.thicken: a lining inside, the top and hem closed), one-sided (`CHAR_BASE_AlphaTest`, the
  briefs kept two-sided).

The note on 1.0.0.4:

1.0.0.4: of 1.0.0.3 the user picked yellow (the pleats follow the legs), but "there is skin clipping around the waist area
and butt crack area" and "you can clearly see the missing upper legs so that's not going to work". Measured: hiding the
leg bought almost nothing in the run (4 mm with it, 8 without), while the held part's 35 mm smoothing let the skin
through at the waist (4 mm in the run). So one item, yellow, nothing hidden (no `Thighs` mask, no skin piece), and the
held part on the body's own weights, smoothed 8 mm, the middle shared within 3 cm (TOP_SIGMA, TOP_MID) [mine]:
measured 0 mm at the waist in the walk and run.

The note on 1.0.0.3:

1.0.0.3: test 1.0.0.2's B was "perfect in shape and how it holds to the body", but the thong's string showed through
behind (it stood 3.4-4.6 mm off the skin, the skirt 2 mm) and the legs came through in the run; the fix must not push the
skirt away. The user: "let's see 1 and 2 in a test skirts. And I agree just remove the underwear straps". Both items now
wear B's close shape, held, with the thong cut below TRIM (the strings under the skirt are never seen) and the thighs
hidden down to the hem (CUT chosen so no hidden face reaches below the hem). They differ in one thing:
- A (yellow): toward the hem each pleat follows its thigh (pl.weights_pleats), the middle shared within 2 cm;
- B (blue): 1.0.0.2's B weights (pl.weights_skinned).

The rest of this note is 1.0.0.2's:

Test 1.0.0.1 (a painted bell, three cloths) was seen in game: yellow's cloth picked, but "too puffed out from the body.
there's a noticeable gap in the waistband area with the skin ... should fall naturally from the waistline down onto the
upper legs but the skirt itself is of a thicker material"; then a photo of a snug low-rise pleated mini
(projects/pop-princess/reference/source/skirt-fit.png) and "what we're going for is a very short skirt with has pleats":
white, plain, the hem 8 cm below the crotch (z 0.88). docs/validation.md, "Pop Princess rough test 1.0.0.1".

The shape (tools/pop_princess_lib.py, fit_tables): a waistband 2 mm off the skin, cloth hung from it over the hips and
thighs, opening by FLARE at the hem; 32 knife pleats on it (pleat_columns, pleated_grid), all turned one way, PLEAT_DEPTH
deep at the hem and nearly closed at the waistband [mine, from the photo]. Two items, one question: does it move?
- A (yellow): the hem moves, on the cloth the user picked in 1.0.0.1 (the Sock Hop dress's settings, no wind). Simulated
  cloth rests on the body's colliders (references/cloth.md §1), so it is drawn on them: held down to where it clears
  them (z 1.02-1.05), then free to the hem. Its colliders are the Sock Hop dress's (arms and hands).
- B (blue): held to the body all the way, as the Dragon Officer tunic's short skirt (passed in game): the close shape,
  the skin's weights smoothed 35 mm, the middle shared between the legs within 5 cm of the centre line.
Both hide `Thighs` and draw it back as a skin piece on the wearer's own skin (references/skinning.md, "Short skinned
skirts"; tools/create_dragon_officer_thighs.py): below CUT, the seat behind the hip joints (the thong leaves it bare), and
anything above the waistband. Hidden: the front and sides of the hips and thighs between CUT and the waistband, under the
skirt. The briefs are the elves' own thong, its lower half, white (Larian geometry: the test GLBs are git-ignored).

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/create_pop_princess_test.py -- [--measure] [--export]

--measure poses both skirts in the game's loops (as tools/pop_princess_skirt_blockout.py) and counts only the body that
stays drawn. Nothing is saved to the workbench. Coordinates are Blender's (x her left, y front, z up, metres).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import pop_princess_lib as pl  # noqa: E402

pl.HEM = 0.88                        # the user, 2026-12-02: 8 cm below the crotch (z 0.96)
import meshlib as ml  # noqa: E402
from texlib import CONES, cone_weight, lin, write_png  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
N_PLEATS, STEPS = 32, 3              # pleats round the hem, segments up each face [mine, from the photo]
PLEAT_DEPTH = 0.012                  # m at the hem [mine]
FLARE = 0.010                        # m at the hem over the drape: roots 1.7 cm, creases 2.9 off the thigh's side [mine]
UP, BELOW = 6, 10                    # A: held rows to the edge; free rows to the hem
LEGS = 0.30                          # A: the thighs' share at the hem (the 1.0.0.1 test's) [example]
THIGHS = 185
SIZE = 512
ELF = ROOT / "reference/game/vanilla/underwear/HUM_F_CLT_Elves_Underwear_A.gltf"
MASKS = ["Thighs", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"]
YELLOW = {"AnimDriveSpringForce": 100, "StiffnessFrequency": 100, "Damping": [0.10] * 3, "LinearStiffness": 5,
          "AnimDriveDampingForce": 500}                       # 1.0.0.1's A, picked; projects/sock-hop-dress/art/cloth.json
TRIM = 1.03                          # the thong keeps only what lies below this: its strings sit under the skirt [mine]
TOP_SIGMA, TOP_MID = 0.008, 0.03     # the held part's smoothing and shared middle (1.0.0.4) [mine, measured]
THICK = 0.003                        # B: the skirt's thickness, a lining inside the outside (1.0.0.5) [mine]
VARIANTS = {"pop-princess-test-a": dict(cloth=None, colour=(.86, .68, .18), weights="pleats", hide=False, thick=0.0),
            "pop-princess-test-b": dict(cloth=None, colour=(.22, .42, .78), weights="pleats", hide=False, thick=THICK)}
if OPT.get("variants"):
    VARIANTS = {k: v for k, v in VARIANTS.items() if k[-1] in OPT["variants"]}

scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
WBV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
kd = KDTree(len(WBV))
for i, v in enumerate(WBV):
    kd.insert(Vector(v), i)
kd.balance()
to_wb = np.array([kd.find(Vector(p))[1] for p in pl.BV])        # glTF order -> workbench order
assert np.abs(WBV[to_wb] - pl.BV).max() < 1e-4, "the workbench body is not the glTF body"
GROUPS = [g.name for g in body.vertex_groups]


def attach(o):
    """Parent to the workbench rig with an Armature modifier on it."""
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    mods = [m for m in o.modifiers if m.type == "ARMATURE"]
    m = mods[0] if mods else o.modifiers.new("Armature", "ARMATURE")
    m.object = rig
    for extra in mods[1:]:
        o.modifiers.remove(extra)


def set_weights(o, W, names):
    W = np.array(W, float)
    W[W < 0.004] = 0
    order = np.argsort(-W, axis=1)
    for i in range(len(W)):
        W[i, order[i, 4:]] = 0
    W /= W.sum(1, keepdims=True)
    for j, n in enumerate(names):
        sel = np.flatnonzero(W[:, j] > 0)
        if len(sel):
            vg = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
            for i in sel:
                vg.add([int(i)], float(W[i, j]), "REPLACE")
    attach(o)


# --- the skirts --------------------------------------------------------------------------------------------------------
angles, cols = pl.pleat_columns(N_PLEATS, STEPS, start=math.pi / 2)    # a root at the centre front [mine]
zs, T, info = pl.fit_tables(angles, flare=FLARE)


def depth(z):
    return 0.002 + (PLEAT_DEPTH - 0.002) * float(pl.ss(1.10, pl.HEM, z))   # 2 mm at the band, so no wall is flat


SKIRTS = {}
P, F, free, grid, rise = pl.pleated_grid(zs, T["close"], angles, cols, depth)
SKIRTS["pop-princess-test-a"] = dict(P=P, F=F, free=free, W=pl.weights_pleats(
    P, len(cols), STEPS, top_sigma=float(OPT.get("top-sigma", TOP_SIGMA)), top_mid=float(OPT.get("top-mid", TOP_MID))))
# B: the same skirt and weights, 3 mm thick and drawn one-sided (the user, 2026-12-02: "can the skirt material be made
# thicker? Could part of the problem we're experiencing is making it paper thin?")
P2, F2, src, lining = pl.thicken(P, F, cols, rise, depth, THICK)
SKIRTS["pop-princess-test-b"] = dict(P=P2, F=F2, free=free[src], W=SKIRTS["pop-princess-test-a"]["W"][src], src=src)
print(f"OUT B: {sum(len(f) - 2 for f in F2)} triangles in the skirt, A {len(F) * 2}")
legs = [n for n, b in zip(pl.NAMES, pl.LEG_BONES) if b]
hem = np.arange(len(P)) >= len(P) - len(cols)
print(f"OUT leg bones: {legs}; the hem: {np.mean(SKIRTS['pop-princess-test-a']['W'][hem][:, pl.LEG_BONES].sum(1)) * 100:.0f}% "
      f"on the legs (both)")
front, back = int(np.argmin(np.abs(angles - math.pi / 2))), int(np.argmin(np.abs(angles - 3 * math.pi / 2)))
print(f"OUT hem z {pl.HEM}; {len(cols)} columns ({N_PLEATS} pleats)")
for z in (1.155, 1.10, 1.00, 0.95, 0.90, pl.HEM):
    i = int(np.argmin(abs(zs - z)))
    side = int(np.argmin(np.abs((angles + np.pi) % (2 * np.pi) - np.pi)))      # her left side, angle 0
    for key, name in (("close", "B"), ("on colliders", "A")):
        R = T[key][i]
        Q = np.c_[R * np.cos(angles), pl.AXIS_Y + R * np.sin(angles)]
        off = [(R[k] - info["skin"][i, k]) * 100 for k in (side, front, back)]
        print(f"OUT z {z:.3f} {name}: roots {np.ptp(Q[:, 0]) * 100:.1f} x {np.ptp(Q[:, 1]) * 100:.1f} cm; off the skin: "
              f"side {off[0]:.1f}, front {off[1]:.1f}, back {off[2]:.1f} cm (creases +{depth(z) * 100:.1f})")


def build_skirt(slug):
    s = SKIRTS[slug]
    P, F, free = s["P"], s["F"], s["free"]
    n = len(cols)
    me = bpy.data.meshes.new("PPT_Skirt")
    me.from_pydata([tuple(map(float, p)) for p in P], [], F)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("PPT_Skirt", me)
    scene.collection.objects.link(o)
    uv = me.uv_layers.new(name="UVMap")
    src = s.get("src", np.arange(len(P)))       # a thick skirt's lining points come from the outside's (pl.thicken)
    N0 = int(src.max()) + 1
    for poly in me.polygons:
        lin = [me.loops[li].vertex_index >= N0 for li in poly.loop_indices]
        kind = "lining" if all(lin) else ("band" if any(lin) else "out")
        cs = [src[me.loops[li].vertex_index] % n for li in poly.loop_indices]
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            sv = src[vi]
            c = sv % n
            u = 1.0 if (c == 0 and max(cs) > n // 2) else c / n
            v = .30 + .68 * (P[sv][2] - pl.HEM) / (pl.TOPZ - pl.HEM)
            if kind == "lining":
                u = 1 - u                                # mirrored, so its reversed faces wind as the outside's
            elif kind == "band" and vi >= N0:
                v += .006 if sv // n == 0 else -.006     # the band: a strip past the outside's edge
            elif len({src[me.loops[x].vertex_index] // n for x in poly.loop_indices}) == 1 and cols[c][1] >= 1:
                v += -.004 if sv // n == 0 else .004     # a fold closed under its crease: the crease inside the edge
            uv.data[li].uv = (.02 + .96 * u, v)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    col = np.zeros((len(me.loops), 4), np.float32)
    col[:, 0], col[:, 3] = free.astype(float)[vi], 1
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", col.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find("Col")
    set_weights(o, s["W"], pl.NAMES)
    print(f"OUT {slug} skirt: {len(P)} vertices, {len(F)} quads, {int(free.sum())} free")
    return o


# --- the skin piece ----------------------------------------------------------------------------------------------------
CODES = ml.body_region_codes(body, THIGHS)
region = np.abs(CODES - THIGHS) <= 2
hipy = float((pl.G @ pl.skel.bind["Hip_L"][:3, 3])[1])
print(f"OUT Thighs region: {int(region.sum())} vertices, z {WBV[region, 2].min():.3f}..{WBV[region, 2].max():.3f}; "
      f"hip joints at y {hipy:.3f}")


def hidden_mask(cut):
    """Workbench vertices the item hides and doesn't draw back: Thighs, between the cut and the waistband, in front of
    the hip joints."""
    return region & (WBV[:, 2] >= cut) & (WBV[:, 1] >= hipy) & (WBV[:, 2] <= pl.TOPZ - 0.01)


def bind_skin(o, W):
    set_weights(o, W, GROUPS)


# the cut: as low as it goes with no hidden face reaching below the hem (a hole under it otherwise)
POLYS = [list(p.vertices) for p in body.data.polygons]


def lowest_hidden(cut):
    h = hidden_mask(cut)
    zs_ = [WBV[f, 2].min() for f in POLYS if region[f].all() and h[f].any()]
    return min(zs_) if zs_ else 9.0


CUT = next(c for c in np.arange(pl.HEM, pl.HEM + 0.06, 0.0025) if lowest_hidden(c) >= pl.HEM + 0.003)
if OPT.get("cut", "auto") == "none":
    CUT = 9.0                                                    # nothing hidden
elif OPT.get("cut", "auto") != "auto":
    CUT = float(OPT["cut"])
for v in VARIANTS.values():
    v["cut"] = float(CUT)
print(f"OUT cut {CUT:.4f}: the lowest hidden face reaches z {lowest_hidden(CUT):.4f} (hem {pl.HEM})")


PLANE = pl.HEM + 0.004                # the skin piece's front is sliced flat here, under the hem [mine]
if OPT.get("plane") == "none":
    PLANE = 9.0


def build_skin(cut):
    """The skin piece from whole faces below `cut`, then its front (before the hip joints) sliced flat at PLANE, so the
    thigh under the skirt is drawn only below the hem."""
    code = CODES.copy()
    code[hidden_mask(cut)] = 0
    o, P0, P1, inf = ml.skin_piece(body, "PPT_Skin", (THIGHS,), bind_skin, codes=code)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    front = [f for f in bm.faces if f.calc_center_median().y >= hipy]
    geom = front + list({e for f in front for e in f.edges}) + list({v for f in front for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, PLANE), plane_no=(0, 0, 1))
    kill = [f for f in bm.faces if f.calc_center_median().y >= hipy and f.calc_center_median().z > PLANE]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    unweighted = sum(1 for v in o.data.vertices if sum(g.weight for g in v.groups) < 0.99)
    zf = [v.co.z for v in o.data.vertices if v.co.y >= hipy]
    print(f"OUT skin piece (cut {cut:.4f}, front sliced at {PLANE:.3f}): {len(o.data.vertices)} vertices, "
          f"{len(o.data.polygons)} triangles; front up to z {max(zf):.4f}; {unweighted} vertices short of full weight")
    return o


# --- the briefs: the elves' underwear, its lower half ------------------------------------------------------------------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ELF))
new = [o for o in bpy.data.objects if o not in before]
uw = next(o for o in new if o.type == "MESH" and o.name.startswith("HUM_F_CLT_Elves_Underwear_A_Mesh") and "LOD" not in o.name)
mw = uw.matrix_world.copy()
uw.data.transform(mw)
uw.parent = None
uw.matrix_world = Matrix.Identity(4)
for o in new:
    if o is not uw:
        bpy.data.objects.remove(o, do_unlink=True)
bm = bmesh.new()
bm.from_mesh(uw.data)
seen, parts = set(), []
for f0 in bm.faces:
    if f0.index in seen:
        continue
    stack, part = [f0], []
    seen.add(f0.index)
    while stack:
        f = stack.pop()
        part.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen:
                    seen.add(g.index)
                    stack.append(g)
    parts.append(part)
lows = [min(v.co.z for f in part for v in f.verts) for part in parts]
bmesh.ops.delete(bm, geom=[f for part, z0 in zip(parts, lows) if z0 > 1.15 for f in part], context="FACES")
bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.co.z > TRIM for v in f.verts)], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(uw.data)
bm.free()
print(f"OUT briefs: {sum(z0 <= 1.15 for z0 in lows)} of {len(parts)} pieces kept, cut at z {TRIM}: "
      f"{len(uw.data.vertices)} vertices, z {min(v.co.z for v in uw.data.vertices):.3f}..{max(v.co.z for v in uw.data.vertices):.3f}")
for a_ in list(uw.data.color_attributes):
    uw.data.color_attributes.remove(a_)
keep = uw.data.uv_layers.active
for layer in [l for l in uw.data.uv_layers if l != keep]:
    uw.data.uv_layers.remove(layer)
keep.name = "UVMap"
for d in keep.data:                                              # squeezed into the white block (v .02-.26) [mine]
    u, v = min(max(d.uv[0], 0), 1), min(max(d.uv[1], 0), 1)
    d.uv = (.36 + .26 * u, .02 + .24 * v)
uw.name = uw.data.name = "PPT_Briefs"
attach(uw)

# --- measure -----------------------------------------------------------------------------------------------------------
if "--measure" in ARGS:
    import anim_poses as ap
    BPg, BW, G, hand, arm = pl.BPg, pl.BW, pl.G, pl.hand, pl.arm
    seat = (~arm) & (pl.BV[:, 2] > 0.86) & (pl.BV[:, 2] < 1.08) & (pl.BV[:, 1] < hipy) & (np.abs(pl.BV[:, 0]) < 0.18)
    cam = {"40 down": Vector((0, -math.cos(math.radians(40)), math.sin(math.radians(40)))), "level": Vector((0, -1, 0))}
    LOOPS = [("HUM_F", "IDLE_Still_Peace_01"), ("HUM_F", "LOCO_Walk_F_Peace_01"), ("HUM_F", "LOCO_Run_F_Peace_01"),
             ("HUM_F", "LOCO_Sprint_F_Combat_01"), ("HUM_F", "LOCO_Sneak_F_Combat_01"),
             ("HUM_F", "STAT_Sneak_Combat_01_Loop"), ("ELF_F", "IDLE_Still_Peace_01"), ("ELF_F", "LOCO_Walk_F_Peace_01"),
             ("ELF_F", "LOCO_Run_F_Peace_01")]
    region_g, hidden_g = region[to_wb], hidden_mask(CUT)[to_wb]
    BFg = pl.BF
    # inside or outside is judged against the whole body (no arms); a point counts only where that spot is drawn: not
    # hidden by the item, or the skin piece's front below PLANE
    near_f = BFg[~arm[BFg].any(1) & (pl.BV[BFg][:, :, 2].max(1) < 1.30)]
    hid = region_g[near_f].all(1) & (hidden_g[near_f].any(1) | ((pl.BV[near_f][:, :, 1].mean(1) >= hipy)
                                                               & (pl.BV[near_f][:, :, 2].max(1) > PLANE)))
    drawn_flag = ~hid
    print(f"OUT measure: {len(near_f)} body triangles (no arms, below z 1.30), {int(drawn_flag.sum())} drawn")

    def measure(deltas, s):
        """The skirt where it lies inside the drawn body (the body showing through it), the hands inside the skirt, and the
        bare seat seen from behind."""
        Bp = pl.skin(BPg, BW, deltas) @ G.T
        Sp = pl.skin(s["P"] @ G, s["W"], deltas) @ G.T
        TB = BVHTree.FromPolygons([tuple(v) for v in Bp], [tuple(f) for f in near_f])
        res = {"in": 0.0, "in_n": 0, "hand": 0.0, **{"zone " + z: 0.0 for z in ZONES}}
        for k, p in enumerate(Sp):
            loc, nrm, idx, dist = TB.find_nearest(Vector(p))
            if loc is not None and drawn_flag[idx] and (Vector(p) - loc).dot(nrm) < 0:
                res["in"] = max(res["in"], dist)
                res["in_n"] += dist > 0.003
                zk = "zone " + zone_of[k]
                res[zk] = max(res[zk], dist)
        TS = BVHTree.FromPolygons([tuple(v) for v in Sp], s["F"])
        root = G @ (deltas["Root_M"] @ pl.skel.bind["Root_M"])[:3, 3]
        for i in np.flatnonzero(hand):
            p = Bp[i]
            u = np.r_[p[:2] - root[:2], 0]
            u /= max(np.linalg.norm(u), 1e-6)
            out = TS.ray_cast(Vector(p), Vector(u), 1.0)
            if out[0] is not None and p[2] < Sp[:, 2].max() and p[2] > Sp[:, 2].min():
                res["hand"] = max(res["hand"], out[3])
        sv = np.flatnonzero(seat)
        for name, d in cam.items():
            res["seat " + name] = sum(TS.ray_cast(Vector(Bp[i]), d, 2.0)[0] is None for i in sv) / len(sv)
        return res

    ZONES = ("waist", "seat", "hips", "front thigh", "back thigh")

    def zones(P):
        out = []
        for x, y, z in P:
            if z > 1.08:
                out.append("waist")
            elif z > 0.95:
                out.append("seat" if y < -0.02 and abs(x) < 0.09 else "hips")
            else:
                out.append("back thigh" if y < 0 else "front thigh")
        return out

    if OPT.get("only"):
        SKIRTS = {k: v for k, v in SKIRTS.items() if k.endswith(OPT["only"])}
    zone_of = zones(next(iter(SKIRTS.values()))["P"])
    print(f"OUT measure: cut {CUT}, front plane {PLANE}")
    rest = {slug: measure({n: np.eye(4) for n in pl.NAMES}, s) for slug, s in SKIRTS.items()}
    for slug, r in rest.items():
        print(f"OUT rest {slug[-1].upper()}: {r['in_n']} skirt points inside the drawn body, worst {r['in'] * 1000:.1f} mm")
    report = {}
    for rig_name, loop in LOOPS:
        path = next((p for d in ("reference/game/anims", "reference/game/anims-bulk/dae")
                     for p in [ROOT / d / f"{rig_name}_Rig_DFLT_{loop}.dae"] if p.is_file()), None)
        an = ap.Animation(path)
        times = np.arange(0, an.length + 1e-9, 1 / 30)
        if len(times) > 90:
            times = np.linspace(0, an.length, 90)
        deltas = [ap.world_deltas(pl.skel, an, t) for t in times]
        for slug, s in SKIRTS.items():
            rs = [measure(d, s) for d in deltas]
            r = {"frames": len(rs), "inside_mm": max(x["in"] for x in rs) * 1000,
                 "inside_frames": sum(x["in_n"] > 0 for x in rs), "inside_points_worst": max(x["in_n"] for x in rs),
                 "hand_mm": max(x["hand"] for x in rs) * 1000,
                 "seat40": max(x["seat 40 down"] for x in rs) * 100, "seat_level": max(x["seat level"] for x in rs) * 100,
                 **{"zone " + z: max(x["zone " + z] for x in rs) * 1000 for z in ZONES}}
            report[f"{rig_name} {loop} | {slug[-1].upper()}"] = r
            print(f"OUT {rig_name} {loop[:22]:22s} {slug[-1].upper()}: drawn body through the skirt in {r['inside_frames']}/"
                  f"{r['frames']} frames, worst {r['inside_mm']:4.0f} mm, {r['inside_points_worst']} skirt points; hands "
                  f"{r['hand_mm']:3.0f} mm in; seat bare 40 down {r['seat40']:3.0f}%, level {r['seat_level']:3.0f}%; by zone (mm): "
                  + ", ".join(f"{z} {r['zone ' + z]:.0f}" for z in ZONES), flush=True)
    (ROOT / f"projects/pop-princess/review/skirt-test-measure-{OPT.get('tag', 'last')}.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")

# --- export ------------------------------------------------------------------------------------------------------------
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)


def textures(slug, colour):
    tex = ROOT / "projects" / slug / "art/textures"
    tex.mkdir(parents=True, exist_ok=True)
    bm_, nm, pm, msk = (np.zeros((SIZE, SIZE, 4), np.float32) for _ in range(4))
    nm[:] = (.5, .5, 1, 1)
    bm_[:], pm[:], msk[:] = (.62, .62, .62, 1), (0, .8, 1, 1), (*CONES["Cloth_Primary"], 1)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE] / SIZE                       # rows from the bottom: v
    cell = np.array([.96 / 42, .68 / 9])
    u, v = (xx - .02) / cell[0], (yy - .30) / cell[1]
    u = u + .5 * (np.floor(v) % 2)
    dot = ((u % 1 - .5) ** 2 / .12 + (v % 1 - .5) ** 2 / .08 < 1) & (yy > .295)
    bm_[dot, :3] = .95
    bm_[yy < .28, :3], pm[yy < .28, 1] = .90, .9                   # the briefs' block
    msk[yy < .28, :3] = CONES["Cloth_Secondary"]
    bm_[8:42, 462:496, 3] = 0                                      # unused texels see-through: the alpha-tested shader needs some
    colors = {}
    for dye, tone, target in (("Cloth_Primary", .62, colour), ("Cloth_Secondary", .90, (.93, .93, .93))):
        colors[dye] = [round(float(x), 4) for x in np.clip(lin(np.array(target)) / (lin(tone) * cone_weight(CONES[dye])), 0, 1)]
    for n, arr in (("BM", bm_), ("NM", nm), ("PM", pm), ("MSK", msk)):
        write_png(tex / (n + ".png"), arr)
    return colors


def export(slug, var):
    project = ROOT / "projects" / slug
    module = json.loads((project / "outfit.json").read_text(encoding="utf-8"))["module"]
    skirt = build_skirt(slug)
    skin = build_skin(var["cut"]) if var["hide"] else None
    mat = bpy.data.materials.get("PPT_Export") or bpy.data.materials.new("PPT_Export")
    main = bpy.context.window.scene
    joined = []
    parts = [(uw, "Body", False), (skirt, "Skirt", var["cloth"] is not None)] + ([(skin, "Skin", False)] if skin else [])
    for src, ending, is_cloth in parts:
        o = src.copy()
        o.data = src.data.copy()
        main.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.name = o.data.name = f"HUM_F_ARM_{module}_{ending}"
        lp = o.data.ls_properties
        lp.cloth, lp.rigid, lp.lod, lp.lod_distance, lp.export_order = is_cloth, False, 0, 0.0, len(joined) + 1
        joined.append(o)
    ex = bpy.data.scenes.new("Export_" + module)
    for o in joined:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        ex.collection.objects.link(o)
    ex.collection.objects.link(rig)
    bpy.context.window.scene = ex
    for o in ex.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined[0]
    lp = ex.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"HUM_F_{module}_Rig", False, 3
    review = project / "review"
    review.mkdir(parents=True, exist_ok=True)
    for o, ending in zip(joined[:2], ("Body", "Skirt")):
        data = ns["check"](o.name, poses=False, cloth=ending == "Skirt" and var["cloth"] is not None)
        print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
        (review / f"export-check-{ending.lower()}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            print(f"OUT {o.name}: check_garment FAIL {[c.get('name') for c in fails]}")
    out = project / "art/mesh/HUM_F.glb"
    out.parent.mkdir(parents=True, exist_ok=True)
    assert bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_materials="NONE", use_selection=True,
                                     use_active_scene=True, export_tangents=True, export_animations=False,
                                     export_vertex_color="ACTIVE") == {"FINISHED"}
    blob = out.read_bytes()
    g = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    print("OUT", slug, [(m["name"], g["accessors"][m["primitives"][0]["attributes"]["POSITION"]]["count"],
                         g["accessors"][m["primitives"][0]["indices"]]["count"] // 3, "COLOR_0" in m["primitives"][0]["attributes"])
                        for m in g["meshes"]])
    bpy.context.window.scene = main
    for o in [x for x in (skirt, skin) if x]:
        bpy.data.objects.remove(o, do_unlink=True)
    colors = textures(slug, var["colour"])
    shading = ({"shader": "CHAR_BASE_AlphaTest", "two_sided_suffix": "_Body"} if var.get("thick")    # the briefs stay 2S
               else {"shader": "CHAR_BASE_AlphaTest_2S"})
    (project / "art/material.json").write_text(json.dumps({**shading, "normal_encoding": "bg3-ag",
                                                           "mask_slots": MASKS if var["hide"] else MASKS[1:],
                                                           **({"skin_suffix": "_Skin"} if var["hide"] else {}), "colors": colors},
                                                          indent=2) + "\n", encoding="utf-8")
    for name in ("cloth.json", "cloth_collider.json"):
        (project / "art" / name).unlink(missing_ok=True)
    if var["cloth"] is not None:
        (project / "art/cloth.json").write_text(json.dumps({"meshes": {"Skirt": var["cloth"]}}, indent=2) + "\n", encoding="utf-8")
        (project / "art/cloth_collider.json").write_bytes((ROOT / "projects/sock-hop-dress/art/cloth_collider.json").read_bytes())


if "--export" in ARGS:
    for slug, var in VARIANTS.items():
        export(slug, var)
