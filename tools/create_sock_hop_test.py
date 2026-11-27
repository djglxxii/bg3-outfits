"""Sock Hop Outfit, rough test build (plan agreed 2026-11-25): crude block-outs, not the items' art.

Only to learn in game how a full flared skirt should move and how the heeled shoe walks.
- 1.0.0.1 had five skirts: A drawn width, skinned; B1 simulated directly (coarse mesh, spring 100); B2 and B3 a dense skirt moved by
  a coarse proxy (spring 225 / damping 75 and 1000 / 500); C skinned, sides 50 cm wide at the hands. The user picked B1's movement
  (2026-11-25) and saw skin come through beside the hip in the sneak pose.
- 1.0.0.2: B1 with colliders on the outer hips, and B4: a dense skirt moved by B1's own mesh with B1's settings. Worse: more skin
  came through in the run and the sneak walk, and B4 was distorted (the builder's table had its rows in the wrong order).
- 1.0.0.3: B1's first colliders again (arms and hands). The `Thighs` region is hidden; a skin piece (the body's own thighs) and white
  bloomers replace it. The bloomers' weights lean half toward the thigh, which keeps them inside the game's own colliders in every
  crouch (tools/cloth_cover.py). B4's table in the game's order, and D and E, dense skirts on a proxy with the vanilla skirts' weights
  and paint. The user: all show clipping but B1, which shows none; B1's rear is "a bit raised/sticking out".
- 1.0.0.4: B1 with the rear pinned where its shape lies inside the body's colliders (the 16 cm ball at Spine1_M); the pinned part and
  the belt are bound to the skin under them. B5 (green, 84 columns) and B6 (blue, 112) are B1 (56) at finer meshes, simulated
  directly too, so that the finished skirt's hem can be round. B4, D and E are gone.
  The user: "they all have the same problem ... it's jutting out sharply. the dress should flow smoothly down from the waist".
- 1.0.0.5: the game simulates the painted vertices and two rings of vertices more, and its colliders push all of that out, so B1
  is held by skinning wherever its own shape lies inside them (`full_skirt`), without the thighs' weights; its folds start at the belt. B7 (green)
  is the same with the red growing to 1 over 25 cm, as the game's skirts are painted. B5 and B6 are gone.
  The user: "it's difficult to see a difference. everything looks great right now", but perhaps "a bit stiffer".
- 1.0.0.6: B1 unchanged (yellow), and the same skirt with a damping force (AnimDriveDampingForce, 0 on B1) of 5 (green) and 15 (blue). B7's graded
  paint is gone: the user saw no difference. The user: "barely see any difference or any at all".
- 1.0.0.7: blue at 50, as the user asked, to see whether the setting does anything: no difference.
- 1.0.0.8: blue at spring 500 and damping force 200, the game's stiffest pair (Flaming Fist robe), to see whether our settings are used at all.
  They are: "blue is definitely stiffer and more like how I'm imagining", but "still has a little too much wiggle"; the user goes with blue.
- 1.0.0.9: blue at spring 500 and damping force 500, as the user asked.
- 1.0.0.10: blue's Damping .10 (from .015) against the wiggle, as the user asked. The user: "B9 Blue is it" (2026-11-25), so the
  finished skirt takes blue's settings (`CLOTH["sock-hop-test-d"]`) and B1's shape.
- Shoes: the drawn 10 cm heel on a 2.8 cm platform and a sock, 80% shin / 20% foot, tilted 3 degrees, over a reshaped
  lower leg (strength A of temp/poodle/fig5.py) on the game's own skin material, with feet, shins and knees masked.

Shapes: the skirt's outline is the sheet's, 5.02 mm a pixel from its waist at z 1.24, front and back views averaged for
the width and the two side views for the depth (temp/poodle/sil.py). Larian geometry: the leg piece is the local body's
own triangles, reshaped, so the shoes' GLB is not committed (projects/sock-hop-shoes/.gitignore).

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/create_sock_hop_test.py -- [--poses <folder>] [--export] [--save]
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
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
POSES = Path(ARGS[ARGS.index("--poses") + 1]) if "--poses" in ARGS else None
OUT_BLEND = ROOT / "reference/game/workbench/sock-hop-test.blend"
SIZE, CLEAR = 512, (470, 8, 34)
LOW = .735                                                        # the lace hem's lower edge [read off the side views]
CLEARANCE = .009                                                  # of the held part over the skin, before it tucks into the belt [mine]
FOLD, FOLDS = .018, 14                                            # B1's folds: depth either side of the outline at the hem, and how many [mine]
LEGS = {"A": .50, "B": .30, "C": .60}                             # share of the thighs at the hem [mine]
GAP = .0                                                          # the simulated part starts this far outside the colliders [mine]
K = .55                                                           # the calf strength the user picked

scene = bpy.context.scene
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
MW = np.array(body.matrix_world)
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
BP = [tuple(p.vertices) for p in body.data.polygons]
BT = BVHTree.FromPolygons([tuple(v) for v in BV], BP)
GROUPS = [g.name for g in body.vertex_groups]
GI = {n: i for i, n in enumerate(GROUPS)}
BW = np.zeros((len(BV), len(GROUPS)))
for v in body.data.vertices:
    for g in v.groups:
        BW[v.index, g.group] = g.weight
BW /= np.maximum(BW.sum(1, keepdims=True), 1e-9)


def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def row(**w):
    out = np.zeros(len(GROUPS))
    for n, x in w.items():
        out[GI[n]] = x
    return out


# --- skirt outline: sheet rows (y px), front width, back width, right-side depth, left-side depth (px) -----------------
PX = 5.02e-3
TABLE = np.array([(223, 47, 45, 36, 36), (229, 58, 55, 42, 42), (235, 66, 63, 48, 49), (241, 75, 70, 55, 56),
                  (247, 83, 78, 60, 61), (253, 91, 84, 65, 67), (259, 99, 91, 71, 72), (265, 106, 98, 75, 78),
                  (271, 113, 105, 80, 82), (277, 119, 112, 84, 87), (283, 126, 117, 89, 92), (289, 132, 124, 93, 97),
                  (295, 139, 130, 97, 102), (301, 144, 136, 101, 107), (307, 149, 140, 106, 111), (314.8, 156, 147, 113, 117)], float)
TZ = (.774 + (307 - TABLE[:, 0]) * PX)[::-1]
HALF_W = ((TABLE[:, 1] + TABLE[:, 2]) / 4 * PX)[::-1]
HALF_D = ((TABLE[:, 3] + TABLE[:, 4]) / 4 * PX)[::-1]
TOP = 1.235


def outline(z, slim):
    w, d = np.interp(z, TZ, HALF_W), np.interp(z, TZ, HALF_D)
    if slim:                                                      # C: 25 cm a side at the hands (z 0.84), 28 at the hem
        w = np.minimum(w, np.interp(z, [.735, .84, .97, 1.1, 1.2], [.275, .250, .222, .185, .13]))
    c = np.interp(z, [.735, 1.20], [-.002, .0355])
    return w, d, c


def at(a, z, slim=False, folds=False):
    """The drawn skirt's point at angle a and height z. A's and C's flutes start at z 1.15, the full skirt's folds at the belt."""
    w, d, c = outline(z, slim)
    if folds:
        deep = FOLD * float(np.interp(z, (LOW, 1.0, 1.10, 1.187), (1.0, .62, .34, .0)))
        f = 1 + deep / math.hypot(w * math.cos(a), d * math.sin(a)) * math.sin(FOLDS * a + .6 * math.sin(3 * a))
    else:
        f = 1 + .011 * float(ss(1.15, .80, z)) / .3 * math.sin(14 * a)
    x, y = w * f * math.cos(a), d * f * math.sin(a)
    if z > 1.0:                                                   # the sheet's waist dips into the body's back there
        h = BT.ray_cast(Vector((0, c, z)), Vector((x, y, 0)).normalized(), .3)[0]
        r = math.hypot(x, y)
        under = float(ss(1.15, 1.185, z))                         # and tucks inside the belt
        g = max(1.0, (math.hypot(h.x, h.y - c) + CLEARANCE) / r) if h else 1.0
        g = g * (1 - under) + under * (math.hypot(h.x, h.y - c) + .0045) / r if h else g
        x, y = x * g, y * g
    return x, c + y, z


def tube(name, rings, top, low):
    """A skirt from rings of points, top first; its u runs round and its v down."""
    n, rows = len(rings[0]), len(rings) - 1
    V = [p for r in rings for p in r]
    F = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(rows) for k in range(n)]
    o = mesh(name, V, F)
    uv = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi = o.data.loops[li].vertex_index
            i, k = divmod(vi, n)
            u = k / n
            if k == 0 and any(o.data.loops[q].vertex_index % n == n - 1 for q in p.loop_indices):
                u = 1.0
            uv.data[li].uv = (.02 + .96 * u, .30 + .68 * (V[vi][2] - low) / (top - low))
    o["part"] = "skirt"
    return o


def skirt(name, columns, rows, slim=False):
    """Even rings from the belt down to the hem (A and C)."""
    zs = LOW + (TOP - LOW) * (1 - np.linspace(0, 1, rows + 1))
    return tube(name, [[at(2 * math.pi * k / columns, z, slim) for k in range(columns)] for z in zs], TOP, LOW)


def full_skirt(name, columns, up=8, below=12):
    """The simulated skirt. The game simulates what is painted red and two rings of vertices more, and the body's colliders push
    all of that out to their surface (1.0.0.3 and 1.0.0.4: a shelf under the belt). So each column is held by skinning down to
    where the skirt's own shape is outside the colliders, the rows follow that edge, and the two rings under it are 10 mm each."""
    angle = 2 * np.pi * np.arange(columns) / columns
    zs = np.arange(LOW, TOP - .039, .005)
    P = np.array([at(a, z, folds=True) for z in zs for a in angle])
    ok = np.cumprod((in_colliders(P) < -GAP).reshape(len(zs), columns), axis=0).astype(bool)   # from the hem up
    edge = np.where(ok, zs[:, None], 0).max(0)
    k = max(1, round(columns / 28))                               # smooth round the body, never upwards
    low = np.min([np.roll(edge, i) for i in range(-k, k + 1)], axis=0)
    for _ in range(3 * k):
        low = (np.roll(low, 1) + 2 * low + np.roll(low, -1)) / 4
    edge = np.minimum(low, edge)
    grid = np.array([np.r_[np.linspace(TOP, e, up + 1), e - .010, np.linspace(e - .020, LOW, below + 1)] for e in edge]).T
    o = tube(name, [[at(a, z, folds=True) for a, z in zip(angle, r)] for r in grid], TOP, LOW)
    edges = np.tile(edge, len(grid))
    free = np.arange(len(edges)) // columns >= up + 2
    paint(o, free)
    hang(o, LEGS["B"], edges)
    print(f"OUT {name}: held to z {edge[columns // 4]:.3f} in front, {edge[3 * columns // 4]:.3f} at the rear, {edge.min():.3f}..{edge.max():.3f} round; "
          f"{(up + 1) * columns} held, {2 * columns} in the two rings, {int(free.sum())} free")
    return o


def mesh(name, V, F):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return o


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


def co(o):
    return np.array([tuple(v.co) for v in o.data.vertices])


def near(P, sigma=.02):
    """The weights of the skin round each point: the nearest and what lies a little farther off. It doesn't depend on the mesh, so
    the belt and the skirt under it bend alike."""
    sel = (BV[:, 2] > .60) & (BV[:, 2] < 1.45) & (np.abs(BV[:, 0]) < .24)
    Q, F = BV[sel], BW[sel]
    W = np.zeros((len(P), len(GROUPS)))
    for i, q in enumerate(P):
        d = np.linalg.norm(Q - q, axis=1)
        w = np.exp(-((d - d.min()) / sigma) ** 2 / 2)
        W[i] = w @ F / w.sum()
    return W


def hang(o, legs, edge=None):
    """The skin's own weights over the held part (the thighs' given to the pelvis: they would bulge it with the buttock in a
    crouch), the pelvis below, then `legs` of the thighs by the hem, left and right blended across the middle."""
    P = co(o)
    z, x = P[:, 2], P[:, 0]
    edge = np.full(len(P), 1.13) if edge is None else edge
    top = ss(edge - .10, edge - .02, z)[:, None]
    f = (legs * ss(1.06, .76, z))[:, None]
    left = ss(-.20, .20, x)[:, None]
    N = near(P)
    thigh = np.array([n.startswith(("Hip_", "Knee_", "Ankle_", "Toes")) for n in GROUPS])
    N[:, GI["Root_M"]] += N[:, thigh].sum(1)
    N[:, thigh] = 0
    weight(o, top * N + (1 - top) * ((1 - f) * row(Root_M=1) + f * (left * row(Hip_L=1) + (1 - left) * row(Hip_R=1))))


BODY_BANK = ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans/[PAK]_Female_Body/_merged.lsx"
BODY_SET = "36550e8b-4302-b290-954d-626f53ee7c91"


def in_colliders(P):
    """How deep each point lies inside the body's own cloth colliders, the body standing (negative outside)."""
    import anim_poses as ap
    import cloth_colliders as cc
    from cloth_cover import margin
    skel = ap.Skeleton("HUM_F")
    spheres = cc.read_bank(BODY_BANK)[BODY_SET]["spheres"]
    at = {q["name"]: ((skel.bind[q["bone"]] @ np.array([*q["position"], 1]))[:3], q["radius"]) for q in spheres}
    return margin(np.c_[P[:, 0], P[:, 2], -P[:, 1]], [(at[a["name"]], at[(b or a)["name"]]) for a, b in cc.capsules(spheres)])


def paint(o, red):
    """COLOR_0 red: 1 free, 0 pinned."""
    red = np.asarray(red, float)
    cols = np.zeros((len(o.data.loops), 4), np.float32)
    vi = np.empty(len(o.data.loops), np.int32)
    o.data.loops.foreach_get("vertex_index", vi)
    cols[:, 0], cols[:, 3] = red[vi], 1
    ca = o.data.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    o.data.color_attributes.active_color = ca
    o.data.color_attributes.render_color_index = o.data.color_attributes.find(ca.name)
    o.data.ls_properties.cloth = True


def belt(name):
    """A closed band round the waist, 4 mm off the skin and over the skirt's top edge."""
    V, F, n = [], [], 96
    zs = np.linspace(1.185, 1.283, 11)
    for side, off in ((1, .0105), (0, .0070)):
        for z in (zs if side else zs[::-1]):
            for k in range(n):
                a = 2 * math.pi * k / n
                d = Vector((math.cos(a), math.sin(a), 0))
                h = BT.ray_cast(Vector((0, .036, z)), d, .4)[0]          # from inside, so the arms aren't hit
                r = (h - Vector((0, .036, z))).length if h else .1
                V.append((r, a, z, off))
    R = np.array([v[0] for v in V]).reshape(-1, n)
    for _ in range(4):                                            # a belt is smooth, the waist under it is not
        R = np.maximum(R, (np.roll(R, 1, 1) + R + np.roll(R, -1, 1)) / 3)
    V = [((R[i // n, i % n] + off) * math.cos(a), .036 + (R[i // n, i % n] + off) * math.sin(a), z) for i, (_, a, z, off) in enumerate(V)]
    m = len(V) // n
    F = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % m) * n + (k + 1) % n, ((i + 1) % m) * n + k) for i in range(m) for k in range(n)]
    o = mesh(name, V, F)
    flat_uv(o, (.03, .03, .30, .24))
    weight(o, near(co(o)))
    o["part"] = "belt"
    return o


def flat_uv(o, block):
    """A cylindrical layout into a block; only so that tangents and colours exist."""
    P = co(o)
    uv = o.data.uv_layers.get("UVMap") or o.data.uv_layers.new(name="UVMap")
    z0, z1 = P[:, 2].min(), P[:, 2].max()
    cx, cy = P[:, 0].mean(), P[:, 1].mean()
    for p in o.data.polygons:
        u = [(math.atan2(P[i, 1] - cy, P[i, 0] - cx) / (2 * math.pi)) % 1 for i in p.vertices]
        if max(u) - min(u) > .5:
            u = [x + 1 if x < .5 else x for x in u]
        for li, i, x in zip(p.loop_indices, p.vertices, u):
            v = (P[i, 2] - z0) / max(z1 - z0, 1e-6) + .03 * math.sin(31 * x)
            uv.data[li].uv = (block[0] + (block[2] - block[0]) * min(max(x / 1.2, 0), 1), block[1] + (block[3] - block[1]) * min(max(v, 0), 1))


# --- the leg piece: the body's own shins and knees, reshaped ---------------------------------------------------------
def region_codes():
    col = body.data.color_attributes[0]
    g = np.zeros(len(BV))
    if col.domain == "POINT":
        for i, d in enumerate(col.data):
            g[i] = d.color[1]
    else:
        for li, l in enumerate(body.data.loops):
            g[l.vertex_index] = col.data[li].color[1]
    reads = [np.round(g * 255), np.round(np.where(g <= .0031308, 12.92 * g, 1.055 * np.maximum(g, 1e-9) ** (1 / 2.4) - .055) * 255)]
    return max(reads, key=lambda c: (np.abs(c - 185) <= 2).sum())


CODE = region_codes()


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


def leg_piece(name):
    o = body.copy()
    o.data = body.data.copy()
    o.name = o.data.name = name
    o.modifiers.clear()
    scene.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    keep = {i for i in range(len(BV)) if abs(CODE[i] - 36) <= 2 or abs(CODE[i] - 15) <= 2}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in keep for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.data.color_attributes.remove(o.data.color_attributes[0])
    # Phong-tessellate once with the body's stored normals; the outer edges are not split, so that the thigh's edge and
    # this one still meet when the knee bends
    me = o.data
    key = {}
    for p in body.data.polygons:
        for li in p.loop_indices:
            vi = body.data.loops[li].vertex_index
            key.setdefault(tuple(np.round(tuple(body.data.vertices[vi].co), 5)), []).append(np.array(body.data.corner_normals[li].vector))
    N = {k: sum(v) / np.linalg.norm(sum(v)) for k, v in key.items()}
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.verts.layers.float_vector.new("stored")
    for v in bm.verts:
        v[lay] = Vector(N[tuple(np.round(tuple(v.co), 5))])
    pos_border = {}
    for e in bm.edges:
        ek = frozenset(tuple(np.round(tuple(v.co), 5)) for v in e.verts)
        pos_border[ek] = pos_border.get(ek, 0) + len(e.link_faces)
    before = len(bm.verts)
    old = {v.index: tuple(v.co) for v in bm.verts}
    inner = [e for e in bm.edges if pos_border[frozenset(tuple(np.round(tuple(v.co), 5)) for v in e.verts)] > 1]
    bmesh.ops.subdivide_edges(bm, edges=inner, cuts=1, use_grid_fill=True)
    bm.verts.ensure_lookup_table()
    moved = 0
    for v in bm.verts:
        if v.index < before and v.index in old and tuple(v.co) == old[v.index]:
            continue
        # a new midpoint: its two original ends are the collinear neighbours it halves
        p = np.array(v.co)
        best = None
        for e in v.link_edges:
            q = np.array(e.other_vert(v).co)
            m = 2 * p - q
            for f in v.link_edges:
                w = np.array(f.other_vert(v).co)
                if np.linalg.norm(w - m) < 1e-7:
                    best = (q, w)
        if best is None:
            continue
        ka, kb = (tuple(np.round(x, 5)) for x in best)
        if pos_border.get(frozenset((ka, kb)), 2) < 2 or ka not in N or kb not in N:
            continue                                             # an outer edge, or not an original edge
        pa = p - np.dot(p - best[0], N[ka]) * N[ka]
        pb_ = p - np.dot(p - best[1], N[kb]) * N[kb]
        v.co = Vector(p + .75 * ((pa + pb_) / 2 - p))
        moved += 1
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    P0 = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
    P1 = pump(P0)
    me.vertices.foreach_set("co", P1.astype(np.float32).ravel())
    o.matrix_world.identity()
    W = np.zeros((len(P0), len(GROUPS)))                         # the groups came with the copy
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    o.vertex_groups.clear()
    L = (P0[:, 0] > 0)[:, None]
    rigid = L * row(Knee_L=.8, Ankle_L=.2) + (1 - L) * row(Knee_R=.8, Ankle_R=.2)
    t = ss(.25, .40, P0[:, 2])[:, None]
    weight(o, (1 - t) * rigid + t * W)
    # normals: the body's stored ones, turned as the reshaping turned the surface; unchanged where it moved nothing
    me.calc_loop_triangles()
    T_ = np.array([t_.vertices[:] for t_ in me.loop_triangles])
    ids = {}
    weld = np.array([ids.setdefault(tuple(np.round(p, 5)), len(ids)) for p in P0])

    def surface(P):
        n = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]])
        acc = np.zeros((len(ids), 3))
        for j in range(3):
            np.add.at(acc, weld[T_[:, j]], n)
        return (acc / np.linalg.norm(acc, axis=1, keepdims=True))[weld]
    stored = np.array([tuple(d.vector) for d in me.attributes["stored"].data]) @ MW[:3, :3].T
    stored /= np.linalg.norm(stored, axis=1, keepdims=True)
    nor = stored + surface(P1) - surface(P0)
    nor /= np.linalg.norm(nor, axis=1, keepdims=True)
    me.attributes.remove(me.attributes["stored"])
    me.normals_split_custom_set_from_vertices([tuple(map(float, n)) for n in nor])
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")   # black: no region code, so no mask slot hides it
    ca.data.foreach_set("color", np.tile((0, 0, 0, 1), len(me.loops)).astype(np.float32))
    me.color_attributes.active_color = ca
    o["part"] = "skin"
    print(f"OUT leg piece: {len(me.vertices)} vertices, {len(me.loop_triangles)} triangles, {moved} midpoints rounded, "
          f"z {P1[:, 2].min():.3f}..{P1[:, 2].max():.3f}")
    return o, P0, P1


# --- under the skirt: the body's thighs as a skin piece, and bloomers over the hips ------------------------------------
CUT, LEG_EDGE, WAIST = .870, .800, 1.132                          # the thigh piece's top, the bloomers' leg edge and top [mine]


def toward_thigh(P):
    """How much of a bloomers vertex's weight moves to its thigh bone. The body's own blend makes the outer buttock swell out
    of the game's cloth colliders in a crouch (tools/cloth_cover.py); half on the thigh keeps it inside in every pose."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    return .5 * ss(.845, .895, z) * (1 - ss(1.035, 1.095, z)) * ss(.030, .075, x) * ss(.050, -.010, y)


def under_piece(name, keep_face):
    """A copy of the body's `Thighs` faces that pass keep_face(z of the corners), with the body's stored normals and no hide code."""
    o = body.copy()
    o.data = body.data.copy()
    o.name = o.data.name = name
    o.modifiers.clear()
    scene.collection.objects.link(o)
    stored = {tuple(np.round(tuple(body.data.vertices[body.data.loops[li].vertex_index].co), 5)): tuple(body.data.corner_normals[li].vector)
              for p in body.data.polygons for li in p.loop_indices}
    bm = bmesh.new()
    bm.from_mesh(o.data)
    thigh = {i for i in range(len(BV)) if abs(CODE[i] - 185) <= 2}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (all(v.index in thigh for v in f.verts) and keep_face(BV[[v.index for v in f.verts], 2]))],
                     context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    me = o.data
    nor = np.array([stored[tuple(np.round(tuple(v.co), 5))] for v in me.vertices]) @ MW[:3, :3].T
    nor /= np.linalg.norm(nor, axis=1, keepdims=True)
    P = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
    W = np.zeros((len(P), len(GROUPS)))
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    o.matrix_world.identity()
    o.vertex_groups.clear()
    me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    while me.color_attributes:
        me.color_attributes.remove(me.color_attributes[0])
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", np.tile((0, 0, 0, 1), len(me.loops)).astype(np.float32))
    me.color_attributes.active_color = ca
    return o, P, W, nor


def lean(P, W):
    h, L = toward_thigh(P)[:, None], (P[:, 0] > 0)[:, None]
    return (1 - h) * W + h * (L * row(Hip_L=1) + (1 - L) * row(Hip_R=1))


def thigh_piece(name):
    o, P, W, nor = under_piece(name, lambda z: z.max() < CUT)
    weight(o, lean(P, W))                                         # as the bloomers over it, so it doesn't come through them
    o.data.normals_split_custom_set_from_vertices([tuple(map(float, n)) for n in nor])
    o["part"] = "skin"
    o.data.calc_loop_triangles()
    print(f"OUT thigh piece: {len(o.data.vertices)} vertices, {len(o.data.loop_triangles)} triangles, z {P[:, 2].min():.3f}..{P[:, 2].max():.3f}")
    return o


def bloomers(name):
    """The hips' own surface, 2.5 mm out over the thigh piece and on it above, weights half toward the thigh."""
    o, P, W, nor = under_piece(name, lambda z: z.max() > LEG_EDGE)
    z = P[:, 2]
    out = .0025 * (1 - ss(.885, .92, z)) + .0005
    out -= .004 * ss(1.035, 1.07, z)                               # the colliders are 2 mm off the waist's skin
    out *= 1 - ss(WAIST - .03, WAIST, z)                          # the waist edge stays on the body's
    P1 = P + nor * out[:, None]
    o.data.vertices.foreach_set("co", P1.astype(np.float32).ravel())
    weight(o, lean(P, W))
    o.data.color_attributes.remove(o.data.color_attributes[0])    # an ordinary mesh, joined to the belt, which has none
    for uv in list(o.data.uv_layers)[1:]:
        o.data.uv_layers.remove(uv)
    o.data.uv_layers[0].name = "UVMap"
    flat_uv(o, (.36, .03, .62, .24))
    o.data.normals_split_custom_set_from_vertices([tuple(map(float, n)) for n in nor])
    o["part"] = "bloomers"
    o.data.calc_loop_triangles()
    print(f"OUT bloomers: {len(o.data.vertices)} vertices, {len(o.data.loop_triangles)} triangles, z {P1[:, 2].min():.3f}..{P1[:, 2].max():.3f}")
    return o


# --- shoe and sock, left first, mirrored -----------------------------------------------------------------------------
TILT = math.radians(3)


def loft(rings, cap=True):
    n = len(rings[0])
    V = [p for r in rings for p in r]
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]
    if cap:
        F += [tuple(range(n))[::-1], tuple(len(V) - n + k for k in range(n))]
    return V, F


def section(y, x0, w, zb, zt, n=32, e=2.6, crown=1.0):
    """One cross-section of a shoe part at y: a rounded box from zb to zt, w wide about x0."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        x = x0 + w / 2 * math.copysign(abs(c) ** (2 / e), c)
        z = (zb + zt) / 2 + (zt - zb) / 2 * math.copysign(abs(s) ** (2 / (e if s < 0 else e * crown)), s)
        out.append((x, y, z))
    return out


# side profile read off the drawing (shoe8.png at 0.2146 mm a pixel): y, platform bottom, sole line, top line, width, centre x
SHOE = [(.107, .020, .030, .038, .030, .100), (.104, .006, .029, .048, .056, .101), (.095, .0, .028, .054, .076, .102),
        (.078, .0, .028, .060, .090, .103), (.055, .0, .028, .066, .096, .104), (.030, .0, .028, .072, .096, .104),
        (.005, .0, .030, .074, .092, .103), (-.020, .0, .036, .080, .084, .102), (-.045, .010, .050, .092, .076, .101),
        (-.070, .046, .070, .110, .070, .100), (-.095, .072, .086, .132, .067, .100), (-.118, .085, .094, .150, .062, .100),
        (-.134, .090, .096, .163, .050, .100), (-.1425, .098, .104, .163, .026, .100)]
HEEL = [(0.0, -.143, -.094, .058), (.030, -.1425, -.092, .058), (.060, -.1425, -.088, .060), (.088, -.143, -.078, .062)]


def shoe_parts():
    parts = []
    sole = [section(y, x, w + .004, zb, zs + .002, e=5) for y, zb, zs, zt, w, x in SHOE]
    parts.append(("sole", *loft(sole)))
    upper = [section(y, x, w, zs - .002, zt, e=2.8, crown=.85) for y, zb, zs, zt, w, x in SHOE]
    parts.append(("upper", *loft(upper)))
    heel = []
    for z, yb, yf, w in HEEL:
        ring = []
        for k in range(32):
            a = 2 * math.pi * k / 32
            c, s = math.cos(a), math.sin(a)
            ring.append((.100 + w / 2 * math.copysign(abs(c) ** .5, c), (yb + yf) / 2 + (yf - yb) / 2 * math.copysign(abs(s) ** .5, s), z))
        heel.append(ring)
    parts.append(("sole", *loft(heel)))
    return parts


def strap_part(lo, hi):
    """A band over the instep: 1 and 5 mm outside the sock between two of its rings, down into the shoe's sides."""
    ca, cb = np.mean(lo, 0), np.mean(hi, 0)
    band = []
    for k in range(-12, 13):                                      # round the front of the rings, side to side
        a, b = np.array(lo[(10 + k) % 40]), np.array(hi[(10 + k) % 40])
        out_ = (a - ca) / np.linalg.norm(a - ca) + (b - cb) / np.linalg.norm(b - cb)
        out_ /= np.linalg.norm(out_)
        m, d = (a + b) / 2, (b - a) / np.linalg.norm(b - a) * .008
        band.append([tuple(m - d + out_ * .001), tuple(m + d + out_ * .001), tuple(m + d + out_ * .005), tuple(m - d + out_ * .005)])
    return ("upper", *loft(band))


def sock_parts(leg0, leg1):
    """A tube from the calf down into the shoe, and a flared ruffle."""
    zs, c = SECT[1]
    L = leg1[leg1[:, 0] > 0]

    def ring(z):
        p = L[np.abs(L[:, 2] - z) < .014]
        return (p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2, np.ptp(p[:, 0]) / 2, np.ptp(p[:, 1]) / 2
    rings = []
    for z in (.2235, .216, .205, .195, .185, .178):
        x, y, rx, ry = ring(z)
        rings.append([(x + (rx + .0025) * math.cos(a), y + (ry + .0025) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    x, y, rx, ry = ring(.178)
    # then forward and down along the foot: centre, tilt of the ring, half sizes
    for cy, cz, tilt, hx, hy in ((y + .004, .160, 12, .031, .042), (y + .010, .143, 24, .032, .044), (-.044, .122, 38, .034, .044),
                                 (-.028, .102, 52, .036, .042), (-.006, .082, 62, .038, .036), (.022, .062, 72, .040, .028), (.050, .048, 80, .040, .018)):
        t = math.radians(tilt)
        rings.append([(x + hx * math.cos(a), cy + hy * math.sin(a) * math.cos(t), cz + hy * math.sin(a) * math.sin(t)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    parts = [("sock", *loft(rings[::-1], cap=False)), strap_part(rings[9], rings[7])]
    ruffle = []
    for z, out in ((.195, .003), (.188, .009), (.178, .0155), (.166, .0195)):
        x, y, rx, ry = ring(max(z, .178))
        ruffle.append([(x + (rx + out + .0035 * math.sin(18 * a) * (out > .005)) * math.cos(a),
                        y + (ry + out + .0035 * math.sin(18 * a) * (out > .005)) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 108, endpoint=False)])
    parts.append(("sock", *loft(ruffle[::-1], cap=False)))
    return parts


def footwear(leg0, leg1):
    out = []
    blocks = {"upper": (.03, .52, .46, .96), "sole": (.52, .52, .96, .96), "sock": (.03, .04, .46, .46)}
    by = {}
    for part, V, F in shoe_parts():
        by.setdefault(part, []).append((V, F))
    for part, V, F in sock_parts(leg0, leg1):
        by.setdefault(part, []).append((V, F))
    for part, pieces in by.items():
        V, F = [], []
        for sign in (1, -1):
            for pv, pf in pieces:
                off = len(V)
                V += [(sign * x, y, z) for x, y, z in pv]
                F += [tuple(off + i for i in (f if sign > 0 else f[::-1])) for f in pf]
        V = np.array(V)
        if part != "sock":                                       # toe up by the pre-tilt, about the ankle joint (temp/poodle/tilt.py)
            y, z = V[:, 1] + .056, V[:, 2] - .073
            V[:, 1], V[:, 2] = y * math.cos(TILT) - z * math.sin(TILT) - .056, y * math.sin(TILT) + z * math.cos(TILT) + .073
        o = mesh("SH_" + part, V, F)
        flat_uv(o, blocks[part])
        left = (V[:, 0] > 0)[:, None]
        weight(o, left * row(Knee_L=.8, Ankle_L=.2) + (1 - left) * row(Knee_R=.8, Ankle_R=.2))
        o["part"] = part
        out.append(o)
    return out


# --- build ----------------------------------------------------------------------------------------------------------
A = skirt("SH_SkirtA", 128, 40)
C = skirt("SH_SkirtC", 128, 40, slim=True)
B1 = full_skirt("SH_SkirtB1", 84)
for o, l in ((A, "A"), (C, "C")):
    hang(o, LEGS[l])
BELT = belt("SH_Belt")
LEG, P0, P1 = leg_piece("SH_Leg")
THIGH, BLOOM = thigh_piece("SH_Thigh"), bloomers("SH_Bloomers")
FOOT = footwear(P0, P1)
for o in (A, C, B1, BELT, LEG, THIGH, BLOOM, *FOOT):
    o.data.calc_loop_triangles()
    print(f"OUT {o.name}: {len(o.data.vertices)} v, {len(o.data.loop_triangles)} t, z {co(o)[:, 2].min():.3f}..{co(o)[:, 2].max():.3f}, "
          f"|x| {np.abs(co(o)[:, 0]).max():.3f}, y {co(o)[:, 1].min():.3f}..{co(o)[:, 1].max():.3f}")
for label, z in (("fingers", .84), ("wrists", .97), ("hem", LOW)):
    for s in (False, True):
        w, d, c = outline(z, s)
        print(f"OUT {'C' if s else 'full'} at the {label} (z {z}): {2000 * w:.0f} x {2000 * d:.0f} mm")
# the skirt clears the body?
def to_skin(p):
    q, n, *_ = BT.find_nearest(Vector(p))
    return (Vector(p) - q).dot(n)


for label, o in (("skirt A", A), ("skirt C", C), ("belt", BELT)):
    P = co(o)
    deep = np.array([to_skin(p) for p in P])
    i = deep.argmin()
    print(f"OUT {label} to skin: least {1000 * deep[i]:.1f} mm at {np.round(P[i], 3)}, under 0: {(deep < 0).sum()}")

# --- export -----------------------------------------------------------------------------------------------------------
ITEMS = {  # slug: (meshes [(source object(s), ending)], default colour of the skirt (sRGB))
    "sock-hop-test-b1": ([([BELT, BLOOM], "Body"), ([THIGH], "Skin"), ([B1], "Skirt")], (.86, .68, .18)),
    "sock-hop-dress": ([([BELT, BLOOM], "Body"), ([THIGH], "Skin"), ([B1], "Skirt")], (.20, .58, .34)),
    "sock-hop-test-d": ([([BELT, BLOOM], "Body"), ([THIGH], "Skin"), ([B1], "Skirt")], (.22, .42, .78)),
    "sock-hop-shoes": ([(FOOT, "Body"), ([LEG], "Skin")], None),
}
PICKED = {"AnimDriveSpringForce": 100, "StiffnessFrequency": 100, "Damping": [.015] * 3, "LinearStiffness": 5}   # B1's, the user's pick
CLOTH = {"sock-hop-test-b1": PICKED, "sock-hop-dress": {**PICKED, "AnimDriveDampingForce": 5}, "sock-hop-test-d": {**PICKED, "AnimDriveSpringForce": 500, "AnimDriveDampingForce": 500, "Damping": [.10] * 3}}


def colliders():
    """The arm capsules Dorothy ships (fitted to HUM_F, right in game), and two more down each hand [mine]."""
    d = json.loads((ROOT / "projects/dorothy-outfit/art/cloth_collider.json").read_text(encoding="utf-8"))
    sp = [dict(s) for s in d["bodies"]["HUM_F"]["spheres"]]
    for s in "LR":
        sp.append({"name": f"Hand_{s}", "bone": f"MiddleFinger1_{s}", "position": [0, 0, 0], "radius": .034, "links": [f"Wrist_{s}"]})
        sp.append({"name": f"Fingers_{s}", "bone": f"MiddleFinger3_{s}", "position": [0, 0, 0], "radius": .020, "links": [f"Hand_{s}"]})
    return {"comment": "Rough test: Dorothy's fitted arms plus the hands", "bodies": {"HUM_F": {"spheres": sp}}}


def textures(slug, colour):
    from texlib import CONES, lin, cone_weight, write_png
    tex = ROOT / "projects" / slug / "art/textures"
    bm_, nm, pm, msk = (np.zeros((SIZE, SIZE, 4), np.float32) for _ in range(4))
    nm[:] = (0, .5, 1, .5)
    colors = {}

    def solve(dye, tone, target):
        colors[dye] = [round(float(c), 4) for c in np.clip(lin(np.array(target)) / (lin(tone) * cone_weight(CONES[dye])), 0, 1)]
    if colour:
        bm_[:], pm[:], msk[:] = (.62, .62, .62, 1), (0, .8, 1, 1), (*CONES["Cloth_Primary"], 1)
        yy, xx = np.mgrid[0:SIZE, 0:SIZE] / SIZE
        cell = np.array([.96 / 64, .68 / 24])
        u, v = (xx - .02) / cell[0], (yy - .30) / cell[1]
        u = u + .5 * (np.floor(v) % 2)
        dot = ((u % 1 - .5) ** 2 / .16 + (v % 1 - .5) ** 2 / .08 < 1) & (yy > .295)
        bm_[dot, :3] = .95
        bm_[:int(.27 * SIZE), :, :3] = .12
        white = np.s_[int(.02 * SIZE):int(.26 * SIZE), int(.34 * SIZE):int(.64 * SIZE)]   # the bloomers
        bm_[white][..., :3], pm[white][..., 1] = .90, .9
        msk[white][..., :3] = CONES["Cloth_Secondary"]
        solve("Cloth_Primary", .62, colour)
        solve("Cloth_Secondary", .90, (.92, .92, .92))
        masks = ["Thighs"]
    else:
        blocks = {"upper": ((.5, 1.0, 0, .5), .10, .18, "Leather_Primary"), "sole": ((.5, 1.0, .5, 1.0), .16, .35, "Leather_Secondary"),
                  "sock": ((0, .5, 0, .5), .92, .9, "Cloth_Primary")}
        bm_[:], pm[:], msk[:] = (.5, .5, .5, 1), (0, .6, 1, 1), (*CONES["Cloth_Primary"], 1)
        for (y0, y1, x0, x1), tone, rough, dye in blocks.values():
            s = np.s_[int(y0 * SIZE):int(y1 * SIZE), int(x0 * SIZE):int(x1 * SIZE)]
            bm_[s][..., :3] = tone
            pm[s][..., 1] = rough
            msk[s][..., :3] = CONES[dye]
        solve("Leather_Primary", .10, (.10, .10, .10))
        solve("Leather_Secondary", .16, (.16, .16, .16))
        solve("Cloth_Primary", .92, (.92, .92, .92))
        masks = ["feet", "shins", "knees"]
    x, y, s = CLEAR
    bm_[y:y + s, x:x + s, 3] = 0
    for n, a in (("BM", bm_), ("NM", nm), ("PM", pm), ("MSK", msk)):
        write_png(tex / (n + ".png"), a)
    data = {"shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": masks, "colors": colors}
    data["skin_suffix"] = "_Skin"
    (ROOT / "projects" / slug / "art/material.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def export(slug, meshes, colour):
    project = ROOT / "projects" / slug
    module = json.loads((project / "outfit.json").read_text(encoding="utf-8"))["module"]
    mat = bpy.data.materials.get("SH_Export") or bpy.data.materials.new("SH_Export")
    main = bpy.context.window.scene
    joined = []
    for objs, ending in meshes:
        copies = []
        for o in objs:
            c = o.copy()
            c.data = o.data.copy()
            scene.collection.objects.link(c)
            c.data.materials.clear()
            c.data.materials.append(mat)
            copies.append(c)
        for o in bpy.context.view_layer.objects:
            o.select_set(o in copies)
        bpy.context.view_layer.objects.active = copies[0]
        if len(copies) > 1:
            bpy.ops.object.join()
        j = bpy.context.view_layer.objects.active
        j.name = j.data.name = f"HUM_F_ARM_{module}_{ending}"
        lp = j.data.ls_properties
        lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False, 0, 0.0, len(joined) + 1
        joined.append(j)
    ex = bpy.data.scenes.new("Export_" + module)
    for j in joined:
        scene.collection.objects.unlink(j)
        ex.collection.objects.link(j)
    ex.collection.objects.link(rig)
    bpy.context.window.scene = ex
    for o in ex.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined[0]
    lp = ex.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"HUM_F_{module}_Rig", False, 3
    out = project / "art/mesh/HUM_F.glb"
    assert bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_materials="NONE", use_selection=True,
                                     use_active_scene=True, export_tangents=True, export_animations=False,
                                     export_vertex_color="ACTIVE") == {"FINISHED"}
    blob = out.read_bytes()
    g = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    print("OUT", slug, [(m["name"], g["accessors"][m["primitives"][0]["attributes"]["POSITION"]]["count"], g["accessors"][m["primitives"][0]["indices"]]["count"] // 3,
                         "COLOR_0" in m["primitives"][0]["attributes"]) for m in g["meshes"]])
    bpy.context.window.scene = main
    textures(slug, colour)
    if slug in CLOTH:
        (project / "art/cloth.json").write_text(json.dumps({"meshes": {"Skirt": CLOTH[slug]}}, indent=2) + "\n", encoding="utf-8")
        (project / "art/cloth_collider.json").write_text(json.dumps(colliders(), indent=1) + "\n", encoding="utf-8")


if "--export" in ARGS:
    for slug, (meshes, colour) in ITEMS.items():
        export(slug, meshes, colour)
if "--save" in ARGS:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), copy=True)
    print("OUT saved", OUT_BLEND)

# --- posed renders (skirts A and C as the skeleton moves them; B at rest is A) ------------------------------------------
if POSES:
    import anim_poses as ap
    POSES.mkdir(parents=True, exist_ok=True)
    show = body.copy()
    show.data = body.data.copy()
    scene.collection.objects.link(show)
    stored = {tuple(np.round(tuple(body.data.vertices[body.data.loops[li].vertex_index].co), 5)): tuple(body.data.corner_normals[li].vector)
              for p in body.data.polygons for li in p.loop_indices}
    bm = bmesh.new()
    bm.from_mesh(show.data)
    hid = {i for i in range(len(BV)) if min(abs(CODE[i] - c) for c in (150, 36, 15)) <= 2}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(show.data)
    bm.free()
    show.data.normals_split_custom_set_from_vertices([stored[tuple(np.round(tuple(v.co), 5))] for v in show.data.vertices])
    bare = body.copy()                                            # the game's own leg in the same poses, to compare
    bare.data = body.data.copy()
    scene.collection.objects.link(bare)

    def mat(n, c):
        m = bpy.data.materials.new(n)
        m.diffuse_color = (*c, 1)
        return m
    TONE = {"skirt": (.16, .14, .15), "belt": (.05, .05, .05), "upper": (.03, .03, .03), "sole": (.07, .07, .07), "sock": (.85, .83, .84), "skin": (.72, .5, .4)}
    for o in (show, bare, A, C, BELT, LEG, *FOOT):
        o.data.materials.clear()
        o.data.materials.append(mat(o.name, TONE["skin" if o in (show, bare) else o["part"]]))
        for p in o.data.polygons:
            p.material_index = 0
    A.data.materials[0].diffuse_color = (.55, .12, .15, 1)
    C.data.materials[0].diffuse_color = (.36, .18, .48, 1)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "MATERIAL", True
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = 430, 760
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"

    def shoot(tag, d, target=(0, 0, .80), scale=1.78):
        cam.data.ortho_scale = scale
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(POSES / (tag + ".png"))
        bpy.ops.render.render(write_still=True)

    def only(*objs):
        for o in scene.objects:
            o.hide_render = o not in objs
    base = (show, BELT, LEG, *FOOT)
    skel = ap.Skeleton("HUM_F")
    poses = {"rest": None}
    for tag, (n, times) in dict(idle=("IDLE_Still_Peace_01", (0,)), walk=("LOCO_Walk_F_Peace_01", (.1, .35)),
                                run=("LOCO_Run_F_Peace_01", (.25, .45)), sprint=("LOCO_Sprint_F_Combat_01", (.3,))).items():
        an = ap.Animation(ROOT / ("reference/game/anims/HUM_F_Rig_DFLT_%s.dae" % n))
        for j, f in enumerate(times):
            poses[f"{tag}{j}"] = (an, an.length * f)
    for tag, p in poses.items():
        if p:
            ap.apply(rig, ap.world_deltas(skel, *p))
        bpy.context.view_layer.update()
        for lab, sk in (("A", A), ("C", C)):
            only(*base, sk)
            shoot(f"{tag}_{lab}_front", (0, 1, 0))
            shoot(f"{tag}_{lab}_side", (-1, 0, 0))
        only(show, LEG, *FOOT)
        for lab, d in dict(side=(-1, 0, 0), q=(-.7, .7, .15), back=(.2, -1, .1)).items():
            shoot(f"{tag}_shoe_{lab}", d, (0, 0, .36), 1.15)
        only(bare)
        shoot(f"{tag}_bare_back", (.2, -1, .1), (0, 0, .36), 1.15)
        shoot(f"{tag}_bare_side", (-1, 0, 0), (0, 0, .36), 1.15)
