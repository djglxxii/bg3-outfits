"""Tangerine Tide tee: measure a Marvelous Designer drape on the true body and render it in clay, alone and worn
(tools/tangerine_tide_md_tee.py makes the drape). Reads a read-only copy of the workbench; saves nothing to it.

  tools\\bin\\blender.cmd --background reference/game/tangerine-tide/md/workbench-snapshot.blend --python-exit-code 1
      --python tools/render_tangerine_tide_md_tee.py -- tag=v1 [frame=1200] [res=800] [render=1] [raking=1]
          reference/game/tangerine-tide/md/tee/measure-<tag>.json, sections-<tag>.json and render-<tag>/*.png
  python tools/render_tangerine_tide_md_tee.py sheets tag=v1
          projects/tangerine-tide/pattern/tee-drape-alone.png, tee-drape-worn.png (then strip their metadata)

Pattern coordinates: MD writes each drape vertex's flat position as its UV, in its own units and on its rescaled
piece; each piece's UVs are fitted per axis (and for flips) to the drafted outline in tee.json, so every vertex gets
its place on the pattern in mm. Guide rows (stripes, z 120 and 117.9) are the drape's iso-lines of the pattern's y.
True body: the workbench's HUM_F_NKD_Body_A_Mesh in the rest pose (tee-avatar.obj, the MD avatar, has the bust
smoothed). Stand-off: along a ray outward from the torso's centre (0, -10 mm), cloth minus skin, and the tape line
(convex hull of the torso's section without the arms) minus skin. Views are flipped to the game's handedness (as the
other review renders): her left on the right of a front view.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
D = ROOT / "reference/game/tangerine-tide/md/tee"
PAT = ROOT / "projects/tangerine-tide/pattern"
SOLE = -0.00676
YC = -0.010
NAMES = {"Front": "front", "Back": "back", "Sleeve L": "sleeve_L", "Sleeve R": "sleeve_R"}
ARM = dict(J=np.array([151.98, -32.59, 1476.31]) / 1000, ax=np.array([0.83, -0.06, -0.555]),
           up=np.array([0.553, -0.04, 0.832]))
ARM_GROUPS = ("Shoulder_", "Elbow", "Wrist", "Finger")      # matched anywhere in the group name
VIEWS_ALONE = [("front", (0, 1, 0.06)), ("back", (0, -1, 0.06)), ("her left", (1, 0, 0.04)), ("her right", (-1, 0, 0.04)),
               ("3-4 front", (0.7, 1, 0.12)), ("3-4 back", (-0.7, -1, 0.12)), ("from above, into the neck", (0.02, 0.3, 1)),
               ("from below", (0.02, 0.3, -1))]
VIEWS_WORN = [("front", (0, 1, 0.04)), ("back", (0, -1, 0.04)), ("her left", (1, 0, 0.03)), ("her right", (-1, 0, 0.03)),
              ("3-4 front left", (0.75, 1, 0.08)), ("3-4 back right", (-0.75, -1, 0.08))]
# close-ups: name, view direction, target (m, z above the sole), ortho size (m)
CLOSE = [("V-neck", (0, 1, 0.1), (0, 0.06, 1.455), 0.22),
         ("sleeve and cap (her left)", (1, 0.15, 0.05), (0.16, -0.02, 1.43), 0.26),
         ("underarm (her left, from below front)", (0.55, 0.75, -0.45), (0.13, 0.0, 1.40), 0.22),
         ("bust from the side (her left)", (1, 0, 0.02), (0.05, 0.03, 1.36), 0.32),
         ("hem, front", (0, 1, 0.1), (0, 0.04, 1.175), 0.34),
         ("hem, side (her right)", (-1, 0, 0.05), (-0.06, -0.01, 1.175), 0.30)]
# the side under each arm, from the front three-quarter (the user circled the folds there on drape v5i), alone and worn
SIDE_CLOSE = [("side under the arm, her left (front 3-4)", (0.8, 0.6, 0.05), (0.12, 0.0, 1.335), 0.24),
              ("side under the arm, her right (front 3-4)", (-0.8, 0.6, 0.05), (-0.12, 0.0, 1.335), 0.24)]
RAKE = [("front, stripe zone", "front", (0, 0.1, 1.29), 0.30), ("front, bust and V", "front", (0, 0.1, 1.44), 0.30),
        ("back, stripe zone", "back", (0, -0.1, 1.29), 0.30), ("back, shoulder blades", "back", (0, -0.1, 1.46), 0.30),
        ("her left side", "right", (0.1, 0.0, 1.33), 0.32), ("her right side", "left", (-0.1, 0.0, 1.33), 0.32)]
GUIDE_VIEWS = [("guides front", (0, 1, 0.04)), ("guides back", (0, -1, 0.04)), ("guides her left", (1, 0, 0.03))]


# ---------------------------------------------------------------------------------------------------- flat geometry
def poly_dist(Q, L):
    """Distance from each point of Q (n, 2) to the closed polyline L (m, 2)."""
    A, B = L, np.roll(L, -1, axis=0)
    e = B - A
    ll = np.maximum((e ** 2).sum(1), 1e-12)
    t = np.clip(((Q[:, None, :] - A[None]) * e[None]).sum(2) / ll[None], 0, 1)
    P = A[None] + t[..., None] * e[None]
    return np.sqrt(((Q[:, None, :] - P) ** 2).sum(2)).min(1)


def edge_pts(piece, names):
    """The drafted outline points of the named edges (closed polyline indices from tee.json)."""
    P = np.array(piece["points"], float)[:, :2]
    out = []
    for nm in names:
        i, j = piece["edges"][nm]
        k = i
        while True:
            out.append(P[k])
            if k == j:
                break
            k = (k + 1) % len(P)
    return np.array(out)


def fit_uv(uv, bnd, outline):
    """Map MD's UVs to the drafted pattern (mm): per axis by the bounding boxes, trying swaps and flips; the one whose
    boundary lies closest to the drafted outline. Returns (flat points, mean and max boundary residual mm, choice)."""
    best = None
    lo, hi = outline.min(0), outline.max(0)
    for swap in (False, True):
        U = uv[:, ::-1] if swap else uv
        ulo, uhi = U.min(0), U.max(0)
        for fx in (1, -1):
            for fy in (1, -1):
                F = np.empty_like(U)
                for k, f in ((0, fx), (1, fy)):
                    t = (U[:, k] - ulo[k]) / (uhi[k] - ulo[k])
                    F[:, k] = lo[k] + (t if f > 0 else 1 - t) * (hi[k] - lo[k])
                d = poly_dist(F[bnd], outline)
                if best is None or d.mean() < best[1]:
                    best = (F, float(d.mean()), float(d.max()), (swap, fx, fy))
    return best


def iso(Vp, Fl, tris, k, val):
    """Points where the drape crosses the pattern line Fl[:, k] == val (one per crossed triangle edge, deduplicated
    per edge): (3D points, the flat points)."""
    f = Fl[:, k] - val
    seen, P3, P2 = set(), [], []
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            key = (min(a, b), max(a, b))
            if key in seen or (f[a] > 0) == (f[b] > 0):
                continue
            seen.add(key)
            s = f[a] / (f[a] - f[b])
            P3.append(Vp[a] + s * (Vp[b] - Vp[a]))
            P2.append(Fl[a] + s * (Fl[b] - Fl[a]))
    return np.array(P3), np.array(P2)


def at_flat(Vp, Fl, tris, x, y):
    """The drape's point at pattern position (x, y): barycentric in the flat triangle that holds it."""
    q = np.array([x, y])
    for t in tris:
        a, b, c = Fl[t[0]], Fl[t[1]], Fl[t[2]]
        m = np.array([b - a, c - a]).T
        if abs(np.linalg.det(m)) < 1e-9:
            continue
        u, v = np.linalg.solve(m, q - a)
        if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
            return Vp[t[0]] + u * (Vp[t[1]] - Vp[t[0]]) + v * (Vp[t[2]] - Vp[t[0]])
    i = int(np.argmin(((Fl - q) ** 2).sum(1)))
    return Vp[i]


def section(V, tris, z):
    """Segments where the plane at height z cuts the triangles: (n, 2, 2) x, y."""
    T = np.asarray(tris)
    Z = V[:, 2] - z
    pts, ok = [], []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        za, zb = Z[T[:, a]], Z[T[:, b]]
        m = (za > 0) != (zb > 0)
        s = np.where(m, za / np.where(m, za - zb, 1), 0)
        pts.append((V[T[:, a]] + s[:, None] * (V[T[:, b]] - V[T[:, a]]))[:, :2])
        ok.append(m)
    ok = np.array(ok).T
    pts = np.stack(pts, 1)
    two = ok.sum(1) == 2
    out = [pts[i][ok[i]] for i in np.nonzero(two)[0]]
    return np.array(out).reshape(-1, 2, 2)


# ======================================================================================================== Blender
def blender_main(opts):
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import mdlib
    import mdsew

    tag, frame = opts.get("tag", "v1"), opts.get("frame", "1200")
    out = D / f"render-{tag}"
    out.mkdir(parents=True, exist_ok=True)
    pat = json.loads((PAT / "tee.json").read_text())
    PCS = {p["name"]: p for p in pat["pieces"]}
    notes = pat["notes"]
    st, rows = notes["stations_cm"], notes["guide_rows_flat_y_mm"]
    scene = bpy.context.scene
    bpy.data.objects["Armature"].data.pose_position = "REST"
    bpy.context.view_layer.update()
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = True
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    dg = bpy.context.evaluated_depsgraph_get()
    bm_body = bmesh.new()
    bm_body.from_object(body, dg)
    bm_body.transform(body.matrix_world)
    bmesh.ops.triangulate(bm_body, faces=bm_body.faces[:])
    bm_body.verts.ensure_lookup_table()
    body_bvh = BVHTree.FromBMesh(bm_body)
    BV = np.array([v.co[:] for v in bm_body.verts])
    BT = [[v.index for v in f.verts] for f in bm_body.faces]
    # arms: vertices weighted mostly to the arm bones (the hull and the sections leave them out)
    gi = {g.index: g.name for g in body.vertex_groups}
    armw = np.zeros(len(body.data.vertices))
    for v in body.data.vertices:
        armw[v.index] = sum(g.weight for g in v.groups if any(k in gi[g.group] for k in ARM_GROUPS))
    torso = armw < 0.5
    assert len(armw) == len(BV), "the body's evaluated mesh must keep its vertex order"

    # the MD avatar (tee-avatar.obj: MD frame, metres, y up), for crossings
    AV, AF = [], []
    form = opts.get("form", "")                 # "" = tee-avatar.obj (drapes v1-v4); "v5" = tee/avatar-v5.obj (the bra form)
    av_file = D / f"avatar-{form}.obj" if form else D.parent / "tee-avatar.obj"
    for line in open(av_file):
        if line.startswith("v "):
            x, y, z = (float(t) for t in line.split()[1:4])
            AV.append((x, z, y))
        elif line.startswith("f "):
            AF.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]][::-1])
    avatar_bvh = BVHTree.FromPolygons(AV, AF)

    # ------------------------------------------------------------------ the drape, its pattern coordinates
    V, pieces, UV = mdlib.read_obj(str(D / f"drape-{tag}-{frame}.obj"), uv=True)
    objs, data = [], {}
    for mdname, faces in pieces:
        if mdname.startswith("Hold"):                    # the hem holders (drape v6+): simulation aids, not the tee
            continue
        name = NAMES[mdname]
        used = sorted({i for f in faces for i in f})
        idx = {v: j for j, v in enumerate(used)}
        Vp = V[used]
        tris = []
        for f in faces:
            g = [idx[i] for i in f]
            tris += [[g[0], g[k], g[k + 1]] for k in range(1, len(g) - 1)]
        tris = np.array(tris)
        ec = {}
        for t in tris:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                ec[(min(a, b), max(a, b))] = ec.get((min(a, b), max(a, b)), 0) + 1
        bnd = sorted({v for e, c in ec.items() if c == 1 for v in e})
        outline = np.array(PCS[name]["points"], float)[:, :2]
        Fl, res_mean, res_max, choice = fit_uv(UV[used], bnd, outline)
        data[name] = dict(V=Vp, F=Fl, T=tris, bnd=np.array(bnd), fit=(round(res_mean, 2), round(res_max, 2), choice))
        me = bpy.data.meshes.new(f"MD_{name}")
        me.from_pydata([tuple(p) for p in Vp], [], [list(t) for t in tris])
        me.update()
        ob = bpy.data.objects.new(f"MD_{name}", me)
        scene.collection.objects.link(ob)
        objs.append(ob)
    # outward: most normals point away from the torso's axis
    for ob in objs:
        me = ob.data
        out_ = 0
        for p in me.polygons:
            c = p.center
            out_ += 1 if Vector((c.x, c.y - YC, 0)).dot(p.normal) > 0 else -1
        if out_ < 0:
            for p in me.polygons:
                p.flip()
            me.update()
        for p in me.polygons:
            p.use_smooth = True
    print("FIT", {n: d["fit"] for n, d in data.items()},
          "mean x", {n: round(float(d["V"][:, 0].mean() * 1000), 1) for n, d in data.items()}, flush=True)
    bm = bmesh.new()
    for ob in objs:
        bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    cloth_bvh = BVHTree.FromBMesh(bm)
    W = np.array([v.co[:] for v in bm.verts])
    weld = bpy.data.meshes.new("MD_Tee")
    bm.to_mesh(weld)
    for p in weld.polygons:
        p.use_smooth = True
    tee = bpy.data.objects.new("MD_Tee", weld)
    scene.collection.objects.link(tee)
    tee.hide_render = True

    def zc(z):
        return (z - SOLE) * 100

    def zm(zcm):
        return SOLE + zcm / 100

    def skin(p):
        """Signed distance (mm) from p to the true body (negative: inside)."""
        loc, nrm, _, _ = body_bvh.find_nearest(Vector(p))
        d = (Vector(p) - loc).length * 1000
        return d if (Vector(p) - loc).dot(nrm) >= 0 else -d

    def ang(P):
        return (np.degrees(np.arctan2(P[:, 0], P[:, 1] - YC)) + 360) % 360       # 0 front, 90 her left (+x)

    # ------------------------------------------------------------------ the tape line: hull of the torso's section
    # the body is coarse (9,359 vertices: a 1 cm slab holds 17 torso vertices at the waist), so the tape line is taken
    # from exact sections of the torso's triangles (all three vertices off the arms), every 2.5 mm
    TT = np.array([t for t in BT if torso[t].all()])
    TS = {}
    for zcm in np.arange(110.0, 162.0, 0.25):
        seg = section(BV, TT, zm(zcm)).reshape(-1, 2) * 1000
        TS[round(float(zcm), 2)] = seg
    TV = np.vstack([np.column_stack([p, np.full(len(p), zm(z) * 1000)]) for z, p in TS.items() if len(p)])

    def hull_at(zcm):
        seg = section(BV, TT, zm(zcm)).reshape(-1, 2) * 1000
        return mdsew.convex_hull_2d(seg)

    def ray_hit(poly, tdeg):
        d = np.array([math.sin(math.radians(tdeg)), math.cos(math.radians(tdeg))])
        c = np.array([0, YC * 1000])
        best = None
        A, B = poly, np.roll(poly, -1, axis=0)
        for a, b in zip(A, B):
            m = np.array([d, a - b]).T
            if abs(np.linalg.det(m)) < 1e-9:
                continue
            r, s = np.linalg.solve(m, a - c)
            if r > 0 and 0 <= s <= 1:
                best = r if best is None else max(best, r)
        return best

    def ray_r(bvh, zcm, tdeg):
        d = Vector((math.sin(math.radians(tdeg)), math.cos(math.radians(tdeg)), 0))
        c = Vector((0, YC, zm(zcm)))
        hit = bvh.ray_cast(c, d, .5)
        return None if hit[0] is None else (hit[0] - c).length * 1000

    heights = {"bust 139.6": st["bust"], "underbust 132.0": st["underbust"], "waist 123.0": st["waist"],
               "band top 120.0": st["band_top"], "tuck 117.9": st["tuck"], "hem +0.2 (116.1)": st["hem"] + 0.2}
    angles = {"front": 0, "front 20 L": 20, "side L": 90, "back": 180, "side R": 270, "front 20 R": 340}
    standoff = {}
    for hn, z in heights.items():
        H = hull_at(z)
        row = {}
        for an, t in angles.items():
            rc, rs, rt = ray_r(cloth_bvh, z, t), ray_r(body_bvh, z, t), ray_hit(H, t)
            row[an] = dict(cloth_off_skin=None if rc is None or rs is None else round(rc - rs, 1),
                           tape_off_skin=None if rt is None or rs is None else round(rt - rs, 1),
                           cloth_off_tape=None if rc is None or rt is None else round(rc - rt, 1))
        standoff[hn] = row

    # ------------------------------------------------------------------ hull depth (torso without arms)
    Pf, Pb = data["front"]["V"] * 1000, data["back"]["V"] * 1000
    Bmm = TV
    hf, hb = mdsew.hull_depth(Pf, Bmm, dz=5.0), mdsew.hull_depth(Pb, Bmm, dz=5.0)
    # the same against the MD avatar's body (tee-avatar-body.obj: the true body with the bust points smoothed, as a tee
    # sits over a bra; same vertices in the same order, MD frame)
    AB, ABF = [], []
    for line in open(D / f"form-{form}-body.obj" if form else D.parent / "tee-avatar-body.obj"):
        if line.startswith("v "):
            x, y, z = (float(t) for t in line.split()[1:4])
            AB.append((x, z, y))
        elif line.startswith("f "):
            f = [int(t.split("/")[0]) - 1 for t in line.split()[1:]][::-1]
            ABF += [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
    AB = np.array(AB)
    if form:                                    # the form's own (subdivided) triangles: new vertices are all torso
        torso_f = np.r_[torso, np.ones(len(AB) - len(torso), bool)]
        TTa = np.array([t for t in ABF if torso_f[list(t)].all()])
    else:
        TTa = TT
    TVa = np.vstack([np.column_stack([p, np.full(len(p), zm(z) * 1000)])
                     for z in np.arange(110.0, 162.0, 0.25) for p in [section(AB, TTa, zm(z)).reshape(-1, 2) * 1000] if len(p)])
    hfa = mdsew.hull_depth(Pf, TVa, dz=5.0)

    def region(P, h, m, label):
        if not m.any():
            return dict(region=label, points=0)
        k = np.argmax(np.where(m, h, -1e9))
        return dict(region=label, points=int(m.sum()), max_mm=round(float(h[k]), 1), p95_mm=round(float(np.percentile(h[m], 95)), 1),
                    where_z_cm=round(zc(P[k, 2] / 1000), 1), where_x_mm=round(float(P[k, 0]), 1))
    zf, zb = zc(Pf[:, 2] / 1000), zc(Pb[:, 2] / 1000)
    hull = [region(Pf, hf, (np.abs(Pf[:, 0]) < 30) & (zf > 135) & (zf < 144), "cleavage: front, |x| < 30 mm, z 135-144"),
            region(Pf, hfa, (np.abs(Pf[:, 0]) < 30) & (zf > 135) & (zf < 144), "cleavage, against the avatar's (bra-smoothed) hull"),
            region(Pf, hfa, (np.abs(Pf[:, 0]) >= 30) & (np.abs(Pf[:, 0]) < 110) & (zf > 128) & (zf < 136),
                   "under the bust, against the avatar's hull"),
            region(Pf, hf, (np.abs(Pf[:, 0]) >= 30) & (np.abs(Pf[:, 0]) < 110) & (zf > 128) & (zf < 136),
                   "under the bust: front, |x| 30-110 mm, z 128-136"),
            region(Pb, hb, (np.abs(Pb[:, 0]) < 50) & (zb > 117) & (zb < 128), "small of the back: back, |x| < 50 mm, z 117-128"),
            region(Pf, hf, np.ones(len(Pf), bool), "front, anywhere"), region(Pb, hb, np.ones(len(Pb), bool), "back, anywhere")]

    # cut-throughs: body (torso and arms), tape line, cloth
    secs = {}
    allV = np.vstack([data[n]["V"] for n in data])
    allT, off = [], 0
    for n in data:
        allT.append(data[n]["T"] + off)
        off += len(data[n]["V"])
    allT = np.vstack(allT)
    for lab, z in (("bust 139.6", st["bust"]), ("underbust 132.0", st["underbust"]), ("waist 123.0", st["waist"])):
        secs[lab] = dict(z_cm=z, body=(section(BV, BT, zm(z)) * 1000).round(2).tolist(),
                         cloth=(section(allV, allT, zm(z)) * 1000).round(2).tolist(), tape=hull_at(z).round(2).tolist())
    (D / f"sections-{tag}.json").write_text(json.dumps(secs))

    # ------------------------------------------------------------------ guide rows: iso-lines of the pattern's y
    guides = {}
    names = [k for k in rows["front"] if k.startswith("stripe") and "_" not in k] + ["waist", "band_top", "tuck", "underbust",
                                                                                    "bust", "underarm"]
    for g in names:
        zs, per = [], {}
        for pc in ("front", "back"):
            d = data[pc]
            P3, _ = iso(d["V"], d["F"], d["T"], 1, rows[pc][g])
            z = zc(P3[:, 2]) if len(P3) else np.array([])
            per[pc] = (round(float(z.mean()), 2), round(float(10 * np.ptp(z)), 1)) if len(z) else None
            zs.append(z)
        z = np.concatenate(zs)
        a_ = ang(np.vstack([iso(data[pc]["V"], data[pc]["F"], data[pc]["T"], 1, rows[pc][g])[0] for pc in ("front", "back")]))
        prof = {}
        for a0 in range(0, 360, 15):
            m_ = np.abs((a_ - a0 + 180) % 360 - 180) < 7.5
            if m_.any():
                prof[a0] = round(float(z[m_].mean()), 2)
        guides[g] = dict(z_by_angle_cm=prof, target_cm=st[g], mean_cm=round(float(z.mean()), 2), spread_mm=round(float(10 * np.ptp(z)), 1),
                         min_cm=round(float(z.min()), 2), max_cm=round(float(z.max()), 2),
                         front_mean_spread=per["front"], back_mean_spread=per["back"])

    # the other way round: where each stripe's target height lies on the pattern (the drape's level line, in flat mm):
    # how far it would bend from the straight row if the stripes were painted level on this drape
    level = {}
    for g in ("stripe1", "stripe2", "stripe3", "stripe4", "band_top", "tuck"):
        level[g] = {}
        for pc in ("front", "back"):
            d = data[pc]
            P2, _ = iso(d["F"], d["V"], d["T"], 2, zm(st[g]))
            if len(P2):
                xs = np.abs(P2[:, 0])
                level[g][pc] = dict(straight_row_y=rows[pc][g], y_min=round(float(P2[:, 1].min()), 1),
                                    y_max=round(float(P2[:, 1].max()), 1),
                                    y_at_centre=round(float(P2[np.argmin(xs), 1]), 1),
                                    y_at_side=round(float(P2[np.argmax(xs), 1]), 1))

    # the corners where the side seam meets the armhole (the underarm), and the shoulder seam's ends
    corners = {}
    for pc, keys in (("front", ("armhole_R", "armhole_L", "shoulder_R", "v_R", "shoulder_L", "armhole_L")),
                     ("back", ("armhole_L", "armhole_R", "shoulder_L", "neck", "shoulder_R"))):
        P = np.array(PCS[pc]["points"], float)[:, :2]
        for k in keys:
            q = P[PCS[pc]["edges"][k][0]]
            v = data[pc]["V"][int(np.argmin(((data[pc]["F"] - q) ** 2).sum(1)))]
            corners[f"{pc} {k} start"] = dict(z_cm=round(zc(v[2]), 2), x_mm=round(float(v[0] * 1000), 1), y_mm=round(float(v[1] * 1000), 1))
    corners["planned underarm z"] = st["underarm"]
    # where the side seams lie: the front's side edges, their angle round the torso by height
    seam_at = {}
    for side, ed in (("L", ("side_lower_L", "side_upper_L")), ("R", ("side_lower_R", "side_upper_R"))):
        d = data["front"]
        E = edge_pts(PCS["front"], ed)
        b = d["bnd"]
        Fq = d["F"][b]
        m = np.array([min(np.linalg.norm(E - f, axis=1)) < 1.5 for f in Fq])
        Q = d["V"][b[m]]
        a_ = ang(Q)
        z_ = zc(Q[:, 2])
        seam_at[side] = {float(zz_): round(float(np.interp(zz_, np.sort(z_), a_[np.argsort(z_)])), 1)
                         for zz_ in (116.5, 118.0, 120.0, 123.0, 126.8, 130.1, 133.3, 136.0, 139.6)}
    corners["side_seam_angle_deg_by_z"] = seam_at

    # ------------------------------------------------------------------ V point, the painted band's point, neck edge
    d = data["front"]
    vp = at_flat(d["V"], d["F"], d["T"], 0.0, notes["v_point_flat_y_mm"])
    bp = at_flat(d["V"], d["F"], d["T"], 0.0, notes["v_band_point_flat_y_mm"])
    vpoint = dict(v_point_cm=round(zc(vp[2]), 2), v_point_target_cm=st["v_point"], v_point_off_skin_mm=round(skin(vp), 1),
                  band_point_cm=round(zc(bp[2]), 2), band_point_target_cm=143.5, band_point_off_skin_mm=round(skin(bp), 1))
    neck = {}
    for pc, edges in (("front", ("v_R", "v_L")), ("back", ("neck",))):
        d = data[pc]
        E = edge_pts(PCS[pc], edges)
        b = d["bnd"]
        m = poly_dist(d["F"][b], E) < 1.5
        # only the open part of the edge: poly_dist to a closed polyline also counts the chord back; drop far points
        Q = d["V"][b[m]]
        Fq = d["F"][b[m]]
        ok = np.array([min(np.linalg.norm(E - f, axis=1)) < 6 for f in Fq])
        Q, Fq = Q[ok], Fq[ok]
        ds = np.array([skin(p) for p in Q])
        k = int(np.argmax(ds))
        prof = sorted(zip(Fq[:, 0].round(0), ds.round(1), zc(Q[:, 2]).round(1)))
        neck[pc] = dict(points=len(Q), max_mm=round(float(ds.max()), 1), at_flat_x_mm=round(float(Fq[k, 0]), 1),
                        at_z_cm=round(zc(Q[k, 2]), 1), at_x_mm=round(float(Q[k, 0] * 1000), 1), p50_mm=round(float(np.median(ds)), 1),
                        min_mm=round(float(ds.min()), 1), profile_every_10=prof[::max(1, len(prof) // 10)])

    # ------------------------------------------------------------------ sleeves: hem along the arm, stand-off
    sleeves = {}
    for pc, sg in (("sleeve_L", 1), ("sleeve_R", -1)):
        d = data[pc]
        E = edge_pts(PCS[pc], ("hem",))
        b = d["bnd"]
        Fq = d["F"][b]
        m = np.array([min(np.linalg.norm(E - f, axis=1)) < 1.5 for f in Fq])
        Q = d["V"][b[m]]
        J, ax, up = ARM["J"].copy(), ARM["ax"].copy(), ARM["up"].copy()
        if sg < 0:
            J[0], ax[0], up[0] = -J[0], -ax[0], -up[0]
        s = (Q - J) @ ax * 1000
        u = (Q - J) @ up
        ds = np.array([skin(p) for p in Q])
        sleeves[pc] = dict(points=len(Q), s_top_mm=round(float(s[np.argmax(u)]), 1), s_under_mm=round(float(s[np.argmin(u)]), 1),
                           s_mean_mm=round(float(s.mean()), 1), off_skin_min=round(float(ds.min()), 1),
                           off_skin_p50=round(float(np.median(ds)), 1), off_skin_max=round(float(ds.max()), 1),
                           target_s_top_under_mm=(100, 112))
    # the cap: its top's stand-off above the shoulder
    for pc in ("sleeve_L", "sleeve_R"):
        d = data[pc]
        top = d["V"][np.argmax(d["V"][:, 2])]
        sleeves[pc]["cap_top_z_cm"] = round(zc(top[2]), 1)
        sleeves[pc]["cap_top_off_skin_mm"] = round(skin(top), 1)

    # ------------------------------------------------------------------ hem: height and closeness
    hem = {}
    zall, Pall = [], []
    for pc in ("front", "back"):
        d = data[pc]
        E = edge_pts(PCS[pc], ("hem",))
        b = d["bnd"]
        Fq = d["F"][b]
        m = np.array([min(np.linalg.norm(E - f, axis=1)) < 1.5 for f in Fq])
        Q = d["V"][b[m]]
        z = zc(Q[:, 2])
        hem[pc] = dict(points=len(Q), mean_cm=round(float(z.mean()), 2), min_cm=round(float(z.min()), 2), max_cm=round(float(z.max()), 2))
        zall.append(z)
        Pall.append(Q)
    z = np.concatenate(zall)
    Q = np.vstack(Pall)
    a = ang(Q)
    hem["z_by_angle_cm"] = {a0: round(float(z[np.abs((a - a0 + 180) % 360 - 180) < 7.5].mean()), 2)
                            for a0 in range(0, 360, 15) if (np.abs((a - a0 + 180) % 360 - 180) < 7.5).any()}
    hem["all"] = dict(spread_mm=round(float(10 * np.ptp(z)), 1), target_cm=st["hem"], mean_cm=round(float(z.mean()), 2),
                      side_L_cm=round(float(z[(a > 75) & (a < 105)].mean()), 2), side_R_cm=round(float(z[(a > 255) & (a < 285)].mean()), 2))
    close = {}
    PB = np.vstack([data["front"]["V"], data["back"]["V"]])
    zz = zc(PB[:, 2])
    sel = PB[(zz >= st["hem"]) & (zz <= 118.5)]
    ds = np.array([skin(p) for p in sel])
    aa = ang(sel)
    for lab, m in (("all", np.ones(len(sel), bool)), ("front +-45", (aa < 45) | (aa > 315)),
                   ("sides", ((aa >= 45) & (aa < 135)) | ((aa >= 225) & (aa < 315))), ("back +-45", (aa >= 135) & (aa < 225))):
        close[lab] = dict(p50=round(float(np.median(ds[m])), 1), p95=round(float(np.percentile(ds[m], 95)), 1),
                          max=round(float(ds[m].max()), 1), min=round(float(ds[m].min()), 1))
    hem["off_skin_z_115.9_to_118.5_mid_surface_mm"] = close

    # ------------------------------------------------------------------ the hem's side seam corners: how far they flick out
    flick = {}
    for side, (a_lo, a_hi) in (("her left", (60, 120)), ("her right", (240, 300))):
        mf = (ang(Pall[0]) > a_lo) & (ang(Pall[0]) < a_hi)
        mb = (ang(Pall[1]) > a_lo) & (ang(Pall[1]) < a_hi)
        # the seam: where the front's hem meets the back's (the two pieces' closest hem points)
        Fq, Bq = Pall[0][mf], Pall[1][mb]
        dd = np.linalg.norm(Fq[:, None, :] - Bq[None, :, :], axis=2)
        i_, j_ = np.unravel_index(dd.argmin(), dd.shape)
        a_seam = float(ang(((Fq[i_] + Bq[j_]) / 2)[None])[0])
        QQ = np.vstack([Fq, Bq])
        da = (ang(QQ) - a_seam + 180) % 360 - 180
        rad = np.hypot(QQ[:, 0], QQ[:, 1] - YC) * 1000
        near, ring = np.abs(da) < 3, (np.abs(da) > 8) & (np.abs(da) < 20)
        # the cloth at the seam, z 115.9 to 118.5: off the skin, against the same band 8-20 degrees either side
        aP = ang(PB)
        dP = (aP - a_seam + 180) % 360 - 180
        bandm = (zz >= st["hem"]) & (zz <= 118.5)
        s_near = np.array([skin(p) for p in PB[bandm & (np.abs(dP) < 3)]])
        s_ring = np.array([skin(p) for p in PB[bandm & (np.abs(dP) > 8) & (np.abs(dP) < 20)]])
        flick[side] = dict(seam_angle_deg=round(a_seam, 1),
                           hem_edge_out_vs_neighbours_mm=round(float(rad[near].max() - np.median(rad[ring])), 1),
                           band_off_skin_at_seam_max_mm=round(float(s_near.max()), 1),
                           band_off_skin_8_to_20deg_away_median_mm=round(float(np.median(s_ring)), 1),
                           flick_mm=round(float(s_near.max() - np.median(s_ring)), 1))
    hem["side_seam_flick"] = flick

    # ------------------------------------------------------------------ folds crossing the stripe zone (z 121 to 135)
    # the cloth as a radius r(arc, z) round the torso axis; each vertex against a local quadratic fitted to the cloth
    # within 25 mm of it (a fold is narrower than that; the body's own shape is not): the residual is the fold's depth.
    # The same on the true body as the floor (its own shape's residual).
    def fold_field(P, lab):
        a_ = np.radians(ang(P))
        rr = np.hypot(P[:, 0], P[:, 1] - YC) * 1000
        s_ = a_ * 180.0                                     # arc length at a typical 180 mm radius (mm)
        z_ = zc(P[:, 2]) * 10
        out = np.full(len(P), np.nan)
        for i in range(len(P)):
            ds_ = (s_ - s_[i] + np.pi * 180) % (2 * np.pi * 180) - np.pi * 180
            m = ds_ ** 2 + (z_ - z_[i]) ** 2 < 25.0 ** 2
            if m.sum() < 12:
                continue
            u_, v_ = ds_[m], z_[m] - z_[i]
            A_ = np.c_[np.ones(m.sum()), u_, v_, u_ * u_, u_ * v_, v_ * v_]
            c_ = np.linalg.lstsq(A_, rr[m], rcond=None)[0]
            out[i] = rr[i] - c_[0]
        return out
    folds = {}
    Wt = np.vstack([data["front"]["V"], data["back"]["V"]])   # the body pieces only (a sleeve's underarm beside the
    #                                                         side seam is another layer: the fit read it as a 56 mm fold)
    zt = zc(Wt[:, 2])
    at = ang(Wt)
    zone = (zt >= 119.0) & (zt <= 140.0)
    res_t = np.full(len(Wt), np.nan)
    res_t[zone] = fold_field(Wt[zone], "tee")
    for lab, am in (("front +-60", lambda a: (a < 60) | (a > 300)), ("back 120-240", lambda a: (a >= 120) & (a <= 240)),
                    ("sides", lambda a: ((a >= 60) & (a < 120)) | ((a > 240) & (a <= 300)))):
        m = zone & (zt >= 121.0) & (zt <= 135.0) & am(at) & ~np.isnan(res_t)
        r_ = res_t[m]
        k_ = int(np.argmax(np.abs(r_)))
        P_ = Wt[m]
        folds[lab] = dict(vertices=int(m.sum()), max_abs_mm=round(float(np.abs(r_).max()), 2),
                          p95_abs_mm=round(float(np.percentile(np.abs(r_), 95)), 2),
                          ridge_max_mm=round(float(r_.max()), 2), trough_min_mm=round(float(r_.min()), 2),
                          at_z_cm=round(float(zc(P_[k_, 2])), 1), at_angle_deg=round(float(ang(P_[k_:k_ + 1])[0]), 0))
    for lab, (a0, a1) in (("under the arm, her left", (55, 105)), ("under the arm, her right", (255, 305))):
        m = zone & (zt >= 128.0) & (zt <= 138.0) & (at >= a0) & (at <= a1) & ~np.isnan(res_t)
        r_ = res_t[m]
        k_ = int(np.argmax(np.abs(r_)))
        P_ = Wt[m]
        folds[lab] = dict(vertices=int(m.sum()), max_abs_mm=round(float(np.abs(r_).max()), 2),
                          p95_abs_mm=round(float(np.percentile(np.abs(r_), 95)), 2),
                          ridge_max_mm=round(float(r_.max()), 2), trough_min_mm=round(float(r_.min()), 2),
                          at_z_cm=round(float(zc(P_[k_, 2])), 1), at_angle_deg=round(float(ang(P_[k_:k_ + 1])[0]), 0))
    folds["about"] = ("cloth radius minus a local quadratic over 25 mm round each vertex, z 121-135 (under the arm: z 128-138, "
                      "55-105 deg each side); + ridge, - trough; "
                      "angle 0 front, 90 her left")
    np.save(D / f"folds-{tag}.npy", np.c_[Wt, res_t])

    # ------------------------------------------------------------------ stretch against the pattern
    def stretch(pc, m_fn, label):
        d = data[pc]
        T = d["T"]
        V3, F2 = d["V"] * 1000, d["F"]
        e1, e2 = V3[T[:, 1]] - V3[T[:, 0]], V3[T[:, 2]] - V3[T[:, 0]]
        f1, f2 = F2[T[:, 1]] - F2[T[:, 0]], F2[T[:, 2]] - F2[T[:, 0]]
        a3 = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
        a2 = 0.5 * np.abs(f1[:, 0] * f2[:, 1] - f1[:, 1] * f2[:, 0])
        c = (F2[T[:, 0]] + F2[T[:, 1]] + F2[T[:, 2]]) / 3
        m = m_fn(c) & (a2 > 1e-3)
        # deformation gradient: 3D edges = G @ flat edges; G's columns are the stretch across (x) and along (y)
        Fm = np.stack([np.stack([f1[:, 0], f2[:, 0]], 1), np.stack([f1[:, 1], f2[:, 1]], 1)], 1)    # (n, 2, 2)
        Em = np.stack([e1, e2], 2)                                                                   # (n, 3, 2)
        G = Em[m] @ np.linalg.inv(Fm[m])
        sx, sy = np.linalg.norm(G[:, :, 0], axis=1), np.linalg.norm(G[:, :, 1], axis=1)
        r = a3[m] / a2[m]
        w = a2[m]
        return dict(region=label, triangles=int(m.sum()), area_pct=round(float(100 * ((r * w).sum() / w.sum() - 1)), 1),
                    area_p5_p95_pct=(round(float(100 * (np.percentile(r, 5) - 1)), 1), round(float(100 * (np.percentile(r, 95) - 1)), 1)),
                    across_p50_pct=round(float(100 * (np.median(sx) - 1)), 1), along_p50_pct=round(float(100 * (np.median(sy) - 1)), 1))
    rf, rb = rows["front"], rows["back"]
    stretch_out = [stretch("front", lambda c: (c[:, 1] > rf["underbust"]) & (c[:, 1] < rf["underarm"]), "front, underbust to underarm"),
                   stretch("back", lambda c: (c[:, 1] > rb["underbust"]) & (c[:, 1] < rb["underarm"]), "back, underbust to underarm"),
                   stretch("front", lambda c: (c[:, 1] > rf["stripe4_bottom"]) & (c[:, 1] < rf["stripe1_top"]), "front, stripe zone"),
                   stretch("back", lambda c: (c[:, 1] > rb["stripe4_bottom"]) & (c[:, 1] < rb["stripe1_top"]), "back, stripe zone"),
                   stretch("front", lambda c: (c[:, 1] > rf["tuck"] - 5) & (c[:, 1] < rf["waist"]), "front, tuck to waist"),
                   stretch("back", lambda c: (c[:, 1] > rb["tuck"] - 5) & (c[:, 1] < rb["waist"]), "back, tuck to waist"),
                   stretch("sleeve_L", lambda c: c[:, 1] > -1e9, "sleeve L, all"),
                   stretch("sleeve_R", lambda c: c[:, 1] > -1e9, "sleeve R, all")]

    # ------------------------------------------------------------------ left against right, crossings
    M = W.copy()
    M[:, 0] = -M[:, 0]
    dm = np.array([(cloth_bvh.find_nearest(Vector(p))[0] - Vector(p)).length * 1000 for p in M])
    lr = dict(p50=round(float(np.median(dm)), 2), p95=round(float(np.percentile(dm, 95)), 2), max=round(float(dm.max()), 2),
              where_max_z_cm=round(zc(W[dm.argmax(), 2]), 1), where_max_x_mm=round(float(W[dm.argmax(), 0] * 1000), 1))
    pairs = cloth_bvh.overlap(cloth_bvh)
    fv = [set(v.index for v in f.verts) for f in bm.faces]
    self_x = sorted({tuple(sorted(p)) for p in pairs if p[0] != p[1] and not (fv[p[0]] & fv[p[1]])})
    body_x = cloth_bvh.overlap(body_bvh)
    av_x = cloth_bvh.overlap(avatar_bvh)
    sd = np.array([skin(p) for p in W])
    inside_av, inside_where = 0, []
    for p in W:
        loc, nrm, _, _ = avatar_bvh.find_nearest(Vector(p))
        if loc is not None and (Vector(p) - loc).dot(nrm) < 0:
            inside_av += 1
            # confirm with a ray: an odd number of avatar hits straight out along +y or -y means truly inside
            n_hit = 0
            for dvec in (Vector((0, 1, 0)), Vector((0, -1, 0))):
                o, k = Vector(p), 0
                while k < 50:
                    h = avatar_bvh.ray_cast(o + dvec * 1e-5, dvec, 2.0)
                    if h[0] is None:
                        break
                    o, k = h[0], k + 1
                n_hit += k % 2
            inside_where.append((round(zc(p[2]), 1), round(float(p[0] * 1000), 1), round(float(p[1] * 1000), 1),
                                 round((Vector(p) - loc).length * 1000, 2), n_hit))
    gaps = dict(p5=round(float(np.percentile(sd, 5)), 1), p50=round(float(np.median(sd)), 1), min=round(float(sd.min()), 1),
                where_min_z_cm=round(zc(W[sd.argmin(), 2]), 1), where_min_x_mm=round(float(W[sd.argmin(), 0] * 1000), 1))
    meas = dict(drape=f"drape-{tag}-{frame}.obj", uv_fit_mean_max_mm={n: d["fit"][:2] for n, d in data.items()},
                standoff_mm=standoff, hull_depth_mm=hull, guides=guides, corners=corners, v_neck=vpoint, neck_edge_off_skin_mm=neck,
                sleeves=sleeves, hem=hem, stripe_zone_folds_mm=folds, stretch=stretch_out, left_right_mm=lr, gap_to_true_body_mm=gaps,
                self_crossing_face_pairs=len(self_x), true_body_crossing_face_pairs=len(body_x),
                vertices_inside_true_body=int((sd < 0).sum()), avatar_crossing_face_pairs=len(av_x),
                vertices_inside_avatar_by_nearest_normal=inside_av,
                vertices_inside_avatar_confirmed_by_ray_parity=sum(1 for w in inside_where if w[4] == 2),
                inside_avatar_z_x_y_depth_rayodd=inside_where[:20], level_rows_in_flat=level,
                triangles=len(bm.faces), vertices=len(W))
    (D / f"measure-{tag}.json").write_text(json.dumps(meas, indent=1))
    print("MEASURE", json.dumps(meas)[:6000], flush=True)
    if opts.get("render", "1") != "1":
        return

    # ------------------------------------------------------------------ render: matt clay, Workbench
    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.roughness = 1.0
        return m
    CLAY, SKIN = mat("Clay", (.80, .77, .72)), mat("Skin", (.60, .49, .43))
    for ob in objs:
        ob.data.materials.append(CLAY)
    body.data.materials.clear()
    body.data.materials.append(SKIN)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.show_shadows, sh.show_specular_highlight = True, True, False
    sh.cavity_type = "BOTH"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (.93, .93, .93)
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    res = int(opts.get("res", 800))
    scene.render.resolution_x = scene.render.resolution_y = res
    cam = bpy.data.objects.new("MD_Cam", bpy.data.cameras.new("MD_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = .05, 10

    def shoot(views, shown, target, scale, prefix):
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o not in shown
        for name, d_ in views:
            d_ = Vector(d_).normalized()
            cam.location = Vector(target) + d_ * 3
            cam.rotation_euler = (-d_).to_track_quat("-Z", "Y").to_euler()
            cam.data.ortho_scale = scale
            cam.scale = (-1, 1, 1)
            scene.render.filepath = str(out / f"{prefix}_{slug(name)}.png")
            bpy.ops.render.render(write_still=True)
    shown = set(objs)
    shoot(VIEWS_ALONE, shown, (0, YC, SOLE + 1.36), .62, "alone")
    shoot(VIEWS_WORN, shown | {body}, (0, YC, SOLE + 1.33), .80, "worn")
    for name, d_, tgt, size in CLOSE:
        shoot([(name, d_)], shown | {body}, (tgt[0], tgt[1], SOLE + tgt[2]), size, "close")
    for name, d_, tgt, size in SIDE_CLOSE:
        shoot([(name, d_)], shown, (tgt[0], tgt[1], SOLE + tgt[2]), size, "sidealone")
        shoot([(name, d_)], shown | {body}, (tgt[0], tgt[1], SOLE + tgt[2]), size, "sideworn")

    # guides: each body piece textured with its pattern, the painted guides drawn in blue through its coordinates
    for ob in objs:
        name = ob.name[3:]
        d_ = data[name]
        P = np.array(PCS[name]["points"], float)[:, :2]
        lo, hi = P.min(0), P.max(0)
        me = ob.data
        uvl = me.uv_layers.new(name="pattern")
        for poly in me.polygons:
            for li in poly.loop_indices:
                f = d_["F"][me.loops[li].vertex_index]
                uvl.data[li].uv = tuple((f - lo) / (hi - lo))
        img = guide_image(bpy, name, PCS[name], notes, lo, hi, d=d_, st=st, zc=zc)
        m = bpy.data.materials.new(f"Guide_{name}")
        m.use_nodes = True
        nt = m.node_tree
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.interpolation = "Closest"
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        nt.nodes.active = tex
        me.materials.clear()
        me.materials.append(m)
    sh.color_type = "TEXTURE"
    shoot(GUIDE_VIEWS, shown | {body}, (0, YC, SOLE + 1.33), .80, "guides")
    sh.color_type = "MATERIAL"
    for ob in objs:
        ob.data.materials.clear()
        ob.data.materials.append(CLAY)

    if opts.get("raking", "1") == "1":
        import rakelib
        enter = rakelib._Stage.__enter__

        def brighter(self):
            # the skirt's raking tiles were too dark (world 0.03): a brighter fill here, rakelib itself unchanged
            r_ = enter(self)
            bg = next(n for n in self.world.node_tree.nodes if n.type == "BACKGROUND")
            bg.inputs["Color"].default_value = (0.32, 0.32, 0.32, 1)
            self.sun.data.energy = 2.2                     # rakelib's 4.0 clips white with this fill
            return r_
        rakelib._Stage.__enter__ = brighter
        tee.hide_render = False
        # chosen close-ups rather than rakelib's grid (its tiles round a tee were mostly empty): name, rakelib view
        # (the camera's side: "left" is at -x, her right), centre (m above the sole), size (m)
        for name, view, c_, size in RAKE:
            for light in ("above", "side"):
                rakelib.render_tile([tee], (c_[0], c_[1], SOLE + c_[2]), view, light, out / "raking" / f"{slug(name)}_{light}.png", size)
    print("OUT rendered", out, flush=True)


def slug(s):
    return "".join(c if c.isalnum() else "_" for c in s).strip("_")


def guide_image(bpy, name, piece, notes, lo, hi, ppm=3.0, d=None, st=None, zc=None):
    """The piece's pattern as an image (ppm pixels a mm): clay, with the painted neck band, the four stripes and the
    hem band (hem to band top) in blue. With the drape (d, st, zc): the stripes and the hem band level by HEIGHT, as they
    will be painted (each stripe at its z in the rest pose, projected onto the cloth; coordinator 2026-12-12): every
    pixel's height is read off the drape's triangle that holds it in the flat; the neck band through the pattern."""
    w, h = int(math.ceil((hi[0] - lo[0]) * ppm)), int(math.ceil((hi[1] - lo[1]) * ppm))
    X = lo[0] + (np.arange(w) + .5) / ppm
    Y = lo[1] + (np.arange(h) + .5) / ppm
    clay, blue = np.array([.80, .77, .72]), np.array([.12, .25, .78])
    img = np.ones((h, w, 4))
    img[..., :3] = clay
    if name in ("front", "back") and d is not None:
        Zimg = np.full((h, w), np.nan)
        Fl, Z3, T = d["F"], zc(d["V"][:, 2]), d["T"]
        for t in T:
            p = Fl[t]
            x0, x1 = int(max(0, (p[:, 0].min() - lo[0]) * ppm - 1)), int(min(w, (p[:, 0].max() - lo[0]) * ppm + 2))
            y0, y1 = int(max(0, (p[:, 1].min() - lo[1]) * ppm - 1)), int(min(h, (p[:, 1].max() - lo[1]) * ppm + 2))
            if x1 <= x0 or y1 <= y0:
                continue
            gx_, gy_ = np.meshgrid(X[x0:x1], Y[y0:y1])
            v0, v1 = p[1] - p[0], p[2] - p[0]
            den = v0[0] * v1[1] - v0[1] * v1[0]
            if abs(den) < 1e-9:
                continue
            qx, qy = gx_ - p[0, 0], gy_ - p[0, 1]
            b1 = (qx * v1[1] - qy * v1[0]) / den
            b2 = (v0[0] * qy - v0[1] * qx) / den
            m = (b1 >= -1e-6) & (b2 >= -1e-6) & (b1 + b2 <= 1 + 1e-6)
            zz = Z3[t[0]] + b1 * (Z3[t[1]] - Z3[t[0]]) + b2 * (Z3[t[2]] - Z3[t[0]])
            sub = Zimg[y0:y1, x0:x1]
            sub[m] = zz[m]
        band = np.zeros((h, w), bool)
        for k in ("stripe1", "stripe2", "stripe3", "stripe4"):
            band |= (Zimg >= st[f"{k}_bottom"]) & (Zimg <= st[f"{k}_top"])
        band |= Zimg <= st["band_top"]
        img[band, :3] = blue
    elif name in ("front", "back"):
        r = notes["guide_rows_flat_y_mm"][name]
        band = np.zeros(h, bool)
        for k in ("stripe1", "stripe2", "stripe3", "stripe4"):
            band |= (Y >= r[f"{k}_bottom"]) & (Y <= r[f"{k}_top"])
        band |= Y <= r["band_top"]
        img[band, :, :3] = blue
    if name in ("front", "back"):
        nb = notes["painted_neck_band"][name]
        poly = np.array(nb["outer_edge"] + nb["inner_edge"][::-1], float)
        A, B = poly, np.roll(poly, -1, axis=0)
        for j, y in enumerate(Y):
            if y < poly[:, 1].min() - 1:
                continue
            m = (A[:, 1] > y) != (B[:, 1] > y)
            if not m.any():
                continue
            xs = A[m, 0] + (y - A[m, 1]) * (B[m, 0] - A[m, 0]) / (B[m, 1] - A[m, 1])
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                img[j, (X >= a) & (X <= b), :3] = blue
    im = bpy.data.images.new(f"guides_{name}", w, h, alpha=True)
    im.pixels = img.ravel().tolist()
    return im


# ===================================================================================================== sheets (PIL)
def sheets(opts):
    from PIL import Image, ImageDraw, ImageFont
    tag = opts.get("tag", "v1")
    R = D / f"render-{tag}"
    try:
        font, big = ImageFont.truetype("arial.ttf", 22), ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = big = ImageFont.load_default()
    T = 480

    def tile(path_or_im, label, size=T):
        im = path_or_im if isinstance(path_or_im, Image.Image) else Image.open(path_or_im).convert("RGB")
        im = im.copy()
        im.thumbnail((size, size))
        c = Image.new("RGB", (size, size + 34), (243, 243, 243))
        c.paste(im, ((size - im.width) // 2, 34 + (size - im.height) // 2))
        ImageDraw.Draw(c).text((10, 5), label, fill=(30, 30, 30), font=font)
        return c

    def grid(tiles, cols, title, sub):
        w, h = tiles[0].size
        rows = math.ceil(len(tiles) / cols)
        im = Image.new("RGB", (cols * w + (cols + 1) * 10, rows * h + (rows + 1) * 10 + 90), (255, 255, 255))
        d = ImageDraw.Draw(im)
        d.text((12, 10), title, fill=(0, 0, 0), font=big)
        d.text((12, 52), sub, fill=(60, 60, 60), font=font)
        for k, t in enumerate(tiles):
            im.paste(t, (10 + (k % cols) * (w + 10), 90 + 10 + (k // cols) * (h + 10)))
        return im

    alone = [tile(R / f"alone_{slug(n)}.png", n) for n, _ in VIEWS_ALONE]
    alone += [tile(R / f"sidealone_{slug(n)}.png", n) for n, *_ in SIDE_CLOSE]
    grid(alone, 5, f"Tangerine Tide tee, Marvelous Designer drape {tag}: alone, off the body",
         "outer layer only (neck, sleeve hems and hem are raw edges, turned later), matt clay; views flipped to the "
         "game's handedness: her left on the right of the front view").save(PAT / "tee-drape-alone.png")

    src = Image.open(ROOT / "projects/tangerine-tide/reference/source/outfit.png").convert("RGB").crop((225, 300, 745, 730))
    pack = Image.open(ROOT / "projects/tangerine-tide/reference/pack/front.png").convert("RGB").crop((640, 390, 1400, 990))
    worn = {n: tile(R / f"worn_{slug(n)}.png", n) for n, _ in VIEWS_WORN}
    tiles = [worn["front"], tile(src, "the user's source (authority)"), tile(pack, "pack front view"), worn["back"]]
    tiles += [worn[n] for n, _ in VIEWS_WORN if n not in ("front", "back")]
    tiles += [tile(R / f"close_{slug(n)}.png", n) for n, *_ in CLOSE]
    tiles += [tile(R / f"sideworn_{slug(n)}.png", n) for n, *_ in SIDE_CLOSE]
    tiles += [tile(R / f"guides_{slug(n)}.png", n + " (painted guides in blue: stripes by height)") for n, _ in GUIDE_VIEWS]
    secs = json.loads((D / f"sections-{tag}.json").read_text())
    for lab in ("bust 139.6", "underbust 132.0"):
        tiles.append(tile(section_image(secs[lab], Image, ImageDraw, font), f"cut-through at {lab} cm, from above"))
    rk = R / "raking"
    tiles += [tile(rk / f"{slug(n)}_{light}.png", f"raking, {n}, light from {light}") for n, *_ in RAKE for light in ("above", "side")]
    grid(tiles, 5, f"Tangerine Tide tee, Marvelous Designer drape {tag}: worn (rest pose, true body)",
         "matt clay on the HUM_F body; row 1: front beside the source and the pack's front; close-ups; the painted guides "
         "(stripes and hem band level by height in the rest pose, neck band through the pattern); cut-throughs (grey body, dashed tape line, orange cloth); raking light "
         "(glossy, 17 deg, sun 2.2, fill 0.32)").save(PAT / "tee-drape-worn.png")
    print("OUT", PAT / "tee-drape-alone.png", PAT / "tee-drape-worn.png")


def section_image(sec, Image, ImageDraw, font, ppm=2.0, half=230):
    """A cut-through: body (grey), the tape line (blue dashes), the cloth (orange); front at the bottom of the page and
    her left on the right, as in the front views."""
    S = int(2 * half * ppm)
    im = Image.new("RGB", (S, S), (250, 250, 250))
    d = ImageDraw.Draw(im)

    def px(p):
        return (S / 2 + p[0] * ppm, S / 2 + (p[1] + 10) * ppm)          # x right = her left; +y (front) down
    for s in sec["body"]:
        d.line([px(s[0]), px(s[1])], fill=(90, 90, 90), width=3)
    T = sec["tape"] + sec["tape"][:1]
    for k in range(len(T) - 1):
        a, b = np.array(T[k]), np.array(T[k + 1])
        n = max(1, int(np.linalg.norm(b - a) / 4))
        for j in range(0, n, 2):
            d.line([px(a + (b - a) * j / n), px(a + (b - a) * min(n, j + 1) / n)], fill=(40, 90, 220), width=2)
    for s in sec["cloth"]:
        d.line([px(s[0]), px(s[1])], fill=(230, 110, 20), width=3)
    for k in range(-200, 201, 50):
        d.line([(S / 2 + k * ppm, S - 12), (S / 2 + k * ppm, S - 4)], fill=(0, 0, 0))
    d.text((8, 6), f"z {sec['z_cm']} cm; ticks 50 mm; front at the bottom; her left on the right", fill=(0, 0, 0), font=font)
    return im


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    if "bpy" in sys.modules:
        blender_main(opts)
    elif args and args[0] == "sheets":
        sheets(opts)
    else:
        raise SystemExit(__doc__)
