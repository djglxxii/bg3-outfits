"""Runs inside Blender (headless): builds a visual's meshes and the HUM_F body from the bundles convert.py wrote,
measures them, and renders the sheet's tiles and the close-ups. run.py writes the job JSON and composes the sheet.

  tools\\bin\\blender.cmd --background --factory-startup --python tools/catalog/render_sheet.py -- <job.json>

Frame: the game's (Y up, metres; she faces -Z) is turned into Blender's as (x, y, z) -> (x, -z, y), as Blender's glTF
importer does, so she faces +Y, her right hand is at +X (as in rakelib and the repo's other renders).
Engine: EEVEE (Next). Renders use the game's own normals (the DAE's, set as custom normals).
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import bmesh  # noqa: F401
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import rakelib  # noqa: E402

JOB = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
OUT = Path(JOB["out_dir"])
OUT.mkdir(parents=True, exist_ok=True)
T0 = time.time()


def g2b(P):
    P = np.asarray(P, dtype=np.float64)
    return np.c_[P[:, 0], -P[:, 2], P[:, 1]]


# ---------------- scene ----------------

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mesh(name, verts, tris, corner_normals=None, corner_uv=None):
    # A triangle with two corners on one vertex crashes normals_split_custom_set (access violation, Vampiress set,
    # 2026-12-11). Give the repeated corner its own copy of the vertex: the triangle and every later corner stay in step.
    tris = np.array(tris, dtype=np.int64)
    verts = np.asarray(verts)
    extra = []
    for a, b in ((0, 1), (1, 2), (0, 2)):
        for row in np.nonzero(tris[:, a] == tris[:, b])[0]:
            extra.append(verts[tris[row, b]])
            tris[row, b] = len(verts) + len(extra) - 1
    if extra:
        verts = np.vstack([verts, np.array(extra, dtype=verts.dtype)])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(len(tris) * 3)
    me.loops.foreach_set("vertex_index", tris.astype(np.int32).ravel())
    me.polygons.add(len(tris))
    me.polygons.foreach_set("loop_start", (np.arange(len(tris)) * 3).astype(np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(tris), 3, np.int32))
    me.update(calc_edges=True)
    # no me.validate(): it drops degenerate or duplicate triangles, which shifts every later corner's UV and normal
    # out of step (seen as streaked NM and patchy dyes on Maid Dress, 2026-12-11)
    if corner_uv is not None and len(corner_uv) == len(me.loops):
        uv = me.uv_layers.new(name="UV0")
        # Divine's DAE already stores V in Blender's convention (Blender's own Collada importer reads it unchanged,
        # checked 2026-12-11); flipping it again sent the Maid apron and bow onto other islands (the NM "streaks")
        uv.data.foreach_set("uv", corner_uv[:, :2].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if corner_normals is not None and len(corner_normals) == len(me.loops):
        me.normals_split_custom_set(g2b(corner_normals).tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def load_body(hide_codes):
    d = np.load(JOB["body_npz"])
    P, T, code = g2b(d["positions"]), d["tris"], d["code"]
    full = make_mesh("BODY_full", P, T)
    full.hide_render = True
    keep = np.ones(len(T), bool)
    for c in hide_codes:
        hit = np.abs(code[T] - c) <= 2
        keep &= ~hit.all(axis=1)      # a triangle is in a region when all its corners carry that code
    masked = make_mesh("BODY", P, T[keep])
    n = d["normals"]
    return full, masked, P, T, g2b(n)


def face_game_normals(P, T, cn, cu):
    """Wind each triangle so its front side is the side its own (game) corner normals point to; used only with
    cull_backfaces, so that culling hides the shell facing away rather than a winding left over from export."""
    if cn is None:
        return T, cn, cu
    cr = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    flip = (cr * g2b(cn).reshape(-1, 3, 3).mean(1)).sum(1) < 0
    if not flip.any():
        return T, cn, cu
    order = np.where(flip[:, None], [0, 2, 1], [0, 1, 2])
    T = np.take_along_axis(T, order, 1)
    idx = (np.arange(len(T))[:, None] * 3 + order).ravel()
    return T, cn[idx], None if cu is None else cu[idx]


def load_meshes(entries):
    objs = []
    cache = {}
    for e in entries:
        if e["npz"] not in cache:
            cache[e["npz"]] = np.load(e["npz"])
        d = cache[e["npz"]]
        k = e["index"]
        P = g2b(d[f"m{k}_positions"])
        T = d[f"m{k}_tris"]
        cn = d[f"m{k}_corner_normals"] if f"m{k}_corner_normals" in d else None
        cu = d[f"m{k}_corner_uv0"] if f"m{k}_corner_uv0" in d else None
        if e.get("cull_backfaces"):
            T, cn, cu = face_game_normals(P, T, cn, cu)
        ob = make_mesh(e["label"], P, T, cn, cu)
        vn = np.zeros_like(P)
        if cn is not None:
            np.add.at(vn, T.ravel(), g2b(cn))
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
        ob["entry"] = json.dumps(e)
        ob["cull"] = 1.0 if e.get("cull_backfaces") else 0.0
        objs.append((ob, e, P, T, vn))
    return objs


def add_cull(m):
    """Back faces see-through on objects whose "cull" property is 1 (set only for entries with cull_backfaces, the
    vanilla mode: Larian's double-sided cloth is two coincident shells wound opposite ways, drawn with back-face
    culling in game). On every other object the mix factor is 0 and the material renders as before."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "OBJECT", "cull"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(geo.outputs["Backfacing"], mul.inputs[0])
    nt.links.new(at.outputs["Fac"], mul.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def mat_flat(name, rgb, rough=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return add_cull(m)


def mat_textured(name, e):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.6
    if e.get("base_png"):
        im = bpy.data.images.load(e["base_png"])
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = im
        nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
        if e.get("alpha_test"):
            nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
            try:
                m.surface_render_method = "DITHERED"
            except Exception:
                pass
    else:
        b.inputs["Base Color"].default_value = (*e.get("flat", (0.6, 0.6, 0.6)), 1)
    if e.get("nm_png"):
        im = bpy.data.images.load(e["nm_png"])
        im.colorspace_settings.name = "Non-Color"
        im.alpha_mode = "CHANNEL_PACKED"     # X lives in alpha: keep RGB untouched where alpha is low
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = im
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(tx.outputs["Color"], sep.inputs["Color"])

        def math_node(op, a, bval=None):
            n = nt.nodes.new("ShaderNodeMath")
            n.operation = op
            if isinstance(a, float):
                n.inputs[0].default_value = a
            else:
                nt.links.new(a, n.inputs[0])
            if bval is not None:
                if isinstance(bval, float):
                    n.inputs[1].default_value = bval
                else:
                    nt.links.new(bval, n.inputs[1])
            return n.outputs[0]

        if e.get("nm_mode") == "ag":       # bg3-ag: X in alpha, Y in green
            xs = tx.outputs["Alpha"]
        else:
            xs = sep.outputs["Red"]
        ys = math_node("SUBTRACT", 1.0, sep.outputs["Green"])      # DirectX green -> Blender's
        x = math_node("SUBTRACT", math_node("MULTIPLY", xs, 2.0), 1.0)
        y = math_node("SUBTRACT", math_node("MULTIPLY", ys, 2.0), 1.0)
        z = math_node("SQRT", math_node("MAXIMUM", math_node("SUBTRACT", 1.0, math_node("ADD", math_node("MULTIPLY", x, x),
                                                                                          math_node("MULTIPLY", y, y))), 0.0))
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        for comp, src in zip("XYZ", (x, y, z)):
            nt.links.new(math_node("ADD", math_node("MULTIPLY", src, 0.5), 0.5), comb.inputs[comp])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.uv_map = "UV0"
        nt.links.new(comb.outputs[0], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return add_cull(m)


def setup_render(w, h):
    sc = bpy.context.scene
    r = sc.render
    r.engine = rakelib._engine()
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.film_transparent = False
    r.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    try:
        sc.eevee.taa_render_samples = 32
    except Exception:
        pass
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.32, 0.33, 0.35, 1)
    bg.inputs["Strength"].default_value = 0.6
    sc.world = world
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = 0.01, 50
    sc.collection.objects.link(cam)
    sc.camera = cam
    key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
    key.data.energy, key.data.size = 260, 3.0
    rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "AREA"))
    rim.data.energy, rim.data.size = 160, 1.5
    for o in (key, rim):
        sc.collection.objects.link(o)
    return cam, key, rim


def aim(obj, target, frm):
    obj.location = frm
    obj.rotation_euler = (Vector(target) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()


def shoot(cam, key, rim, objs, direction, centre, size, path, aspect):
    """Ortho shot from `direction` (unit vector toward the camera), key light up-left of the camera, rim behind."""
    d = Vector(direction).normalized()
    c = Vector(centre)
    aim(cam, c, c + d * 6)
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    side.normalize()
    aim(key, c, c + d * 4 + side * 2.5 + Vector((0, 0, 2.5)))
    aim(rim, c, c - d * 4 - side * 1.5 + Vector((0, 0, 1.5)))
    hs, vs = size
    # Blender's ortho_scale spans the wider image side; aspect = height / width
    cam.data.ortho_scale = max(vs, hs * aspect) if aspect >= 1 else max(hs, vs / aspect)
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o not in objs
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def frame(points, views, pad=1.12):
    """Centre and ortho size that hold `points` in every direction of `views`."""
    P = np.asarray(points)
    lo, hi = P.min(0), P.max(0)
    centre = (lo + hi) / 2
    hs = vs = 0.0
    for v in views:
        d = np.array(v, float)
        d /= np.linalg.norm(d)
        right = np.cross(d, [0, 0, 1.0])
        right = right / np.linalg.norm(right) if np.linalg.norm(right) > 1e-6 else np.array([1.0, 0, 0])
        up = np.cross(right, d)
        hs, vs = max(hs, np.ptp(P @ right)), max(vs, np.ptp(P @ up))
    return centre, (max(hs * pad, 0.08), max(vs * pad, 0.08))


# ---------------- measures ----------------

def bvh_of(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, t)) for t in T], all_triangles=True)


def measure(objs, body_P, body_T, body_N):
    body = bvh_of(body_P, body_T)
    # body face normals for the sign of the distance
    fn = np.cross(body_P[body_T[:, 1]] - body_P[body_T[:, 0]], body_P[body_T[:, 2]] - body_P[body_T[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    rendered = [(o, e, P, T, vn) for o, e, P, T, vn in objs if e["rendered"]]
    allP = np.concatenate([P for _, _, P, _, _ in rendered]) if rendered else np.zeros((0, 3))
    offs, allT = 0, []
    for _, _, P, T, _ in rendered:
        allT.append(T + offs)
        offs += len(P)
    garment = bvh_of(allP, np.concatenate(allT)) if rendered else None
    gfn = None
    if rendered:
        GT = np.concatenate(allT)
        gfn = np.cross(allP[GT[:, 1]] - allP[GT[:, 0]], allP[GT[:, 2]] - allP[GT[:, 0]])
        gfn /= np.maximum(np.linalg.norm(gfn, axis=1, keepdims=True), 1e-12)
    out = {}
    for o, e, P, T, vn in objs:
        m = {}
        dist = np.empty(len(P))
        for i, p in enumerate(P):
            loc, nrm, fi, dd = body.find_nearest(Vector(p))
            s = 1.0 if np.dot(p - np.array(loc), fn[fi]) >= 0 else -1.0
            dist[i] = s * dd * 1000
        m["off_skin_mm"] = {"median": round(float(np.median(dist)), 2), "p10": round(float(np.percentile(dist, 10)), 2),
                            "p90": round(float(np.percentile(dist, 90)), 2),
                            "share_inside_body_over_1mm": round(float((dist < -1).mean()), 4),
                            "vertices": int(len(P))}
        if garment is not None and e["rendered"]:
            hit_any = np.zeros(len(P), bool)
            opposed = np.zeros(len(P), bool)
            gap = np.full(len(P), np.nan)
            for i, (p, n) in enumerate(zip(P, vn)):
                if not np.isfinite(n).all() or np.linalg.norm(n) < 0.5:
                    continue
                start = Vector(p - n * 1e-4)
                loc, hn, fi, dd = garment.ray_cast(start, Vector(-n), 0.006)
                if loc is not None:
                    hit_any[i] = True
                    gap[i] = (dd + 1e-4) * 1000
                    opposed[i] = np.dot(gfn[fi], n) < 0
            z = P[:, 2]
            band = (z >= 1.30) & (z <= 1.60)
            m["thickness"] = {
                "share_any_surface_within_6mm_behind": round(float(hit_any.mean()), 4),
                "share_facing_back_within_6mm_behind": round(float(opposed.mean()), 4),
                "median_gap_mm_where_hit": None if not hit_any.any() else round(float(np.nanmedian(gap)), 2),
                "band_z_1.30_1.60": None if not band.any() else {
                    "vertices": int(band.sum()), "share_any": round(float(hit_any[band].mean()), 4),
                    "share_facing_back": round(float(opposed[band].mean()), 4)},
            }
        # winding against the game's normals
        if len(T):
            f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
            avg = vn[T].mean(axis=1)
            m["faces_wound_against_normals_share"] = round(float((np.einsum("ij,ij->i", f, avg) < 0).mean()), 4)
        out[e["label"]] = m
        PERVERT[f"{e['index']}_dist"] = dist.astype(np.float32)
        if garment is not None and e["rendered"]:
            PERVERT[f"{e['index']}_hit"] = hit_any
    return out


PERVERT = {}


# ---------------- close-ups ----------------

def boundary_loops(P, T):
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    u, c = np.unique(e, axis=0, return_counts=True)
    b = u[c == 1]
    if not len(b):
        return []
    # weld by position: DAE positions can be split at seams
    key = np.round(P * 2000).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    eb = np.sort(inv[b], axis=1)
    eall = np.sort(np.concatenate([inv[T[:, [0, 1]]], inv[T[:, [1, 2]]], inv[T[:, [2, 0]]]]), axis=1)
    u2, c2 = np.unique(eall, axis=0, return_counts=True)
    bset = {tuple(x) for x in u2[c2 == 1]}
    eb = np.array(sorted(bset)) if bset else np.zeros((0, 2), int)
    if not len(eb):
        return []
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b2 in eb:
        ra, rb = find(a), find(b2)
        if ra != rb:
            parent[ra] = rb
    groups = {}
    for a, b2 in eb:
        groups.setdefault(find(a), set()).update((a, b2))
    rep = {}
    for i, k in enumerate(inv):
        rep.setdefault(k, i)
    loops = []
    for g in groups.values():
        idx = np.array([rep[k] for k in g])
        pts = P[idx]
        length = sum(np.linalg.norm(P[rep[a]] - P[rep[b2]]) for a, b2 in eb if a in g)
        loops.append({"points": pts, "idx": idx, "length": float(length)})
    return loops


def islands(P, T):
    key = np.round(P * 2000).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    n = inv.max() + 1
    parent = np.arange(n)

    def find(a):
        r = a
        while parent[r] != r:
            r = parent[r]
        while parent[a] != r:
            parent[a], a = r, parent[a]
        return r
    for t in inv[T]:
        a, b, c = find(t[0]), find(t[1]), find(t[2])
        parent[b] = a
        parent[find(c)] = a
    roots = np.array([find(k) for k in range(n)])
    comp = roots[inv]
    out = []
    for r in np.unique(comp):
        pts = P[comp == r]
        out.append({"points": pts, "idx": np.where(comp == r)[0], "extent": float(np.ptp(pts, axis=0).max()), "count": int(len(pts))})
    return out



# Close-ups are features (an edge stretch, a small part, an overlap, the heel), aimed along the feature's own
# averaged outward normal, framed on its bounding box with 30% margin (12 cm at least), with everything nearer the
# camera than the feature clipped away so nothing occludes it. Each is gated on a coverage pass before it is kept.

CL_PX = 700
MIN_FRAME = 0.12
COVER_MIN = 0.35


def feature_candidates(objs, slot):
    subj = [(o, e, P, T, vn) for o, e, P, T, vn in objs if e["rendered"] and e.get("subject", True)]
    if not subj:
        return []
    lo = min(P[:, 2].min() for _, _, P, _, _ in subj)
    hi = max(P[:, 2].max() for _, _, P, _, _ in subj)
    cands = []

    def add(kind, o, e, pts, nrm, score):
        n = nrm.sum(0)
        if np.linalg.norm(n) < 1e-6:
            c = pts.mean(0)
            n = np.array([c[0], c[1], 0.0])
        n = n / max(np.linalg.norm(n), 1e-9)
        n[2] = float(np.clip(n[2], -0.5, 0.6))
        if np.linalg.norm(n[:2]) < 0.3:
            n[:2] = (n[:2] / max(np.linalg.norm(n[:2]), 1e-9)) * 0.3 if np.linalg.norm(n[:2]) > 1e-9 else (0, 0.3)
        n = n / np.linalg.norm(n)
        cands.append({"kind": kind, "obj": o, "label": e["label"], "pts": pts, "dir": n, "score": score})

    for o, e, P, T, vn in subj:
        loops = sorted(boundary_loops(P, T), key=lambda l: -l["length"])
        for l in loops[:8]:
            if l["length"] < 0.03:
                continue
            pts, idx = l["points"], l["idx"]
            c = pts.mean(0)
            ext = float(np.ptp(pts, axis=0).max())
            if ext > 0.16:      # a long loop (hem, neckline): take the stretch round its front-most point
                d = np.array([c[0], c[1], 0.0])
                facing = pts @ np.array([0, 1.0, 0])
                k = np.argmax(facing)
                sel = np.linalg.norm(pts - pts[k], axis=1) < 0.07
                pts, idx = pts[sel], idx[sel]
            z = pts[:, 2].mean()
            if abs(pts[:, 0].mean()) > 0.33 and z > 0.9:
                kind = "cuff or arm opening edge"
            elif z >= hi - 0.1 * (hi - lo) - 0.02:
                kind = "top edge (neckline / top)"
            elif z <= lo + 0.1 * (hi - lo) + 0.02:
                kind = "bottom edge (hem / sole)"
            else:
                kind = "garment edge"
            add(kind, o, e, pts, vn[idx], 2.0 + min(l["length"], 2.0))
        isls = islands(P, T)
        for isl in sorted(isls, key=lambda i: -i["count"])[:3]:
            if isl["extent"] >= 0.09:          # a whole part (circlet, glove, strap): frame its front half
                pts, idx = isl["points"], isl["idx"]
                c0 = pts.mean(0)
                d0 = np.array([c0[0], c0[1], 0.0]) if np.linalg.norm(c0[:2]) > 0.05 else np.array([0, 1.0, 0])
                d0 /= np.linalg.norm(d0)
                sel = (pts - c0) @ d0 >= 0
                if isl["extent"] > 0.35:       # large: a 20 cm stretch round its front-most point
                    k = np.argmax(pts @ d0)
                    sel &= np.linalg.norm(pts - pts[k], axis=1) < 0.10
                add("part of the garment (whole piece)", o, e, pts[sel], vn[idx[sel]], 1.0)
        for isl in isls:
            if 0.01 < isl["extent"] < 0.09 and isl["count"] >= 12:
                add("small separate part (bow, buckle, clasp, ring, button)", o, e, isl["points"], vn[isl["idx"]],
                    1.8 + min(isl["count"] / 1500, 1.0))
    for i, (oa, ea, Pa, Ta, vna) in enumerate(subj):
        for ob, eb, Pb, Tb, vnb in subj[i + 1:]:
            bv = bvh_of(Pb, Tb)
            step = max(1, len(Pa) // 5000)
            ids = [j for j in range(0, len(Pa), step) if bv.find_nearest(Vector(Pa[j]), 0.003)[0] is not None]
            if len(ids) >= 6:
                ids = np.array(ids)
                pts = Pa[ids]
                med = pts[np.argmin(np.linalg.norm(pts - np.median(pts, 0), axis=1))]
                sel = np.linalg.norm(pts - med, axis=1) < 0.06
                add(f"overlap of {ea['label'].split(':', 1)[1]} and {eb['label'].split(':', 1)[1]}", oa, ea,
                    pts[sel], vna[ids[sel]], 3.0)
    if (slot or "").lower() in ("boots", "vanityboots") or lo < 0.05:
        best = None
        for o, e, P, T, vn in subj:
            sel = (P[:, 2] < lo + 0.14) & (P[:, 0] > 0)
            if sel.sum() > 20 and (best is None or sel.sum() > best[2].sum()):
                best = (o, e, sel, P)
        if best:
            o, e, sel, P = best
            c = {"kind": "heel and sole from the side (her right foot)", "obj": o, "label": e["label"], "pts": P[sel],
                 "dir": np.array([1.0, 0, 0.05]) / np.linalg.norm([1.0, 0, 0.05]), "score": 10.0}
            cands.append(c)
    # order: best of each kind first, then the rest by score
    cands.sort(key=lambda c: -c["score"])
    first, rest, kinds = [], [], set()
    for c in cands:
        k = c["kind"].split(" of ")[0]
        (rest if k in kinds else first).append(c)
        kinds.add(k)
    return first + rest


def basis(d):
    d = Vector(d).normalized()
    right = d.cross(Vector((0, 0, 1)))
    if right.length < 1e-6:
        right = Vector((1, 0, 0))
    right.normalize()
    up = right.cross(d)
    return d, right, up


def where_text(c):
    pts = c["pts"]
    d = c["dir"]
    side = max({"front": (0, 1), "back": (0, -1), "her left": (-1, 0), "her right": (1, 0)}.items(),
               key=lambda kv: d[0] * kv[1][0] + d[1] * kv[1][1])[0]
    x = pts[:, 0].mean()
    lat = "centre" if abs(x) < 0.04 else ("her right" if x > 0 else "her left")
    return f"{side}, {lat}, z {pts[:, 2].min():.2f}-{pts[:, 2].max():.2f} m"


class CloseStage:
    def __init__(self, everything, body):
        sc = self.sc = bpy.context.scene
        self.everything, self.body = everything, body
        cam = bpy.data.objects.new("ccam", bpy.data.cameras.new("ccam"))
        cam.data.type = "ORTHO"
        sc.collection.objects.link(cam)
        self.cam = cam
        sun = bpy.data.objects.new("csun", bpy.data.lights.new("csun", "SUN"))
        sun.data.energy, sun.data.angle = 3.5, math.radians(2.0)
        sc.collection.objects.link(sun)
        self.sun = sun
        for o in bpy.data.objects:          # only the raking sun lights the close-ups
            if o.type == "LIGHT" and o is not sun:
                o.hide_render = True
        bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Strength"].default_value = 0.25
        self.white = bpy.data.materials.new("mask_w")
        self.white.use_nodes = True
        self.black = bpy.data.materials.new("mask_b")
        self.black.use_nodes = True
        for m, v in ((self.white, 1.0), (self.black, 0.0)):
            nt = m.node_tree
            for n in list(nt.nodes):
                if n.type != "OUTPUT_MATERIAL":
                    nt.nodes.remove(n)
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (v, v, v, 1)
            nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])

    def place(self, c):
        d, right, up = basis(c["dir"])
        P = c["pts"]
        ctr = Vector(P.mean(0))
        rel = P - np.array(ctr)
        w = float(np.ptp(rel @ np.array(right)))
        h = float(np.ptp(rel @ np.array(up)))
        size = max(max(w, h) * 1.3, MIN_FRAME)
        dist = 3.0
        self.cam.location = ctr + d * dist
        self.cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        self.cam.data.ortho_scale = size
        front = float((rel @ np.array(d)).max())
        self.cam.data.clip_start = max(0.01, dist - front - 0.03)    # nothing nearer than the feature
        self.cam.data.clip_end = dist + 1.0
        s = d * math.sin(math.radians(17)) + up * math.cos(math.radians(17))      # raking from above
        self.sun.rotation_euler = s.to_track_quat("Z", "Y").to_euler()
        self.sc.camera = self.cam
        return size, ctr, d, right, up

    def coverage(self, c, path):
        """Share of the frame the subject mesh covers, and where the feature's centre projects (0..1)."""
        keep = {o.name: list(o.data.materials) for o in self.everything}
        r = self.sc.render
        old = (r.resolution_x, r.resolution_y, self.sc.view_settings.view_transform, self.sc.world)
        r.resolution_x = r.resolution_y = 160
        self.sc.view_settings.view_transform = "Standard"
        for o in self.everything:
            o.data.materials.clear()
            o.data.materials.append(self.white if o == c["obj"] else self.black)
            o.hide_render = False
        self.sc.world = None
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(str(path))
        px = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4)[..., 0]
        bpy.data.images.remove(im)
        for o in self.everything:
            o.data.materials.clear()
            for m in keep[o.name]:
                o.data.materials.append(m)
        r.resolution_x, r.resolution_y, self.sc.view_settings.view_transform, self.sc.world = old
        return float((px > 0.5).mean())

    def shoot(self, path):
        r = self.sc.render
        r.resolution_x = r.resolution_y = CL_PX
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)


def closeups(objs, body, slot, cdir, mats):
    """mats: dict kind -> {label: material}; kinds 'clay' and 'claynm'."""
    everything = [o for o, e, *_ in objs if e["rendered"]] + [body]
    st = CloseStage(everything, body)
    chosen, rejected, tried = [], [], 0
    for c in feature_candidates(objs, slot):
        if len(chosen) >= 6:
            break
        if any(np.linalg.norm(c["pts"].mean(0) - k["pts"].mean(0)) < 0.08 for k in chosen):
            continue
        tried += 1
        size, ctr, d, right, up = st.place(c)
        cov = st.coverage(c, cdir / "_mask.png")
        if cov < COVER_MIN:
            rejected.append({"kind": c["kind"], "mesh": c["label"], "coverage": round(cov, 3), "where": where_text(c),
                             "_c": c})
            continue
        c["gate"] = "passed"
        k = len(chosen) + 1
        files = {}
        for kind in ("clay", "claynm"):
            for o, e, *_ in objs:
                o.data.materials.clear()
                o.data.materials.append(mats[kind][e["label"]])
            path = cdir / f"_cl{k:02d}_{kind}.png"
            st.shoot(path)
            files[kind] = str(path)
        c["coverage"] = cov
        c["size"] = size
        c["files"] = files
        chosen.append(c)
    # fewer than 3 passed: take the best-covered rejects (thin straps, cords) down to 12%, marked as such
    for r in sorted(rejected, key=lambda r: -r["coverage"]):
        if len(chosen) >= 3 or r["coverage"] < 0.12:
            break
        c = r["_c"]
        if any(np.linalg.norm(c["pts"].mean(0) - k["pts"].mean(0)) < 0.05 for k in chosen):
            continue
        size, *_ = st.place(c)
        k = len(chosen) + 1
        files = {}
        for kind in ("clay", "claynm"):
            for o, e, *_ in objs:
                o.data.materials.clear()
                o.data.materials.append(mats[kind][e["label"]])
            path = cdir / f"_cl{k:02d}_{kind}.png"
            st.shoot(path)
            files[kind] = str(path)
        c.update(coverage=r["coverage"], size=size, files=files, gate="below 35%, kept to reach 3")
        r["kept_anyway"] = True
        chosen.append(c)
    for r in rejected:
        r.pop("_c", None)
    try:
        (cdir / "_mask.png").unlink()
    except OSError:
        pass
    out = [{"kind": c["kind"], "mesh": c["label"].split(":", 1)[1], "where": where_text(c), "coverage": round(c["coverage"], 3),
            "frame_cm": round(c["size"] * 100, 1), "files": c["files"], "gate": c["gate"],
            "view_dir_blender": [round(float(x), 3) for x in c["dir"]]} for c in chosen]
    return out, rejected, tried


# ---------------- main ----------------

def main():
    clear()
    mode = JOB["mode"]
    full, body, bP, bT, bN = load_body(JOB.get("hide_codes", []))
    objs = load_meshes(JOB["meshes"])
    rendered = [o for o, e, *_ in objs if e["rendered"]]
    for o, e, *_ in objs:
        o.hide_render = not e["rendered"]
    result = {"timings": {}}
    if mode == "visual":
        t = time.time()
        result["measures"] = measure(objs, bP, bT, bN)
        np.savez_compressed(OUT / "pervertex.npz", **PERVERT)
        result["timings"]["measure_s"] = round(time.time() - t, 1)
    W, H = JOB.get("tile", (600, 800))
    cam, key, rim = setup_render(W, H)
    aspect = H / W
    clay = mat_flat("clay", (0.62, 0.62, 0.6), 0.55)
    skin = mat_flat("body", (0.30, 0.30, 0.31), 0.7)
    body.data.materials.append(skin)
    allP = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in rendered])
    tiles = []
    t = time.time()
    mats = {"clay": {}, "colour": {}, "tex": {}, "claynm": {}}
    for _, e, *_ in objs:
        mats["clay"][e["label"]] = clay
        mats["colour"][e["label"]] = mat_flat("c_" + e["label"], tuple(e["colour"]), 0.5)
        mats["tex"][e["label"]] = mat_textured("t_" + e["label"], e)
        mats["claynm"][e["label"]] = mat_textured("n_" + e["label"], {**e, "base_png": None, "alpha_test": False,
                                                                     "flat": (0.62, 0.62, 0.6)})

    def set_mats(kind):
        for o, e, *_ in objs:
            o.data.materials.clear()
            o.data.materials.append(mats[kind][e["label"]])

    dirs4 = [("front", (0, 1, 0)), ("back", (0, -1, 0)), ("left side", (-1, 0, 0)), ("right side", (1, 0, 0))]
    on_body = rendered + [body]
    c, s = frame(allP, [d for _, d in dirs4])

    def go(kind, name, d, objs_, centre, size, label):
        p = OUT / f"tile_{kind}_{name.split()[0]}.png"
        shoot(cam, key, rim, objs_, d, centre, size, p, aspect)
        tiles.append((label, str(p)))

    set_mats("clay")
    for name, d in dirs4:
        go("clay", name, d, on_body, c, s, "clay, on the body: " + name)
    if mode == "visual":
        set_mats("colour")
        for name, d in dirs4[:2]:
            go("colour", name, d, on_body, c, s, "one colour per mesh: " + name)
        set_mats("clay")
        q = [("front three-quarter", (0.7, 0.7, 0.15)), ("back three-quarter", (-0.7, -0.7, 0.15))]
        c2, s2 = frame(allP, [d for _, d in q])
        for name, d in q:
            go("alone", name, d, rendered, c2, s2, "garment alone: " + name)
    set_mats("tex")
    for name, d in (dirs4[:2] if mode == "visual" else dirs4):
        go("tex", name, d, on_body, c, s, "textured (BM x item dyes + NM): " + name)
    if mode == "visual":
        set_mats("claynm")
        for name, d in dirs4[:2]:
            go("claynm", name, d, on_body, c, s, "clay + normal map: " + name)
    result["timings"]["tiles_s"] = round(time.time() - t, 1)
    result["tiles"] = tiles
    if mode == "visual":
        t = time.time()
        cdir = Path(JOB["closeup_dir"])
        cdir.mkdir(parents=True, exist_ok=True)
        body.data.materials.clear()
        body.data.materials.append(mat_flat("body_dark", (0.16, 0.16, 0.17), 0.7))
        cl, rej, tried = closeups(objs, body, JOB.get("slot"), cdir, mats)
        result["closeups"], result["closeups_rejected"], result["closeups_tried"] = cl, rej, tried
        result["timings"]["closeups_s"] = round(time.time() - t, 1)
    result["timings"]["blender_total_s"] = round(time.time() - T0, 1)
    Path(JOB["result"]).write_text(json.dumps(result, indent=1), encoding="utf-8")
    if JOB.get("parts"):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import render_parts
        render_parts.run_parts(JOB)


if __name__ == "__main__" and JOB.get("mode") in ("visual", "outfit"):
    main()
