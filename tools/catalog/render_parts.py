"""Part renders, run inside the visual's own Blender session (render_sheet.py calls run_parts at the end of a visual
job that carries a "parts" block from parts.prepare).

Per part, from the part's own points (one side only for a mirrored pair):
 - candidate view directions: the averaged outward normal, both ends of the smallest principal axis (a thin loop,
   cord or ring seen face-on), and the four horizontal directions;
 - "alone" panels (clay + normal map, textured): the candidate with the largest projected area of the part
   (sum of |n.d| x triangle area), outward side preferred; every other mesh hidden;
 - context panel: the candidate, among the four with the largest projected area, with the most visible pixels of the
   part when the body and the rest of the garment are drawn (a 160 px mask render each);
 - framing: the part's projected bounding box in that view, 20% margin, 4 cm at least;
 - a whole-figure locator with the part in orange, from the front or the back.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_sheet as R  # noqa: E402

PX = 500
MASK_PX = 160


def basis(d):
    d = Vector(d).normalized()
    right = d.cross(Vector((0, 0, 1)))
    right = right.normalized() if right.length > 1e-3 else Vector((1, 0, 0))
    up = right.cross(d).normalized()
    return d, right, up


def framing(pts, d):
    d, right, up = basis(d)
    c = pts.mean(0)
    rel = pts - c
    u, v = rel @ np.array(right), rel @ np.array(up)
    ctr = Vector(c) + right * float((u.min() + u.max()) / 2) + up * float((v.min() + v.max()) / 2)
    size = max(float(max(np.ptp(u), np.ptp(v))) * 1.2, 0.04)
    return d, right, up, ctr, size


def candidates(pts, tri_n, tri_a, vn_sum):
    c = pts.mean(0)
    X = pts - c
    _, _, vt = np.linalg.svd(X[:: max(1, len(X) // 4000)], full_matrices=False)
    cands = []
    if np.linalg.norm(vn_sum) > 1e-6:
        cands.append(vn_sum / np.linalg.norm(vn_sum))
    cands += [vt[2], -vt[2]]
    cands += [np.array(v, float) for v in ((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0))]   # front, back, sides
    out = []
    for d in cands:
        d = d / np.linalg.norm(d)
        if all(np.dot(d, o) < 0.9 for o in out):
            out.append(d)
    outward = np.array([c[0], c[1], 0.0])
    score = []
    for d in out:
        a = float((np.abs(tri_n @ d) * tri_a).sum())
        # small bonus for looking at the outside of the body
        bonus = 1.0 + 0.1 * float(np.sign(np.dot(d, outward))) if np.linalg.norm(outward) > 0.03 else 1.0
        score.append(a * bonus)
    order = np.argsort(score)[::-1]
    return [out[i] for i in order]


def emission(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def set_mat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)


def run_parts(JOB, objs=None):
    out = Path(JOB["parts_out_dir"])
    out.mkdir(parents=True, exist_ok=True)
    R.clear()
    full, body, bP, bT, bN = R.load_body(JOB.get("hide_codes", []))
    objs = R.load_meshes(JOB["meshes"])
    for o, e, *_ in objs:
        o.hide_render = True
    cam, key, rim = R.setup_render(PX, PX)
    scene = bpy.context.scene
    light = R.mat_flat("light", (0.75, 0.75, 0.72), 0.5)
    dark = R.mat_flat("dark", (0.18, 0.18, 0.19), 0.7)
    orange = R.mat_flat("orange", (1.0, 0.45, 0.05), 0.5)
    white_e, black_e = emission("mask_w", (1, 1, 1)), emission("mask_k", (0, 0, 0))
    body.data.materials.clear()
    body.data.materials.append(dark)
    tris_npz = np.load(JOB["parts_tris"])
    data = {}
    for o, e, P, T, vn in objs:
        d = np.load(e["npz"])
        k = e["index"]
        cn = d[f"m{k}_corner_normals"] if f"m{k}_corner_normals" in d else None
        cu = d[f"m{k}_corner_uv0"] if f"m{k}_corner_uv0" in d else None
        if e.get("cull_backfaces"):
            T, cn, cu = R.face_game_normals(P, d[f"m{k}_tris"], cn, cu)
        data[k] = (o, e, P, T, vn, cn, cu)
    garment = [o for o, e, *_ in objs if e["rendered"]]
    result = {"parts": {}}

    def build(name, P, T, tt, cn, cu):
        t = T[tt]
        used = np.unique(t)
        remap = -np.ones(len(P), int)
        remap[used] = np.arange(len(used))
        corners = (tt[:, None] * 3 + np.arange(3)).ravel()
        return R.make_mesh(name, P[used], remap[t], None if cn is None else cn[corners], None if cu is None else cu[corners])

    def render(objs_on, path, d, ctr, size, res=PX):
        r = scene.render
        r.resolution_x = r.resolution_y = res
        R.aim(cam, ctr, ctr + d * 6)
        cam.data.ortho_scale = size
        cam.data.clip_start = 0.01
        _, right, _ = basis(d)
        R.aim(key, ctr, ctr + d * 4 + right * 2.5 + Vector((0, 0, 2.5)))
        R.aim(rim, ctr, ctr - d * 4 - right * 1.5 + Vector((0, 0, 1.5)))
        for ob in bpy.data.objects:
            if ob.type == "MESH":
                ob.hide_render = ob not in objs_on
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    def visible_pixels(objs_on, po, d, ctr, size):
        saved = {ob: list(ob.data.materials) for ob in objs_on}
        for ob in objs_on:
            set_mat(ob, white_e if ob is po else black_e)
        film = scene.render.film_transparent
        scene.render.film_transparent = True
        p = out / "_mask.png"
        render(objs_on, p, Vector(d), ctr, size, MASK_PX)
        scene.render.film_transparent = film
        for ob, ms in saved.items():
            ob.data.materials.clear()
            for m in ms:
                ob.data.materials.append(m)
        im = bpy.data.images.load(str(p), check_existing=False)
        px = np.array(im.pixels[:], np.float32).reshape(-1, 4)
        bpy.data.images.remove(im)
        return int(((px[:, 0] > 0.5) & (px[:, 3] > 0.5)).sum())

    for part in JOB["parts"]:
        n, k = part["n"], part["mesh_index"]
        o, e, P, T, vn, cn, cu = data[k]
        tris = tris_npz[f"s{n}"]
        rest_t = np.setdiff1d(np.arange(len(T)), tris)
        po = build(f"part{n}", P, T, tris, cn, cu)
        ro = build(f"rest{n}", P, T, rest_t, cn, cu) if len(rest_t) else None
        for x in (po, ro):
            if x is not None:
                x["cull"] = 1.0 if e.get("cull_backfaces") else 0.0
        others = [g for g in garment if g is not o] + ([ro] if ro else [])
        pts = P[np.unique(T[tris])]
        V = P[T[tris]]
        cr = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
        ta = 0.5 * np.linalg.norm(cr, axis=1)
        tn = cr / np.maximum(2 * ta[:, None], 1e-12)
        cands = candidates(pts, tn, ta, vn[np.unique(T[tris])].sum(0))
        files = {}
        # context: most visible pixels among the four best directions
        set_mat(po, light)
        for g in others:
            set_mat(g, dark)
        best, best_px = None, -1
        tried = []
        for d in cands[:4]:
            dd, _, _, ctr, size = framing(pts, d)
            vis = visible_pixels([po, body] + others, po, dd, ctr, size)
            tried.append({"dir": [round(float(x), 3) for x in dd], "visible_px": vis})
            if vis > best_px:
                best, best_px = d, vis
        dd, _, _, ctr, size = framing(pts, best)
        set_mat(po, light)
        render([po, body] + others, out / f"p{n:02d}_context.png", dd, ctr, size)
        files["context"] = str(out / f"p{n:02d}_context.png")
        files["context_dir"] = [round(float(x), 3) for x in dd]
        files["context_visible_share"] = round(best_px / MASK_PX ** 2, 3)
        files["context_tried"] = tried
        # alone: largest projected area, nothing else drawn
        da, _, _, ctra, sizea = framing(pts, cands[0])
        set_mat(po, R.mat_textured(f"n{n}", {**e, "base_png": None, "alpha_test": False, "flat": (0.62, 0.62, 0.6)}))
        render([po], out / f"p{n:02d}_claynm.png", da, ctra, sizea)
        set_mat(po, R.mat_textured(f"t{n}", e))
        render([po], out / f"p{n:02d}_tex.png", da, ctra, sizea)
        files["claynm"], files["tex"] = str(out / f"p{n:02d}_claynm.png"), str(out / f"p{n:02d}_tex.png")
        files["dir"] = [round(float(x), 3) for x in da]
        # locator
        set_mat(po, orange)
        for g in others:
            set_mat(g, light)
        allp = np.concatenate([bP, P])
        lc = Vector((0, 0, (allp[:, 2].min() + allp[:, 2].max()) / 2))
        ld = Vector((0, 1 if dd[1] >= 0 else -1, 0))
        r = scene.render
        R.aim(cam, lc, lc + ld * 6)
        cam.data.ortho_scale = float(np.ptp(allp[:, 2])) * 1.05
        r.resolution_x, r.resolution_y = 200, 300
        for ob in bpy.data.objects:
            if ob.type == "MESH":
                ob.hide_render = ob not in [po, body] + others
        r.filepath = str(out / f"p{n:02d}_locator.png")
        bpy.ops.render.render(write_still=True)
        files["locator"] = r.filepath
        for g in garment:
            g.hide_render = True
        for ob in (po, ro):
            if ob is not None:
                me = ob.data
                bpy.data.objects.remove(ob)
                bpy.data.meshes.remove(me)
        result["parts"][str(n)] = files
    Path(JOB["parts_result"]).write_text(json.dumps(result, indent=1), encoding="utf-8")
