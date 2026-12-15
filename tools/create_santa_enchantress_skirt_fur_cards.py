"""Santa's Enchantress skirt: fur cards on the hem's fur band (SE_SkirtFurCards). Stage 3: the cards' shapes only.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_skirt_fur_cards.py -- [--save]

Route (pieces.json skirt_fur): the Sock Hop collar fur cards (tools/create_sock_hop_collar_fur.py, passed in game: the
collar read "like plaster" until they went on). Each tuft is the collar's tent: two faces meeting at a ridge, lying
along the pile, lifted off the fur and rising toward its tip (TILT), so its tip stands past the band's outline.

What differs from the collar: the band is no roll grid, so the roots are scattered over the band's outer face and its
bottom roll (SE_SkirtFur sides 0 and 2) at one per AREA mm2, and each tuft is walked over the band's surface along the
pile: down the hem's band and round its bottom roll, toward the edge on the slit's (FLOW: gravity on the hem, toward
the slit's edge up the slit, plus a pull in toward the body that carries the walk round a roll). Fewer on the flat face
(SKIP_FLAT left out at random more than DEPTH mm from an edge: the texture carries the pile there), all at the edges,
where the outline is.

Left for later stages, as the Sock Hop script does after skinning and layout: weights (each vertex the fur band's at
its root: the attribute fur_root holds it), and the sprite UVs (the UV layer FurSprite holds each vertex's place in its
cell, 0..1; the face attribute fur_cell its variant): stage 5 maps them into a free block of the clothes' atlas.

Every size is mine, from the collar's lighter set (the user picked it, 2026-11-26) unless marked.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
NAME, FUR, SKIRT, BODY = "SE_SkirtFurCards", "SE_SkirtFur", "SE_Skirt", "HUM_F_NKD_Body_A_Mesh"
COLL, MAT, ATTR, TAG = "SE_ClothesItem", "SE_Clothes", "SE_Region", 87
SOLE, CY = -0.00676, -0.0199
AREA = float(OPT.get("area", 33.0))          # mm2 per root (the collar's 5.5 x 6 mm)
SKIP = .30                                   # the collar's
SKIP_FLAT, DEPTH = .75, 12.0                 # more left out on the flat face, past DEPTH mm from the band's top or bottom [mine]
LENGTH = (7.0, 15.0)
WIDTH = (1.2, 1.7)
LIFT = .5
TILT = (.20, .32)
RIDGE = .5
K = 3
IN_PULL = .6                                 # the pull toward the body in the pile's direction (round the rolls) [mine]
VARIANTS = 4
SEED = 31
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-skirt-fur-cards.json"


def out(*a):
    print("OUT", *a, flush=True)


def main():
    t0 = time.time()
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    fur = bpy.data.objects[FUR]
    FV, FT = ml.world_mesh(fur, True)
    FTREE = BVHTree.FromPolygons(FV, FT, all_triangles=True)
    me = fur.data
    side = [0] * len(me.polygons)
    me.attributes["SE_Side"].data.foreach_get("value", side)
    MW = fur.matrix_world
    P = np.array([tuple(MW @ v.co) for v in me.vertices])
    HEM_Z = float(np.percentile(P[:, 2], 2))
    # the slit's edge: the fur's lowest points on her right front above the hem's band: its bottom roll there
    slit = P[(P[:, 0] < 0) & (P[:, 1] > CY) & (P[:, 2] > HEM_Z + .075)]
    # the band's top line: where the outer face comes down to the velvet (the thinnest points of the outer face)
    roots, rnorm = [], []
    rng = np.random.default_rng(SEED)
    for p in me.polygons:
        if side[p.index] == 1:
            continue
        vs = [MW @ me.vertices[i].co for i in p.vertices]
        for k in range(1, len(vs) - 1):
            a, b, c = vs[0], vs[k], vs[k + 1]
            area = (b - a).cross(c - a).length / 2 * 1e6
            n_ = area / AREA
            n = int(n_) + (1 if rng.random() < n_ - int(n_) else 0)
            for _ in range(n):
                u, v = rng.random(), rng.random()
                if u + v > 1:
                    u, v = 1 - u, 1 - v
                roots.append(a + (b - a) * u + (c - a) * v)
    out(f"{len(roots)} roots scattered on the band's outer face and its roll")
    skirt = bpy.data.objects[SKIRT]
    SV, ST = ml.world_mesh(skirt, True)
    STREE = BVHTree.FromPolygons(SV, ST, all_triangles=True)

    def flow(q, n):
        """The pile's direction at q (surface normal n): gravity on the hem's band, toward the slit's edge on the
        slit's, and a pull in toward the body; in the tangent plane."""
        g = Vector((0, 0, -1))
        if len(slit) and q.z > HEM_Z + .080:
            d = np.linalg.norm(slit - np.array(tuple(q)), axis=1)
            e = Vector(tuple(slit[int(np.argmin(d))])) - q
            if e.length > 1e-6:
                g = e.normalized()
        radial = Vector((q.x, q.y - CY, 0))
        if radial.length > 1e-6:
            g = g - radial.normalized() * IN_PULL
        t = g - n * g.dot(n)
        return t.normalized() if t.length > 1e-6 else None

    def depth_from_edge(q):
        """mm from the band's top line or its bottom, whichever is nearer: on the flat face both are far."""
        loc = STREE.find_nearest(q)[0]
        thick = (q - loc).length * 1000 if loc is not None else 99
        return thick                                # the fur stands thickest (12 mm) mid-band, thin at its top line

    verts, faces, normals, sprite, cell_of, root_of, owner = [], [], [], [], [], [], []
    tufts = 0
    for t_i, r0 in enumerate(roots):
        if tl.hash01(SEED, t_i, 4) < SKIP:
            continue
        loc, n0, _, _ = FTREE.find_nearest(r0)
        if loc is None:
            continue
        # the flat face: the outer face, far from the velvet's hem (the roll) and from the top line
        lowz = (loc.z - HEM_Z) * 1000
        thick = depth_from_edge(loc)
        flat = n0.z > -.3 and lowz > DEPTH + 8 and thick > 10.5
        if flat and tl.hash01(SEED, t_i, 5) < SKIP_FLAT:
            continue
        L = LENGTH[0] + (LENGTH[1] - LENGTH[0]) * tl.hash01(SEED, t_i, 1)
        w0 = WIDTH[0] + (WIDTH[1] - WIDTH[0]) * tl.hash01(SEED, t_i, 2)
        tilt = TILT[0] + (TILT[1] - TILT[0]) * tl.hash01(SEED, t_i, 3)
        cell = int(tl.hash01(SEED, t_i, 6) * VARIANTS)
        # walk along the pile over the band's surface, K steps
        S, N, T = [loc], [n0], []
        ok = True
        for s in range(K):
            d = flow(S[-1], N[-1])
            if d is None:
                ok = False
                break
            T.append(d)
            q, nq, _, _ = FTREE.find_nearest(S[-1] + d * (L / K / 1000))
            if q is None:
                ok = False
                break
            S.append(q)
            N.append(nq)
        if not ok:
            continue
        T.append(T[-1])
        ts = np.linspace(0, L, K + 1)
        w = w0 * (1 - (ts / L) ** 1.5) ** .7
        lift = LIFT + ts * tilt
        n_base = len(verts)
        for s in range(K + 1):
            B = T[s].cross(N[s]).normalized()
            base = S[s] + N[s] * (lift[s] / 1000)
            if s < K:
                for pnt, u in ((base - B * (w[s] / 1000), .5 - .5 * w[s] / w0), (base + N[s] * (RIDGE * w[s] / 1000), .5),
                               (base + B * (w[s] / 1000), .5 + .5 * w[s] / w0)):
                    verts.append(pnt)
                    normals.append(N[s])
                    sprite.append((u, ts[s] / L))
                    root_of.append(tuple(S[s]))
            else:
                verts.append(base)
                normals.append(N[s])
                sprite.append((.5, 1.0))
                root_of.append(tuple(S[s]))
        fs = []
        for s in range(K - 1):
            l0, r0_, b0 = n_base + 3 * s, n_base + 3 * s + 1, n_base + 3 * s + 2
            fs += [(r0_, r0_ + 3, l0 + 3, l0), (b0, b0 + 3, r0_ + 3, r0_)]
        l0, r0_, b0, tip = n_base + 3 * (K - 1), n_base + 3 * (K - 1) + 1, n_base + 3 * (K - 1) + 2, n_base + 3 * K
        fs += [(r0_, tip, l0), (b0, tip, r0_)]
        # each face must look away from the fur: wind it so
        # as triangles from the start, so the crossing test and the exported mesh split each quad alike (v2: 5 crossings
        # the test had not seen, the quads split the other way in the object)
        for f in fs:
            for t3 in ((f[0], f[1], f[2]), (f[0], f[2], f[3])) if len(f) == 4 else (f,):
                pa, pb, pc = verts[t3[0]], verts[t3[1]], verts[t3[2]]
                nn = (pb - pa).cross(pc - pa)
                faces.append(t3 if nn.dot(normals[t3[0]]) > 0 else tuple(reversed(t3)))
                cell_of.append(cell)
                owner.append(tufts)
        tufts += 1
    out(f"{tufts} tufts built, {len(faces)} faces, {time.time() - t0:.0f} s")

    # leave out tufts that cross the fur, the skirt, the body or one another (the collar's rule)
    owner = np.array(owner)
    tris, towner = [], []
    for f, o in zip(faces, owner):
        for q in ([f[0], f[1], f[2]], [f[0], f[2], f[3]]) if len(f) == 4 else ([f[0], f[1], f[2]],):
            tris.append(q)
            towner.append(o)
    towner = np.array(towner)
    ctree = BVHTree.FromPolygons(verts, tris, all_triangles=True)
    drop, why = set(), {}
    for name in [FUR, SKIRT, BODY] + [n for n in ("SE_SkirtPom", "SE_SkirtBow", "SE_SkirtBell") if n in bpy.data.objects]:
        tv, tt = ml.world_mesh(bpy.data.objects[name], True)
        hits = {int(towner[a]) for a, _ in ctree.overlap(BVHTree.FromPolygons(tv, tt, all_triangles=True))}
        why[name] = len(hits - drop)
        drop |= hits
    # a tuft walked round a tight roll can fold on itself: its own faces crossing (v1: 235 such pairs kept)
    selfx = {int(towner[a]) for a, b in ctree.overlap(ctree)
             if a != b and towner[a] == towner[b] and not set(tris[a]) & set(tris[b])}
    why["folded on itself"] = len(selfx - drop)
    drop |= selfx
    pairs = [(int(towner[a]), int(towner[b])) for a, b in ctree.overlap(ctree) if towner[a] != towner[b]]
    own = {max(p) for p in pairs if not (set(p) & drop)}
    why["one another"] = len(own)
    drop |= own
    keep_t = np.array([o not in drop for o in range(tufts)])
    out(f"left out {len(drop)} tufts: " + ", ".join(f"{k} {v}" for k, v in why.items()))

    per = 3 * K + 1
    keep_v = np.repeat(keep_t, per)
    new_id = np.cumsum(keep_v) - 1
    part = ml.Part()
    kf = [(tuple(int(new_id[i]) for i in f), c) for f, o, c in zip(faces, owner, cell_of) if keep_t[o]]
    part.add([verts[i] for i in range(len(verts)) if keep_v[i]], [f for f, _ in kf], [TAG] * len(kf))
    if NAME in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[NAME])
    obj, ntris = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR, provisional_uv=False)
    m = obj.data
    uv = m.uv_layers.new(name="FurSprite")
    SP = np.array(sprite)[keep_v]
    lv = np.empty(len(m.loops), np.int32)
    m.loops.foreach_get("vertex_index", lv)
    uv.data.foreach_set("uv", SP[lv].ravel())
    ca = m.attributes.new("fur_cell", "INT", "FACE")
    ca.data.foreach_set("value", [c for _, c in kf])
    ra = m.attributes.new("fur_root", "FLOAT_VECTOR", "POINT")
    ra.data.foreach_set("vector", np.array(root_of)[keep_v].ravel())
    m.normals_split_custom_set_from_vertices([tuple(n) for n, k_ in zip(normals, keep_v) if k_])
    obj.parent = rig
    obj.modifiers.new("Armature", "ARMATURE").object = rig

    fv, ft = ml.world_mesh(obj, True)
    own_, pairs_ = ml.crossings({NAME: (fv, ft), **{n: ml.world_mesh(bpy.data.objects[n], True) for n in (FUR, SKIRT, BODY, "SE_SkirtPom", "SE_SkirtBow", "SE_SkirtBell") if n in bpy.data.objects}})
    out(f"{NAME}: {int(keep_t.sum())} tufts, {len(m.vertices)} vertices, {ntris} triangles; crossings own {own_}, between {pairs_}")
    REPORT.write_text(json.dumps(dict(tufts=int(keep_t.sum()), built=tufts, left_out=why, triangles=ntris,
                                      settings=dict(AREA=AREA, SKIP=SKIP, SKIP_FLAT=SKIP_FLAT, DEPTH=DEPTH, LENGTH=LENGTH,
                                                    WIDTH=WIDTH, LIFT=LIFT, TILT=TILT, RIDGE=RIDGE, K=K, IN_PULL=IN_PULL)),
                                 indent=1))
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        out("saved", bpy.data.filepath)


main()
