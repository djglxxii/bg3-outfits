"""Mulhorandi Priestess Outfit: what the rough test and the real cloth pieces share (HUM_F): the body, its cloth colliders,
the body's and the colliders' sections, the wrap skirt's close and column shapes, mesh, weight and paint helpers, the
test belt, and the brief cut from the Aerobics leotard. Imported by tools/create_mulhorandi_test.py and
tools/create_mulhorandi_cloth.py inside Blender, with reference/game/bodies/HUM_F/HUM_F_reference.blend open.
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
RENDER = Path(ARGS[ARGS.index("--render") + 1]) if "--render" in ARGS else None
OUT_BLEND = ROOT / "reference/game/workbench/mulhorandi-test.blend"
SIZE = 2048
TOP, BELT_LOW, LOW = 1.120, 1.085, .450                           # belt's top and bottom, the hem just below the knee [mine]; 1.0.0.1 had the belt at 1.035-1.070, the user asked for it higher on the hips
FRONT_EDGE, BACK_EDGE = math.radians(55), math.radians(340)       # the wrap runs from 55 deg (front of her left thigh) round her right to 340 [mine]
EASE = .008                                                       # the close shape off the plumb hull [mine]. 20 mm in 1.0.0.16-1.0.0.19 (tried against the run's hip-crease patch, which was the weights): the hanging hand's collider then reached 15 mm into the cloth in the idle and puffed it out at mid thigh (the user, 2026-12-01)
EASE_FRONT = .017                                                 # over the hip crease only (within 60 degrees of the front, above z .93, gone by .84): the least that leaves no skin through the held top in the run with the 20 mm weights (8: 3.7 mm, 13: 1.9, 15: 1.0, 17: 0) [measured]. 20 mm all the way down (1.0.0.16-1.0.0.20) stood off the thigh as a bubble (the user)
UNDER_BELT, UNDER_FADE = .006, .065                               # off the hull under the belt, and the height below the belt over which it grows to EASE [mine; 4 mm and 30 until 1.0.0.15]
CORD_OFF = .0015                                                  # the cords' middle off the skin: their outside (2 mm radius) stays 2.5 mm inside the skirt under the belt [3 mm until 1.0.0.15: they stood 1.6 mm outside it at rest]
COLUMNS = 72
NA, DZ = 144, .005

scene = bpy.context.scene
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
BT = BVHTree.FromPolygons([tuple(v) for v in BV], [tuple(p.vertices) for p in body.data.polygons])
GROUPS = [g.name for g in body.vertex_groups]
GI = {n: i for i, n in enumerate(GROUPS)}
BW = np.zeros((len(BV), len(GROUPS)))
for v in body.data.vertices:
    for g in v.groups:
        BW[v.index, g.group] = g.weight
BW /= np.maximum(BW.sum(1, keepdims=True), 1e-9)
ss = ml.smoothstep_array


def row(**w):
    out = np.zeros(len(GROUPS))
    for n, x in w.items():
        out[GI[n]] = x
    return out


# --- the body's colliders ---------------------------------------------------------------------------------------------
BODY_BANK = ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans/[PAK]_Female_Body/_merged.lsx"
BODY_SET = "36550e8b-4302-b290-954d-626f53ee7c91"
import anim_poses as ap  # noqa: E402
import cloth_colliders as cc  # noqa: E402
from cloth_cover import margin  # noqa: E402
_skel = ap.Skeleton("HUM_F")
_sph = cc.read_bank(BODY_BANK)[BODY_SET]["spheres"]
_at = {q["name"]: ((_skel.bind[q["bone"]] @ np.array([*q["position"], 1]))[:3], q["radius"]) for q in _sph}
CAPS = [(_at[a["name"]], _at[(b or a)["name"]]) for a, b in cc.capsules(_sph)]


def in_colliders(P):
    """How deep each point lies inside the body's own cloth colliders, the body standing (negative outside)."""
    P = np.asarray(P, float)
    return margin(np.c_[P[:, 0], P[:, 2], -P[:, 1]], CAPS)


# --- sections: the body's outline and the colliders' at each height, as radii round the z axis -----------------------------
ANG = 2 * np.pi * np.arange(NA) / NA
ZS = np.arange(TOP, LOW - 1e-6, -DZ)                              # top first


def hull_radii(r):
    """The radii of the convex hull of a section given as radii at ANG: cloth is taut across the hollows."""
    pts = np.c_[r * np.cos(ANG), r * np.sin(ANG)][r > .01]
    pts = pts[np.lexsort((pts[:, 1], pts[:, 0]))]

    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and np.cross(h[-1] - h[-2], p - h[-2]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    H = np.array(half(pts) + half(pts[::-1]))
    a, b = H, np.roll(H, -1, 0)
    out = np.zeros(NA)
    for i, t in enumerate(ANG):
        d = np.array([math.cos(t), math.sin(t)])
        e = b - a
        den = d[0] * e[:, 1] - d[1] * e[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            s = (a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]) / den
            u = (a[:, 0] * d[1] - a[:, 1] * d[0]) / den
        ok = (np.abs(den) > 1e-12) & (s > 0) & (u >= -1e-9) & (u <= 1 + 1e-9)
        out[i] = s[ok].max() if ok.any() else 0
    return out


def body_section(z):
    r = np.zeros(NA)
    for i, t in enumerate(ANG):
        d = Vector((math.cos(t), math.sin(t), 0))
        h = BT.ray_cast(Vector((0, 0, z)) + d * .30, -d, .30)[0]  # from 30 cm out, inside the hanging arms
        r[i] = math.hypot(h.x, h.y) if h else 0
    return r


def collider_section(z):
    ts = np.linspace(0, .36, 181)
    P = np.array([(t * math.cos(a), t * math.sin(a), z) for a in ANG for t in ts])
    m = (in_colliders(P) > 0).reshape(NA, len(ts))
    return np.where(m.any(1), ts[len(ts) - 1 - np.argmax(m[:, ::-1], axis=1)], 0)


BODY = np.array([hull_radii(body_section(z)) for z in ZS])
COLL = np.array([collider_section(z) for z in ZS])
RUN = np.array([hull_radii(BODY[:i + 1].max(0)) for i in range(len(ZS))])       # plumb: the widest hull above each height
under_belt = ss(BELT_LOW - UNDER_FADE, BELT_LOW, ZS)[:, None]
_from_front = np.abs((np.degrees(ANG) - 90 + 180) % 360 - 180)
EASE_AT = EASE + (EASE_FRONT - EASE) * ss(80, 60, _from_front)[None, :] * ss(.84, .93, ZS)[:, None]      # more room over the hip crease only: in front, and gone by mid thigh
CLOSE = RUN + EASE_AT - (EASE_AT - UNDER_BELT) * under_belt
out = ss(TOP - .01, .960, ZS)[:, None]                            # the column leaves the body under the belt and is out by z .96
COLUMN = CLOSE + out * np.maximum(COLL + .006 - CLOSE, 0)
COLUMN = np.array([hull_radii(COLUMN[:i + 1].max(0)) if ZS[i] < .99 else hull_radii(COLUMN[i]) for i in range(len(ZS))])
for lab, z in (("belt", 1.05), ("hips", .94), ("mid thigh", .70), ("hem", LOW)):
    i = int(np.argmin(np.abs(ZS - z)))
    pick = [0, NA // 8, NA // 4, NA // 2, 3 * NA // 4]
    print(f"OUT section at the {lab} (z {ZS[i]:.2f}), mm at her left / front-left / front / right / back: body hull {np.round(1000 * BODY[i, pick]).astype(int)}, "
          f"colliders {np.round(1000 * COLL[i, pick]).astype(int)}, close {np.round(1000 * CLOSE[i, pick]).astype(int)}, column {np.round(1000 * COLUMN[i, pick]).astype(int)}")


def at(shape, a, z):
    i = np.interp(z, ZS[::-1], np.arange(len(ZS))[::-1])
    k = (a % (2 * math.pi)) / (2 * math.pi) * NA
    i0, k0 = min(int(i), len(ZS) - 2), int(k) % NA
    fi, fk = i - i0, k - int(k)
    r = ((1 - fi) * ((1 - fk) * shape[i0, k0] + fk * shape[i0, (k0 + 1) % NA])
         + fi * ((1 - fk) * shape[i0 + 1, k0] + fk * shape[i0 + 1, (k0 + 1) % NA]))
    return r * math.cos(a), r * math.sin(a), z


# --- meshes -----------------------------------------------------------------------------------------------------------
def mesh(name, V, F):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return o


def co(o):
    return np.array([tuple(v.co) for v in o.data.vertices])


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


def near(P, sigma=.02):
    """The weights of the skin round each point, by distance in space."""
    sel = (BV[:, 2] > .40) & (BV[:, 2] < 1.30) & (np.abs(BV[:, 0]) < .24)
    Q, F = BV[sel], BW[sel]
    W = np.zeros((len(P), len(GROUPS)))
    for i, q in enumerate(P):
        d = np.linalg.norm(Q - q, axis=1)
        w = np.exp(-((d - d.min()) / sigma) ** 2 / 2)
        W[i] = w @ F / w.sum()
    return W


def hang(o, legs):
    """The skin's weights at the belt (the thighs' given to the pelvis), then `legs` of each thigh by z .80, left and
    right blended across the middle. For legs = 1 (a skinned close skirt) the cloth takes the weights of the skin round it
    all the way down, with the knee's share given to its thigh, so a swinging thigh carries the cloth over it."""
    P = co(o)
    z, x = P[:, 2], P[:, 0]
    N = near(P, .02)                                              # 30 mm for a close skirt until 1.0.0.17: the held top lagged the lifting thigh and folded into the hip crease in the run [measured, mulhorandi_cloth_poses]
    if legs == 1:
        for s in "LR":
            low = [GI[n] for n in GROUPS if n.startswith(("Knee_" + s, "Ankle_" + s, "Toes")) and n.endswith(s)]
            N[:, GI["Hip_" + s]] += N[:, low].sum(1)
            N[:, low] = 0
        G = near(P)                                               # under the girdle the cloth is gripped by its band and moves with it: the band's weights (the thighs' given to the pelvis)
        thigh = np.array([n.startswith(("Hip_", "Knee_")) for n in GROUPS])
        G[:, GI["Root_M"]] += G[:, thigh].sum(1)
        G[:, thigh] = 0
        grip = ss(BELT_LOW, BELT_LOW + .012, z)[:, None]      # the garment review, 2026-12-06: on the thighs' weights the top came 0.8-1.1 mm through the band in the idle, walk and run
        weight(o, (1 - grip) * N + grip * G)
        return
    top = ss(.96, 1.03, z)[:, None]
    f = (legs * ss(1.02, .80, z))[:, None]
    left = ss(-.06, .06, x)[:, None]
    thigh = np.array([n.startswith(("Hip_", "Knee_", "Ankle_", "Toes")) for n in GROUPS])
    N[:, GI["Root_M"]] += N[:, thigh].sum(1)
    N[:, thigh] = 0
    weight(o, top * N + (1 - top) * ((1 - f) * row(Root_M=1) + f * (left * row(Hip_L=1) + (1 - left) * row(Hip_R=1))))


def paint(o, red, physics=False):
    """COLOR_0 red: 1 free, 0 pinned."""
    red = np.asarray(red, float)
    cols = np.zeros((len(o.data.loops), 4), np.float32)
    vi = np.empty(len(o.data.loops), np.int32)
    o.data.loops.foreach_get("vertex_index", vi)
    cols[:, 0], cols[:, 3] = red[vi], 1
    ca = o.data.color_attributes.get("Col") or o.data.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    o.data.color_attributes.active_color = ca
    o.data.color_attributes.render_color_index = o.data.color_attributes.find(ca.name)
    o.data.ls_properties.cloth = True
    o.data.ls_properties.cloth_physics = physics


def wrap(name, shape, grid):
    """The wrap skirt from a (rows+1, COLUMNS+1) grid of heights, top first: an open sheet from FRONT_EDGE round her right to
    BACK_EDGE. Its u runs along the wrap and its v down."""
    angle = np.linspace(FRONT_EDGE, BACK_EDGE, COLUMNS + 1)
    n = COLUMNS + 1
    V = [at(shape, a, z) for r in grid for a, z in zip(angle, r)]
    F = [(i * n + k, (i + 1) * n + k, (i + 1) * n + k + 1, i * n + k + 1) for i in range(len(grid) - 1) for k in range(COLUMNS)]
    o = mesh(name, V, F)
    uv = o.data.uv_layers.new(name="UVMap")
    for li, loop in enumerate(o.data.loops):
        i, k = divmod(loop.vertex_index, n)
        uv.data[li].uv = (.02 + .96 * k / COLUMNS, SKIRT_V0 + (.98 - SKIRT_V0) * (V[loop.vertex_index][2] - LOW) / (TOP - LOW))
    o["part"] = "skirt"
    return o, np.array([i for i in range(len(grid)) for _ in range(n)]), np.array([k for _ in range(len(grid)) for k in range(n)])


def even_grid(rows):
    return np.tile(np.linspace(TOP - .005, LOW, rows + 1)[:, None], (1, COLUMNS + 1))


def belt(name):
    """A closed band round the hips over the skirt's top edge, 7 to 10.5 mm off the hull."""
    n, zs = 96, np.linspace(BELT_LOW, TOP, 8)
    rings = [(z, .0105) for z in zs] + [(z, .0070) for z in zs[::-1]]
    V = []
    for z, off in rings:
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y, _ = at(RUN, a, z)
            r = math.hypot(x, y) + off
            V.append((r * math.cos(a), r * math.sin(a), z))
    m = len(rings)
    F = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % m) * n + (k + 1) % n, ((i + 1) % m) * n + k) for i in range(m) for k in range(n)]
    o = mesh(name, V, F)
    P = co(o)
    uv = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        u = [(math.atan2(P[i, 1], P[i, 0]) / (2 * math.pi)) % 1 for i in p.vertices]
        if max(u) - min(u) > .5:
            u = [x + 1 if x < .5 else x for x in u]
        for li, i, x in zip(p.loop_indices, p.vertices, u):
            uv.data[li].uv = (.03 + .27 * min(x / 1.2, 1), .03 + .21 * (P[i, 2] - BELT_LOW) / (TOP - BELT_LOW))
    N = near(P)
    thigh = np.array([g.startswith(("Hip_", "Knee_")) for g in GROUPS])
    N[:, GI["Root_M"]] += N[:, thigh].sum(1)
    N[:, thigh] = 0
    weight(o, N)
    o["part"] = "belt"
    return o


TURN = (.0015, .006)                                              # the brief's turned top: in, and down inside [mine]
BRIEF_TOP = 1.042                                                 # the brief's level top edge: the elf thong's front middle is at 1.047 [measured]; level round is mine


CORD_PEAK = 1.105                                                 # the cords' height at the hips, under the belt: the elf thong's is 1.108 there [measured]; the user: "Angle them up"


def brief(name):
    """Our own low thong under the skirt (the user, 2026-11-30: "shaped probably similar to how our leotard is in the crotch
    area, and cut low like the vanilla underwear", "maybe narrower"). It is the Aerobics leotard's own shell (our art,
    `AER_Leotard` in the ignored workbench) cut flat at BRIEF_TOP, so the crotch, the leg line and its turned edges are the
    leotard's, with a 5 mm cord round each hip from the front corner to the back one. The game's elf thong is the example for
    how low it sits in front, not copied: its string rides up to z 1.11-1.13 at the hips and behind [measured]."""
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(ROOT / "reference/game/workbench/aerobics.blend")) as (src, dst):
        dst.objects = ["AER_Leotard"]
    leo = dst.objects[0]
    P = np.array([tuple(leo.matrix_world @ v.co) for v in leo.data.vertices])
    F = [tuple(q.vertices) for q in leo.data.polygons]
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o)
    o = mesh(name, P, F)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, BRIEF_TOP), plane_no=(0, 0, 1), clear_outer=True)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])      # the cut leaves n-gons; tangents need tris or quads
    # The cut top is turned (the garment review, 2026-12-06: it was a raw edge): rolled TURN[0] in toward the body and
    # TURN[1] down inside the brief, as the leotard's leg edges are.
    from mathutils.bvhtree import BVHTree as _BVH
    surf = _BVH.FromBMesh(bm)
    edge = [e for e in bm.edges if e.is_boundary and all(v.co.z > BRIEF_TOP - .0005 for v in e.verts)]
    inward = lambda q: -Vector((q.x, q.y + .015, 0)).normalized()          # toward the body's axis [the pelvis' middle is at y -0.015]
    ret = bmesh.ops.extrude_edge_only(bm, edges=edge)
    turn_f = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMFace)]
    new_v = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in new_v:
        v.co += inward(v.co) * TURN[0]
    new_e = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMEdge) and all(x in set(new_v) for x in g.verts)]
    ret = bmesh.ops.extrude_edge_only(bm, edges=new_e)
    turn_f += [g for g in ret["geom"] if isinstance(g, bmesh.types.BMFace)]
    for v in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        q = surf.find_nearest(v.co - Vector((0, 0, TURN[1])))[0]
        v.co = q + inward(q) * TURN[0]
    bm.faces.index_update()
    turn_idx = [f.index for f in turn_f]
    bm.to_mesh(o.data)
    bm.free()
    P = co(o)
    top = P[P[:, 2] > BRIEF_TOP - .0005]
    corner = {(sx, sy): max((q for q in top if q[1] * sy > 0 and q[0] * sx > 0), key=lambda q: q[0] * sx) for sx in (1, -1) for sy in (1, -1)}
    V, F, sides, m, rad = [], [], 6, 36, .0020
    for sx in (1, -1):
        cf, cb = corner[(sx, 1)], corner[(sx, -1)]
        a0, a1 = math.atan2(cf[1], cf[0]), math.atan2(cb[1], cb[0])
        if sx < 0:                                                # round her right through 180 degrees
            a0, a1 = a0 % (2 * math.pi), a1 % (2 * math.pi)
        path = []
        for t in np.linspace(0, 1, m):
            ang = a0 + (a1 - a0) * t
            d = Vector((math.cos(ang), math.sin(ang), 0))
            zt = BRIEF_TOP - .003 + (CORD_PEAK - BRIEF_TOP + .003) * math.sin(math.pi * t)     # up over the hip bone and down again
            h = BT.ray_cast(Vector((0, 0, zt)) + d * .30, -d, .30)[0]
            q = np.array(h) + np.array(d) * CORD_OFF
            e = min(t, 1 - t) * (m - 1) / 4                       # the first and last four points run into the corners
            end = cf if t < .5 else cb
            path.append(q if e >= 1 else end + (q - end) * e + np.array([0, 0, -.003 * (1 - e)]))
        path = np.array(path)
        base = len(V)
        for i, q in enumerate(path):
            tan = path[min(i + 1, m - 1)] - path[max(i - 1, 0)]
            tan /= np.linalg.norm(tan)
            up = np.array([0, 0, 1.0])
            side = np.cross(tan, up)
            side /= np.linalg.norm(side)
            for k in range(sides):
                c = 2 * math.pi * k / sides
                V.append(q + rad * (math.cos(c) * side + math.sin(c) * up))
        F += [(base + i * sides + k, base + i * sides + (k + 1) % sides, base + (i + 1) * sides + (k + 1) % sides, base + (i + 1) * sides + k)
              for i in range(m - 1) for k in range(sides)]
        F += [tuple(base + k for k in range(sides))[::-1], tuple(base + (m - 1) * sides + k for k in range(sides))]     # its ends closed, sewn into the corners
    n_cloth = len(o.data.vertices)
    cord = mesh(name + "_Cord", V, F)
    for ob in bpy.context.view_layer.objects:
        ob.select_set(ob in (o, cord))
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    for p_ in o.data.polygons:
        p_.use_smooth = True
    for i in turn_idx:                                            # the turn is flat-shaded, so the outer face's normals at the top edge stay its own
        o.data.polygons[i].use_smooth = False
    while len(o.data.color_attributes):
        o.data.color_attributes.remove(o.data.color_attributes[0])
    o.vertex_groups.clear()
    o.modifiers.clear()
    P = co(o)
    set_uv(o, [("brief", (q[0] + .08) / .16 * (.5 if q[1] > -.01 else .5) + (0 if q[1] > -.01 else .5), (q[2] - .94) / .17) for q in P])   # front on the island's left half, back on its right; the cords with them
    N, G = near(P, .012), near(P)
    thigh = np.array([n.startswith(("Hip_", "Knee_")) for n in GROUPS])
    G[:, GI["Root_M"]] += G[:, thigh].sum(1)
    G[:, thigh] = 0
    grip = ss(BELT_LOW, BELT_LOW + .012, P[:, 2])[:, None]          # the cords under the girdle's band move with it, as the skirt's top there does
    weight(o, (1 - grip) * N + grip * G)
    o["part"] = "brief"
    front, back = top[top[:, 1] > 0], top[top[:, 1] < 0]
    low = P[(P[:, 2] < .96)]
    deep = np.array([to_skin(q) for q in P])
    print(f"OUT {name}: {len(P)} v, z {P[:, 2].min():.3f}..{P[:, 2].max():.3f}; at the top edge the front is {1000 * np.ptp(front[:, 0]):.0f} mm wide and the back "
          f"{1000 * np.ptp(back[:, 0]):.0f}; under the crotch (z < .96) {1000 * np.ptp(low[:, 0]):.0f} mm; to skin {1000 * deep.min():.1f}..{1000 * deep.max():.1f} mm "
          f"(median {1000 * np.median(deep):.1f})")
    return o


def to_skin(p):
    q, n, *_ = BT.find_nearest(Vector(p))
    return (Vector(p) - q).dot(n)

# --- UVs: every piece is laid in its own island from the way it was built (stage 5) -------------------------------------
# One 2048 atlas for the five items that go on the body (they share pieces); the skirt keeps the strip above v SKIRT_V0 - .015.
# name: (u0, v0, u1, v1, columns round a closed piece or 0, the island's real size in metres (along u, along v))
ISL = {"collar": (.02, .03, .72, .105, 256, (.70, .075)), "crown_band": (.74, .03, .98, .065, 96, (.60, .030)), "cuff": (.74, .07, .98, .105, 72, (.15, .030)),
       "plate": (.02, .115, .14, .21, 0, (.105, .085)), "disc": (.15, .115, .245, .21, 0, (.0355, .0355)), "plume": (.26, .115, .50, .155, 0, (.239, .036)),
       "brief": (.26, .16, .42, .21, 0, (.16, .17)), "band": (.44, .16, .60, .175, 0, (.60, .014)), "link": (.44, .18, .47, .21, 0, (.010, .009)),
       "ring": (.48, .18, .52, .21, 144, (.28, .011)), "gold": (.53, .18, .60, .21, 0, (.05, .05)), "drop": (.61, .16, .66, .21, 0, (.016, .13)),
       "cord": (.67, .16, .97, .175, 0, (.30, .016)),
       "plaque": (.02, .22, .362, .3665, 0, (.070, .030)), "bronze": (.37, .22, .40, .25, 0, (.02, .02))}        # the belt clasp with the badge: 10 texels a mm (shared/badge/README.md)
SKIRT_V0 = .385                                                   # the skirt was at .30; lowered 2026-12-01 to make room for the plaque
SISL = {"sole": (.02, .02, .42, .98, 0, (.106, .261)), "cord": (.45, .02, .95, .06, 0, (.40, .014)), "sband": (.45, .10, .95, .20, 72, (.215, .038)),
        "gold": (.45, .25, .60, .35, 0, (.05, .05))}


def set_uv(o, tags, isl=None):
    """Write UVMap from one (island, u, v) per vertex, u and v from 0 to 1 across the island. Round a closed piece the
    face that joins the last column to the first is laid past 1, and the island is scaled to hold it."""
    isl = ISL if isl is None else isl
    assert len(tags) == len(o.data.vertices), (o.name, len(tags), len(o.data.vertices))
    while len(o.data.uv_layers):
        o.data.uv_layers.remove(o.data.uv_layers[0])
    uv = o.data.uv_layers.new(name="UVMap")
    for p_ in o.data.polygons:
        t = [tags[i] for i in p_.vertices]
        u0, v0, u1, v1, closed, _ = isl[t[0][0]]
        us = [x[1] for x in t]
        if closed and max(us) - min(us) > .5:
            us = [x + 1 if x < .5 else x for x in us]
        span = 1 + 1 / closed if closed else 1
        for li, x, tag in zip(p_.loop_indices, us, t):
            uv.data[li].uv = (u0 + x / span * (u1 - u0), v0 + min(max(tag[2], 0), 1) * (v1 - v0))
