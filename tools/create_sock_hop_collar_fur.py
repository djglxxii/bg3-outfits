"""Sock Hop Outfit: the collar's fur cards (SH_CollarFur), a fluffy edge for the faux-fur collar. Stages 3 to 5 for one piece,
run after the collar is skinned (tools/skin_sock_hop_dress.py) and the dress is laid out (tools/uv_sock_hop_dress.py); rerun
it whenever either is.

The user on 1.0.0.15 (2026-11-25): "the collar texture looks like plaster"; asked for fuzz, and took the recommendation of a
long-pile fur texture (tools/texture_sock_hop_dress.py, FUR) plus fur cards for the outline. The sheet's close-ups show a white
pile with a soft, wispy outline.

Each tuft is a tent: two faces meeting at a ridge, lying along the pile (round the roll from the neck edge over the top and
down the outer edge, as the texture's tufts: meshlib.roll_frame), lifted off the collar and rising toward its tip, so its tip
stands out past the collar's outline from any side. Tufts stand in rows across the ring (one row a section's line round the
roll), staggered, and shingle along each row: a tuft rooted further back lies over the next, everywhere higher by
ALONG x the row's TILT, more than the ridge of the next can rise (RIDGE x its width), so no two cross; a row's tufts are at most CAP of
the rows' spacing wide, so neighbouring rows never meet. Every tuft that still crosses the top, the collar, the body or
another tuft is left out (the export gate refuses crossings). One-sided faces suffice: both faces of a tent look away from the
collar, and the dress's material is CHAR_BASE_AlphaTest.

- Shading: each vertex takes the collar's normal at the point under it (custom normals), so a tuft shades as the pile.
- Weights: the collar's at the point under each vertex (skinlib.SkinSource), so tufts move with the collar.
- UVs: every tuft maps one of VARIANTS sprite cells in a block of the dress's atlas that no island uses (found here, recorded
  in review/collar-fur.json); tools/texture_sock_hop_dress.py draws the tufts' fibres there, their gaps cut out in alpha.
  The tent's left face takes the cell's left half, its right face the right, root at the bottom, tip at the top middle.

Every size here is mine. The user picked the lighter of two sets ("let's try lighter fur", 2026-11-26): rows 5.5 mm apart,
roots 6 mm, 30 % left out, 14,390 triangles; the other (4 mm, 5 mm, 25 %) had 25,400.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\sock-hop.blend --python-exit-code 1
      --python tools\\create_sock_hop_collar_fur.py -- [--save]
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
import skinlib as sl  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPTS = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)   # --row= --along= --skip= to weigh a lighter set
PROJECT = ROOT / "projects/sock-hop-dress"
COLL, MAT, ATTR, NAME = "SH_DressItem", "SH_Dress", "SH_Region", "SH_CollarFur"
TAG = 83                                     # SH_Region: the fur cards (the create scripts use 70-82)
NC, NX = 110, 24                             # tools/create_sock_hop_top.py: the collar's sections, and points round each
UNDER = 3 * NX // 4                          # the point in the middle of the roll's underside
PIECES = ["SH_Top", "SH_Collar", "SH_Belt", "SH_Buckle", "SH_Skirt", "SH_Bloomers",    # the atlas's islands (uv_sock_hop_dress.py)
          "SH_ScarfBand", "SH_ScarfKnot", "SH_ScarfEnds"]                         # the scarf (--scarf): a rerun keeps clear of it
SIZE = 4096
ROW = float(OPTS.get("row", 5.5))            # mm between rows, on the roll's centre line
ALONG = float(OPTS.get("along", 6.0))        # mm between roots along a row
LENGTH = (7.0, 15.0)                         # mm
WIDTH = (1.2, 1.7)                           # mm, half width at the root
CAP = 0.42                                   # a tuft's half width at most this share of the rows' spacing there
LIFT = 0.5                                   # mm off the collar at the root
TILT = (0.20, 0.32)                          # mm of rise a mm along (11-18 deg), one for each row: a row's tufts share it
                                             # (a later tuft rising faster could reach the one over it)
SKIP = float(OPTS.get("skip", 0.30))         # share of tufts left out at random: full rows read as a brush
RIDGE = 0.5                                  # the ridge stands RIDGE x the half width above the tent's edges (27 deg faces)
K = 3                                        # segments along a tuft
F_FROM, F_TO = 1.5, 21.0                     # roots between these steps round the roll (0 under it, NX/4 the neck edge)
CLEAR = 0.5                                  # mm a tuft keeps from the top
VARIANTS, BLOCK, MARGIN = 4, 128, 1          # sprite cells across one BLOCK x BLOCK px square; texels kept clear at a cell's edge
SEED = 29


def log(*a):
    print("OUT", *a, flush=True)


def sample(G, i, F):
    """Bilinear point of grid G (nc + 1, nx, k) at fractional section i and step F round the roll."""
    i = np.clip(np.asarray(i, float), 0, NC - 1e-9)
    J = UNDER + FLOW * np.asarray(F, float)
    j0 = np.floor(J).astype(int)
    tj = (J - j0)[:, None]
    i0 = np.floor(i).astype(int)
    ti = (i - i0)[:, None]
    a, b = G[i0, j0 % NX], G[i0, (j0 + 1) % NX]
    c, d = G[i0 + 1, j0 % NX], G[i0 + 1, (j0 + 1) % NX]
    return (a * (1 - tj) + b * tj) * (1 - ti) + (c * (1 - tj) + d * tj) * ti


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def sprite_block():
    """A BLOCK px square (at SIZE) at least 24 px from every island of the dress's atlas, found on a quarter-size raster."""
    q = 4
    meshes = [tl.mesh_arrays(bpy.data.objects[n], split=(0, 0)) for n in PIECES]
    idx = tl.bake_texels(meshes, SIZE // q)["idx"]
    at = tl.free_block(SIZE // q, idx, BLOCK // q, 24 // q, step=4)
    if at is None:
        raise RuntimeError(f"no free {BLOCK} px block in the dress's atlas for the fur sprites")
    return at[0] * q, at[1] * q


def main():
    global FLOW
    t0 = time.time()
    col = bpy.data.objects["SH_Collar"]
    m = tl.mesh_arrays(col, split=(0, 0))
    vid, _ = ml.tube_grid(m["ls"], m["lt"], m["lv"], len(m["co"]), NC, NX)
    R3 = np.array(col.matrix_world, float)[:3, :3]
    vn = np.array([v.normal[:] for v in col.data.vertices]) @ R3.T
    FLOW, A_tab, X_tab, half_len = ml.roll_frame(m["co"][vid[0]], UNDER)
    rows = max(1, round(half_len / ROW))
    di = NC / rows
    block = sprite_block()
    cw, ch = BLOCK // VARIANTS, BLOCK
    rng_seed = SEED

    verts, faces, normals, uvs, base_pts, owner = [], [], [], [], [], []
    tufts = 0
    Fs = np.linspace(0, NX, NX * 8 + 1)
    for h in (0, 1):
        G = m["co"][vid[h]]
        Nn = vn[vid[h]]
        for r in range(rows):
            g = r if h == 0 else 2 * rows - 1 - r            # row number round the whole ring: stagger and seeds continue
            i = (r + 0.5) * di
            tilt = TILT[0] + (TILT[1] - TILT[0]) * tl.hash01(rng_seed, g, -1, 9)
            P = sample(G, np.full(len(Fs), i), Fs)
            arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) * 1000
            a0, a1 = np.interp([F_FROM, F_TO], Fs, arc)
            k = 0
            while True:
                jit = tl.hash01(rng_seed, g, k, 0) - 0.5
                ar = a0 + (k + 0.5 * (g % 2) + 0.4 * jit) * ALONG
                if ar > a1:
                    break
                L = LENGTH[0] + (LENGTH[1] - LENGTH[0]) * tl.hash01(rng_seed, g, k, 1)
                w0 = WIDTH[0] + (WIDTH[1] - WIDTH[0]) * tl.hash01(rng_seed, g, k, 2)
                cell = int(tl.hash01(rng_seed, g, k, 3) * VARIANTS)
                k += 1
                if tl.hash01(rng_seed, g, k, 4) < SKIP:
                    continue
                t = np.linspace(0, L, K + 1)
                a = ar + t
                if a[-1] > arc[-1]:
                    continue
                F = np.interp(a, arc, Fs)
                S = sample(G, np.full(K + 1, i), F)
                N = unit(sample(Nn, np.full(K + 1, i), F))
                Fa = np.interp(a - 0.25, arc, Fs), np.interp(a + 0.25, arc, Fs)
                T = sample(G, np.full(K + 1, i), Fa[1]) - sample(G, np.full(K + 1, i), Fa[0])
                T = unit(T - N * (T * N).sum(1, keepdims=True))
                B = unit(np.cross(T, N))
                Di = (sample(G, np.full(K + 1, i + 0.05), F) - sample(G, np.full(K + 1, i - 0.05), F)) / 0.1
                spacing = np.linalg.norm(Di, axis=1) * di * 1000
                w = np.minimum(w0 * (1 - (t / L) ** 1.5) ** 0.7, CAP * spacing)
                lift = LIFT + t * tilt
                mm = 0.001
                base = S + N * (lift * mm)[:, None]
                Lb = base - B * (w * mm)[:, None]
                Rb = base + B * (w * mm)[:, None]
                Rg = base + N * (RIDGE * w * mm)[:, None]
                n0 = len(verts)
                # vertices: per segment start k < K: left edge, ridge, right edge; then the tip
                vs, ns, us = [], [], []
                for s in range(K):
                    for p, u in ((Lb[s], 0.5 - 0.5 * w[s] / w0), (Rg[s], 0.5), (Rb[s], 0.5 + 0.5 * w[s] / w0)):
                        vs.append(p)
                        ns.append(N[s])
                        us.append((u, t[s] / L))
                vs.append(base[K])
                ns.append(N[K])
                us.append((0.5, 1.0))
                fs = []
                for s in range(K - 1):
                    l0, r0, b0 = n0 + 3 * s, n0 + 3 * s + 1, n0 + 3 * s + 2
                    l1, r1, b1 = l0 + 3, r0 + 3, b0 + 3
                    fs += [(r0, r1, l1, l0), (b0, b1, r1, r0)]
                l0, r0, b0, tip = n0 + 3 * (K - 1), n0 + 3 * (K - 1) + 1, n0 + 3 * (K - 1) + 2, n0 + 3 * K
                fs += [(r0, tip, l0), (b0, tip, r0)]
                verts += vs
                normals += ns
                for u, v in us:
                    uvs.append(((block[0] + cell * cw + MARGIN + u * (cw - 2 * MARGIN)) / SIZE,
                                (block[1] + MARGIN + v * (ch - 2 * MARGIN)) / SIZE))
                base_pts += [S[min(s, K)] for s in range(K) for _ in range(3)] + [S[K]]
                faces += fs
                owner += [tufts] * len(fs)
                tufts += 1
    V = np.array(verts)
    log(f"{tufts} tufts in {2 * rows} rows ({ROW} mm apart on the centre line, {half_len:.0f} mm a half), {len(faces)} faces, "
        f"{time.time() - t0:.0f} s")

    # every face must look away from the collar: its Newell normal along the collar's
    Nv = np.array(normals)
    bad = 0
    for f in faces:
        p = V[list(f)]
        nn = np.cross(p[1] - p[0], p[2] - p[0])
        bad += float(nn @ Nv[f[0]]) <= 0
    if bad:
        raise RuntimeError(f"{bad} faces wound toward the collar")

    # leave out tufts that cross the top, the collar, the body, or one another
    owner = np.array(owner)
    tris, towner = [], []
    for f, o in zip(faces, owner):
        for q in ([f[0], f[1], f[2]], [f[0], f[2], f[3]]) if len(f) == 4 else ([f[0], f[1], f[2]],):
            tris.append(q)
            towner.append(o)
    towner = np.array(towner)
    fur = BVHTree.FromPolygons([Vector(v) for v in V], tris, all_triangles=True)
    drop, why = set(), {}
    for name in ("SH_Top", "SH_Collar", "HUM_F_NKD_Body_A_Mesh"):
        tv, tt = ml.world_mesh(bpy.data.objects[name], True)
        hits = {int(towner[a]) for a, _ in fur.overlap(BVHTree.FromPolygons(tv, tt, all_triangles=True))}
        why[name] = len(hits - drop)
        drop |= hits
    tv, tt = ml.world_mesh(bpy.data.objects["SH_Top"], True)
    top = BVHTree.FromPolygons(tv, tt, all_triangles=True)
    near = {int(owner_v) for owner_v, v in zip(np.repeat(np.arange(tufts), 3 * K + 1), V)
            if (top.find_nearest(Vector(v), CLEAR * 0.001)[0] is not None)}
    why["near the top"] = len(near - drop)
    drop |= near
    pairs = [(int(towner[a]), int(towner[b])) for a, b in fur.overlap(fur) if towner[a] != towner[b]]
    own = {max(p) for p in pairs if not (set(p) & drop)}
    why["one another"] = len(own)
    drop |= own
    keep_t = np.array([o not in drop for o in range(tufts)])
    log(f"left out {len(drop)} tufts: " + ", ".join(f"{k} {v}" for k, v in why.items()))

    # the kept tufts as a part, renumbered
    keep_v = np.repeat(keep_t, 3 * K + 1)
    new_id = np.cumsum(keep_v) - 1
    part = ml.Part()
    kept_faces = [tuple(int(new_id[i]) for i in f) for f, o in zip(faces, owner) if keep_t[o]]
    part.add([Vector(v) for v in V[keep_v]], kept_faces, [TAG] * len(kept_faces))
    obj, ntris = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR, provisional_uv=False)
    me = obj.data
    uv = me.uv_layers.new(name="UVMap")
    UVk = np.array(uvs)[keep_v]
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    uv.data.foreach_set("uv", UVk[lv].ravel())
    me.normals_split_custom_set_from_vertices([tuple(n) for n in Nv[keep_v]])
    src = sl.SkinSource(col)
    weights = [sl.finish(src.weights_at(Vector(p))) for p, k_ in zip(base_pts, keep_v) if k_]
    sl.bind(obj, bpy.data.objects["Armature"], weights)

    # check again what will be exported: no crossings with anything, none among the kept tufts
    fv, ft = ml.world_mesh(obj, True)
    own_, pairs_ = ml.crossings({NAME: (fv, ft), **{n: ml.world_mesh(bpy.data.objects[n], True) for n in ("SH_Top", "SH_Collar")}},
                               against=None)
    log(f"{NAME}: {int(keep_t.sum())} tufts, {len(me.vertices)} vertices, {ntris} triangles; crossings own {own_}, between {pairs_}")
    if own_[NAME] or any(NAME in k for k in pairs_):
        raise RuntimeError(f"{NAME} still crosses: own {own_[NAME]}, {pairs_}")
    info = dict(block=list(block), size=BLOCK, variants=VARIANTS, cell=[cw, ch], margin=MARGIN, tufts=int(keep_t.sum()),
                built=tufts, left_out=why, vertices=len(me.vertices), triangles=ntris, rows=2 * rows,
                settings=dict(ROW=ROW, ALONG=ALONG, LENGTH=LENGTH, WIDTH=WIDTH, CAP=CAP, LIFT=LIFT, TILT=TILT, SKIP=SKIP, RIDGE=RIDGE,
                              K=K, F_FROM=F_FROM, F_TO=F_TO, CLEAR=CLEAR, flow=FLOW))
    (PROJECT / "review/collar-fur.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    log("review/collar-fur.json", json.dumps({k: info[k] for k in ("block", "tufts", "triangles", "left_out")}))
    if SAVE:
        bpy.ops.wm.save_mainfile()
        log("saved", bpy.data.filepath)


if __name__ == "__main__":
    main()
