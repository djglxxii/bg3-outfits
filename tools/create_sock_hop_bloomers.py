"""Sock Hop Outfit: the dress's white bloomers and the thigh skin piece under them, for HUM_F (camp body item,
projects/sock-hop-dress). Stage 3e.

The rough test settled what goes under the skirt (docs/validation.md, Sock Hop 1.0.0.3; the method:
.claude/skills/bg3-outfit-blender/references/cloth.md §8): the body's `Thighs` region is hidden, the thighs come back as a skin
piece (the body's own faces below z .87) and the hips as bloomers, a copy of the same surface just off it, whose weights lean
half on the thigh so that they stay inside the game's cloth colliders in every crouch and the skirt never shows them through
it. In game nothing came through ("I can see no noticable clipping"). These are those bloomers, made a garment [mine]:
- the leg opening cut level at z LEG_EDGE (the test's ran along the body's triangles), turned under as an elastic edge with
  a facing inside, so it reads from below with a one-sided shader;
- a little fullness in the leg, gathered into that edge: up to PUFF more round the thigh, none where it faces the other. The game's
  colliders cover the bare thigh by 13 mm or more in all 17 animations measured; the bloomers there stand at most 6 mm off it.
- the rest as the test: 2.5 mm off over the thigh piece and 0.5 mm above it; inside the skin from z 1.035 to 1.07 (the
  colliders lie 2 mm off the waist, and the body is hidden there); back on the skin at the region's top edge (z 1.132).
The weights (stage 4) are the test's: the body's, half moved to the thigh bone over z .87-1.06 at the outer and rear.

The body's own triangles are in both pieces, so their GLB is not committed (Larian geometry), as for the rough test.

Objects in SH_DressItem: SH_Bloomers (material SH_Dress, SH_Region 81, its edge's turn and facing 82) and SH_Thigh_Skin (the
body's skin material at the build, `_Skin`; its normals are the body's).

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/create_sock_hop_bloomers.py -- [--save]
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
REPORT = ROOT / "projects/sock-hop-dress/review/stage3-bloomers.json"
MM = ml.MM
COLL, MAT, ATTR = "SH_DressItem", "SH_Dress", "SH_Region"
TAG, TAG_EDGE = 81, 82
BODY = "HUM_F_NKD_Body_A_Mesh"
THIGHS = 185
CUT, LEG_EDGE, WAIST = .870, .800, 1.132     # the thigh piece's top, the bloomers' leg edge and top [the rough test's; mine]
PUFF = 3.5 * MM             # fullness round the thigh [mine: at most 6 mm off the skin, 7 mm inside the colliders]
EDGE_R = 0.9 * MM           # the elastic edge's turn
FACING = 8 * MM             # the facing inside the leg opening [mine]
SNAP = 2 * MM               # body vertices this near the cut move onto it, so no sliver is left
# The front over the mound and groin creases is an envelope on rays from inside the pelvis (close-fitting.md section 3, the
# leotard's crotch_fit): the body's modelled mound stands 13 mm proud of the creases beside it, and those drain into the gap
# between the legs, so smoothing the surface itself half fills them. All of it lies in the hidden Thighs region.
ENV_O = Vector((0, -.01, .99))  # the rays' origin, inside the pelvis behind the mound [mine]
ENV_STEP = math.radians(1.0)
ENV_SIGMA = 30 * MM         # the fit's window: wider than the mound (about 60 mm across), or the fit follows it [mine]
ENV_KEEP = .4               # how much of the mound's rise over the blur the cloth keeps [mine]


def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)



body = bpy.data.objects[BODY]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
MW = body.matrix_world
ROT = MW.to_3x3()
BV = np.array([tuple(MW @ v.co) for v in body.data.vertices])
CODE = ml.body_region_codes(body, THIGHS)
THIGH_V = np.abs(CODE - THIGHS) <= 2
# the body's own smooth normals (its stored corner normals), at any point on it
me_b = body.data
me_b.calc_loop_triangles()
LT = list(me_b.loop_triangles)
LT_V = [[MW @ me_b.vertices[i].co for i in t.vertices] for t in LT]
LT_N = [[(ROT @ Vector(n)).normalized() for n in t.split_normals] for t in LT]
NT = BVHTree.FromPolygons([v for tri in LT_V for v in tri], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(LT))])


def body_normal(p):
    q, _, k, _ = NT.find_nearest(p)
    a, b, c = LT_V[k]
    v0, v1, v2 = b - a, c - a, q - a
    d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01
    w1 = (d11 * d20 - d01 * d21) / den if den else 0.0
    w2 = (d00 * d21 - d01 * d20) / den if den else 0.0
    w0 = 1 - w1 - w2
    return (LT_N[k][0] * w0 + LT_N[k][1] * w1 + LT_N[k][2] * w2).normalized()


def region_piece(keep_face):
    """The body's Thighs faces that pass keep_face(z of their corners), in world space, as a bmesh."""
    bm = bmesh.new()
    bm.from_mesh(me_b)
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        v.co = Vector(BV[v.index])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (all(THIGH_V[v.index] for v in f.verts)
                                                          and keep_face(BV[[v.index for v in f.verts], 2]))], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    return bm


def to_part(bm, tag):
    bm.verts.ensure_lookup_table()
    part = ml.Part()
    part.add([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], [tag] * len(bm.faces))
    return part


# ================================================================================================ the thigh skin piece
bm = region_piece(lambda z: z.max() < CUT)
skin_part = to_part(bm, 0)
bm.free()
obj_skin, tris_skin = ml.make_object("SH_Thigh_Skin", skin_part, COLL, MAT)
obj_skin.data.normals_split_custom_set_from_vertices([tuple(body_normal(v)) for v in skin_part.verts])

# ================================================================================================ the bloomers
bm = region_piece(lambda z: z.max() > LEG_EDGE - .03)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)   # the body's seams are split; a garment is one surface
# her thigh's mesh has a vertex every 17 mm round the leg: twice as many in the band the leg opening is cut from, on her skin
bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if all(v.co.z < LEG_EDGE + .05 for v in e.verts)], cuts=1,
                          use_grid_fill=True)
for v in bm.verts:
    v.co = NT.find_nearest(v.co)[0]
for v in bm.verts:                               # a clean cut: what lies at it moves onto it
    if abs(v.co.z - LEG_EDGE) < SNAP:
        v.co.z = LEG_EDGE
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=Vector((0, 0, LEG_EDGE)),
                       plane_no=Vector((0, 0, 1)), clear_inner=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.verts.ensure_lookup_table()
bm.verts.index_update()
P = np.array([tuple(v.co) for v in bm.verts])
N = np.array([tuple(body_normal(v.co)) for v in bm.verts])
z, ax = P[:, 2], np.abs(P[:, 0])
faces0 = [tuple(v.index for v in f.verts) for f in bm.faces]
E2 = np.array(sorted({tuple(sorted((f[k], f[k - 1]))) for f in faces0 for k in range(len(f))}))
EI = np.r_[E2[:, 0], E2[:, 1]]
EJ = np.r_[E2[:, 1], E2[:, 0]]
deg = np.bincount(EI, minlength=len(P)).astype(float)
# ---- the front's envelope: the skin's distance along rays from ENV_O, blurred (inside the region only) and lifted by
# ENV_KEEP of the skin's local excess over the blur; the body vertices seen from ENV_O move along their rays to it
al = np.arange(math.radians(-40), math.radians(120) + 1e-9, ENV_STEP)
be = np.arange(math.radians(-60), math.radians(60) + 1e-9, ENV_STEP)


def ray_dir(a, b):
    return Vector((math.tan(b), math.cos(a), -math.sin(a))).normalized()


RG = np.full((len(al), len(be)), np.nan)
HP = np.full((len(al), len(be), 3), np.nan)
ND = np.zeros((len(al), len(be)))
for i, a in enumerate(al):
    for j, b in enumerate(be):
        d = ray_dir(a, b)
        loc, nrm, _, dist = NT.ray_cast(ENV_O, d, .2)
        if loc is not None and nrm.dot(d) > .15:                 # skin facing out along the ray, not a wall it grazes
            RG[i, j], HP[i, j], ND[i, j] = dist, tuple(loc), nrm.dot(d)
fin = np.isfinite(RG)
HPn = np.nan_to_num(HP, nan=9.0)
# the pelvis's front and the crotch: not the thighs' fronts, which the rays reach through the thigh, far off and at a slant
# (the vertices' weight ends inside it, so nothing moves at its edges)
# below z .93 and past 12 cm the rays run inside the thigh and leave it far off: at 44 deg down, 24 deg out, the distance
# jumps from 50 to 134 mm
M = (fin & (HPn[..., 1] >= -.035) & (HPn[..., 2] <= 1.04) & (HPn[..., 2] >= .93) & (np.abs(HPn[..., 0]) <= .13)
     & (np.nan_to_num(RG, nan=1.0) <= .12) & (ND >= .3))
r_typ = float(np.median(RG[M]))
sig = ENV_SIGMA / (r_typ * ENV_STEP)
base = ml.local_quadratic(np.where(M, RG, 0.0), M, sig)   # keeps the slopes, at the region's edge too
excess = np.where(M, RG - base, 0.0)
# the mound's rise over the fit, its rim rounded (half the width), ENV_KEEP of it kept; the creases come up to the fit
env_lift = ml.blur_masked(np.maximum(excess, 0.0), M, sig / 2)
ENV = np.where(M, base + ENV_KEEP * env_lift, RG)


def grid_at(grid, a, b):
    fi, fj = (a - al[0]) / ENV_STEP, (b - be[0]) / ENV_STEP
    i0, j0 = int(math.floor(fi)), int(math.floor(fj))
    if not (0 <= i0 < len(al) - 1 and 0 <= j0 < len(be) - 1):
        return None
    ti, tj = fi - i0, fj - j0
    q = grid[i0:i0 + 2, j0:j0 + 2]
    if not np.all(np.isfinite(q)):
        return None
    return float((q[0, 0] * (1 - tj) + q[0, 1] * tj) * (1 - ti) + (q[1, 0] * (1 - tj) + q[1, 1] * tj) * ti)


P_skin = P.copy()
w_env = ss(.085, .06, ax) * ss(-.035, -.01, P[:, 1]) * ss(.94, .955, z) * (1 - ss(1.00, 1.03, z))  # mound, creases from z .955
env_move = np.zeros(len(P))
for k in np.nonzero(w_env > 0)[0]:
    v = Vector(P[k]) - ENV_O
    r_real = v.length
    a, b = math.atan2(-v.z, v.y), math.atan2(v.x, math.hypot(v.y, v.z))
    r_grid, e = grid_at(RG, a, b), grid_at(ENV, a, b)
    if r_grid is None or e is None or abs(r_grid - r_real) > 1.0 * MM:
        continue                                                  # hidden from ENV_O (behind the crotch) or off the grid
    r_new = r_real + w_env[k] * (e - r_real)
    P[k] = tuple(ENV_O + v.normalized() * r_new)
    env_move[k] = r_new - r_real
# the vertices the rays don't reach (the mound's turn under, hidden behind its front) follow their neighbours: the
# envelope's displacement is spread over them (harmonic), so the rim doesn't fold where the front moved back
reached = env_move != 0
free = (w_env > 0) & ~reached
Dp = P - P_skin
for _ in range(60):
    avg = np.zeros_like(Dp)
    np.add.at(avg, EI, Dp[EJ])
    avg /= np.maximum(deg, 1)[:, None]
    Dp[free] = avg[free]
P = P_skin + Dp
out = 2.5 * MM * (1 - ss(.885, .92, z)) + .5 * MM
out -= 4 * MM * ss(1.035, 1.07, z)                        # the colliders lie 2 mm off the waist's skin
out *= 1 - ss(WAIST - .03, WAIST, z)                      # the waist edge stays on the body's
# fullness: round the thigh, gathered into the edge, none where it faces the other thigh (they nearly meet there)
outer = ss(-.3, .2, N[:, 0] * np.sign(P[:, 0]))
puff = PUFF * ss(LEG_EDGE + .004, LEG_EDGE + .03, z) * (1 - ss(.855, .885, z)) * outer
out += puff
Q = P + N * out[:, None]
# Cloth bridges the cleft between the buttocks and the crotch under the mound: there each point is lifted toward its
# neighbours' middle, never in (as the collar over the spine's groove), up to the waist band. Not the inner thighs below
# .87, which face each other.
cleft = ss(.045, .02, ax) * ss(-.01, -.035, P[:, 1]) * ss(.895, .925, z) * (1 - ss(1.06, 1.10, z))
crotch = ss(.05, .03, ax) * ss(-.035, -.01, P[:, 1]) * ss(.905, .93, z) * (1 - ss(.99, 1.02, z))
zone = np.maximum(cleft, crotch)
for _ in range(80):
    avg = np.zeros_like(Q)
    np.add.at(avg, EI, Q[EJ])
    avg /= np.maximum(deg, 1)[:, None]
    lift = ((avg - Q) * N).sum(1)
    Q += N * (np.maximum(lift, 0) * zone * .5)[:, None]
bridged = ((Q - P) * N).sum(1) - out
# the leg openings: the cut's edge loops, in order
edge_vs = [v for v in bm.verts if abs(v.co.z - LEG_EDGE) < 1e-6 and any(e.is_boundary for e in v.link_edges)]
loops, seen = [], set()
for v0 in edge_vs:
    if v0.index in seen:
        continue
    loop, v, prev = [v0.index], v0, None
    seen.add(v0.index)
    while True:
        nxt = [e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) is not prev
               and abs(e.other_vert(v).co.z - LEG_EDGE) < 1e-6]
        if not nxt or nxt[0].index == v0.index:
            break
        prev, v = v, nxt[0]
        loop.append(v.index)
        seen.add(v.index)
    loops.append(loop)
faces = [tuple(v.index for v in f.verts) for f in bm.faces]
bm.free()
part = ml.Part()
part.add([Vector(q) for q in Q], faces, [TAG] * len(faces))
edge_info = []
for loop in loops:
    n_ = len(loop)
    rings = []
    for i in loop:
        n = Vector(N[i])
        t = (Vector((0, 0, 1)) - n * n.z).normalized()            # up the leg, on its surface
        q = Vector(Q[i])
        c = q - n * EDGE_R
        ring = [c + (n * math.cos(th) - t * math.sin(th)) * EDGE_R for th in np.linspace(0, math.pi, 5)[1:]]
        inner = q - n * (2 * EDGE_R)
        off_in = (inner - Vector(P[i])).dot(n)                 # the facing keeps its height off the skin as it goes up
        for h in (FACING / 2, FACING):
            sk = NT.find_nearest(Vector(P[i]) + t * h)[0]
            ring.append(sk + body_normal(sk) * off_in)
        rings.append((ring, c, n))
    base = len(part.verts)
    m = len(rings[0][0])
    V_, F_, T_ = [], [], []
    for ring, _, _ in rings:
        V_ += ring
    for a in range(n_):
        b = (a + 1) % n_
        # the first row joins the loop's own vertices
        cols_a = [loop[a]] + [base + a * m + j for j in range(m)]
        cols_b = [loop[b]] + [base + b * m + j for j in range(m)]
        for j in range(m):
            qd = [cols_a[j], cols_a[j + 1], cols_b[j + 1], cols_b[j]]
            pts = [part.verts[k] if k < base else V_[k - base] for k in qd]
            cen = sum(pts, Vector()) / 4
            if j < 4:
                outward = cen - (rings[a][1] + rings[b][1]) / 2
            else:
                outward = -(rings[a][2] + rings[b][2])
            nv = ml.newell([*pts], [0, 1, 2, 3])
            F_.append(tuple(qd) if nv.dot(outward) >= 0 else tuple(reversed(qd)))
    part.verts += V_
    part.faces += F_
    part.tags += [TAG_EDGE] * len(F_)
    edge_info.append(dict(vertices=n_, girth_mm=round(sum((Vector(Q[loop[k]]) - Vector(Q[loop[k - 1]])).length for k in range(n_)) / MM, 1)))
dropped = ml.tidy(part)
obj_bl, tris_bl = ml.make_object("SH_Bloomers", part, COLL, MAT, tag_attr=ATTR)
for o in (obj_bl, obj_skin):
    o["sh_stage"] = "3e"
print("OUT thigh piece: verts", len(skin_part.verts), "tris", tris_skin)
print("OUT bloomers: verts", len(part.verts), "tris", tris_bl, "tidy", dropped, "leg openings", edge_info)
print("OUT bridged: cleft up to %.1f mm, crotch up to %.1f mm; front envelope (sigma %.1f cells): out up to %.1f mm, in up to "
      "%.1f mm, %d vertices moved" % (1000 * bridged[cleft > .5].max(), 1000 * bridged[crotch > .5].max(), sig,
                                     1000 * env_move.max(), -1000 * env_move.min(), int((env_move != 0).sum())))

# ================================================================================================ the gate
names = ("SH_Bloomers", "SH_Thigh_Skin", "SH_Skirt")
mw = {n_: ml.world_mesh(bpy.data.objects[n_], triangles=True) for n_ in names}
own, between = ml.crossings(mw)
print("OUT self crossings", own, "between", {"%s/%s" % k_: v for k_, v in between.items()})
# against the body's faces that stay drawn (all but Thighs)
bv_all, bf_all = ml.world_mesh(body, triangles=True)
keep = [f for f in bf_all if not all(THIGH_V[i] for i in f)]
SHOWN = BVHTree.FromPolygons(bv_all, keep, all_triangles=True)
cross_body = len(BVHTree.FromPolygons(*mw["SH_Bloomers"], all_triangles=True).overlap(SHOWN))
print("OUT bloomers crossing the drawn body", cross_body)
VB = np.array([tuple(v) for v in mw["SH_Bloomers"][0]])
SKIN_ALL = BVHTree.FromPolygons(bv_all, bf_all, all_triangles=True)
so = ml.skin_offsets([Vector(v) for v in VB], SKIN_ALL)
print("OUT bloomers off the skin mm: min %.2f max %.2f; legs (z<.885) max %.2f" % (so.min(), so.max(), so[VB[:, 2] < .885].max()))
# inside the game's colliders, standing (the poses come with the weights, stage 4: tools/cloth_cover.py)
import anim_poses as ap  # noqa: E402
import cloth_colliders as cc  # noqa: E402
from cloth_cover import margin  # noqa: E402
BODY_BANK = ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans/[PAK]_Female_Body/_merged.lsx"
skel = ap.Skeleton("HUM_F")
spheres = cc.read_bank(BODY_BANK)["36550e8b-4302-b290-954d-626f53ee7c91"]["spheres"]
where = {q_["name"]: ((skel.bind[q_["bone"]] @ np.array([*q_["position"], 1]))[:3], q_["radius"]) for q_ in spheres}
mg = margin(np.c_[VB[:, 0], VB[:, 2], -VB[:, 1]], [(where[a["name"]], where[(b or a)["name"]]) for a, b in cc.capsules(spheres)])
bands = ((.79, .86), (.86, .91), (.91, .96), (.96, 1.01), (1.01, 1.06), (1.06, 1.14))
rest = {f"{lo:.2f}-{hi:.2f}": round(1000 * float(mg[(VB[:, 2] >= lo) & (VB[:, 2] < hi)].min()), 1) for lo, hi in bands
        if ((VB[:, 2] >= lo) & (VB[:, 2] < hi)).any()}
print("OUT inside the colliders standing, least mm by height", rest)
info = dict(tris=dict(bloomers=tris_bl, thigh_skin=tris_skin), leg_openings=edge_info, crossings_self=own,
            crossings_between={"%s/%s" % k_: v for k_, v in between.items()}, crossings_drawn_body=cross_body,
            off_skin_mm=dict(min=round(float(so.min()), 2), max=round(float(so.max()), 2)), colliders_standing_mm=rest)
REPORT.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
