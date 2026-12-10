"""Harlequin Body Type 2, build 1.0.0.30: the stock's seat on the shirt, and what of the neck shows round it. Read-only.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/measure_harlequin_m_stock_seat.py -- json=<file> [frames=4] [head=ELF_M_NKD_Head_A]

Per pose (rest, then `frames` even times through each of the human's and the elf's idle, walk, run and sprint):

- slot: per column of the stock (HQM_Collar, 47 columns of 16 points), the distance from the column's base, down the
  band's own slope, to the shirt's surface: how far the stock stands off the shirt it should be sewn to. A miss within
  40 mm is "open" (the shirt's front V, which the jabot covers).
- base_to_shirt: per column, the nearest distance from the stock's lowest point to the shirt (the gap of the seam).
- cover: the head's neck and the visible body from the stock's top line, less 2 mm [mine], to 30 mm [mine] under its
  base, all round. Of the skin points that face the viewer and are not hidden by the skin itself, each is covered (its
  ray to the viewer meets a worn piece), over the top (the ray leaves the stock's outer radius above its top: the neck
  seen over a collar that stands off it, not counted), through the slot (it leaves under the stock's base: between the
  stock and the shirt, the fault) or past the band's edge (between, within 1 mm of the edges' interpolated lines; listed).
  cover = covered / (covered + slot). The zone is also held within 13 cm [mine] of the neck's centre (a sprint's lean
  otherwise brought the hands in)., seen from each view: the share of the skin points that face
  the viewer and are not hidden by the skin itself whose ray to the viewer meets a worn piece (shirt, stock, waistcoat,
  buttons, jabot). 1.0 = nothing shows. Views (world, as the game's camera): az 0 front, -90 his right, +90 his left; el above level.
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import meshlib as ml  # noqa: E402

OPT = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
CY = -0.006                     # the neck's centre (y) at the collar [measured, fit_harlequin_m_vanilla_cravat.CY]
MASK = (50, 30, 65, 80, 110, 130)
WORN = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]
VIEWS = {"his-right-90": (-90, 0), "his-right-90-up10": (-90, 10), "his-right-70": (-70, 5), "his-left-90": (90, 0),
         "his-left-90-up10": (90, 10), "his-left-70": (70, 5), "front": (0, 0), "his-right-45": (-45, 0),
         "his-left-45": (45, 0), "front-above-30": (0, 30), "front-below-30": (0, -30)}
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
code = ml.body_region_codes(body, MASK[0])
hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in MASK)}
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
bm.to_mesh(body.data)
bm.free()
HEAD = OPT.get("head", "ELF_M_NKD_Head_A")
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ROOT / f"reference/game/workbench/build-harlequin-m-cravat/heads/{HEAD}.gltf"))
head = None
for o in [o for o in bpy.data.objects if o not in before]:
    if o.type == "MESH" and o.name == f"{HEAD}_Mesh":
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o.modifiers.new("Armature", "ARMATURE").object = rig
        head = o
assert head is not None

col = bpy.data.objects["HQM_Collar"]
C0 = np.array([tuple(col.matrix_world @ v.co) for v in col.data.vertices])
A0 = np.degrees(np.arctan2(C0[:, 0], C0[:, 1] - CY))
order = np.argsort(A0)
COLS = [np.sort(c) for c in np.split(order, np.where(np.diff(A0[order]) > 0.4)[0] + 1)]
# each column by its azimuth as built in 1.0.0.28 (a seated column's mean moves a little)
CANON = [-176.7, -170.0, -163.4, -156.8, -150.1, -143.5, -136.9, -130.2, -123.6, -117.0, -110.3, -103.7, -97.0, -90.4,
         -83.8, -77.1, -67.6, -58.0, -48.4, -38.8, -29.2, -19.7, -10.1, 0.0, 10.1, 19.7, 29.2, 38.8, 48.4, 58.0, 67.6,
         77.1, 83.8, 90.4, 97.0, 103.7, 110.3, 117.0, 123.6, 130.2, 136.9, 143.5, 150.1, 156.8, 163.4, 170.0, 176.7]
COL_AZ = [min(CANON, key=lambda x: abs(x - float(A0[c].mean()))) for c in COLS]
assert len(set(COL_AZ)) == 47
assert len(COLS) == 47 and all(len(c) == 16 for c in COLS), "the stock is not 47 columns of 16"


def pose(spec):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = Matrix.Identity(4)
    rig.data.pose_position = "POSE"
    if spec != "rest":
        lab, t = spec.rsplit("-", 1)
        rg, tag = lab.split(":", 1)
        files = {(r, tg): p for _l, tg, r, p in anim_poses.loop_files("HUM_M")}
        anim_poses.apply(rig, anim_poses.world_deltas(SKEL, anim_poses.Animation(files[(rg, tag)]), float(t)))
    bpy.context.view_layer.update()


def posed(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    V = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    T = np.array([tuple(t.vertices) for t in me.loop_triangles])
    N = np.array([tuple((o.matrix_world.to_3x3() @ t.normal).normalized()) for t in me.loop_triangles])
    ev.to_mesh_clear()
    return V, T, N


def tree(V, T):
    return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in T], all_triangles=True)


def measure(spec):
    pose(spec)
    M = {o.name: posed(o) for o in [bpy.data.objects[n] for n in WORN] + [body, head]}
    cV = M["HQM_Collar"][0]
    tsh = tree(*M["HQM_Shirt"][:2])
    # the neck's axis, posed: Neck_M's deform carries the rest centre line
    pb = rig.pose.bones["Neck_M"]
    D = rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ rig.matrix_world.inverted()
    c0, up = D @ Vector((0, CY, 1.60)), (D.to_3x3() @ Vector((0, 0, 1))).normalized()
    slot = {}
    for a, c in zip(COL_AZ, COLS):
        P = cV[c]
        h = P @ np.array(up)
        base, top = P[np.argmin(h)], P[np.argmax(h)]
        u = Vector(base - top).normalized()
        hit = tsh.ray_cast(Vector(base) + u * 0.0002, u, 0.04)
        slot[a] = round((hit[3] + 0.0002) * 1000, 2) if hit[0] is not None else "open"
    # cover
    W = [M[n] for n in WORN]
    WV = np.vstack([w[0] for w in W])
    off = np.cumsum([0] + [len(w[0]) for w in W])[:-1]
    WT = np.vstack([w[1] + o for w, o in zip(W, off)])
    tworn = tree(WV, WT)
    SV = np.vstack([M[body.name][0], M[head.name][0]])
    ST = np.vstack([M[body.name][1], M[head.name][1] + len(M[body.name][0])])
    SN = np.vstack([M[body.name][2], M[head.name][2]])
    tskin = tree(SV, ST)
    # skin points: each triangle's centre and its three mid-edge-centre points; the body's only near the neck at rest
    # (z > 1.50 m, within 12 cm of the centre line [mine]): in the sprint the hands come within 13 cm of the neck
    keep = np.concatenate([REST_NEAR_NECK, np.ones(len(M[head.name][1]), bool)])
    tri = SV[ST[keep]]
    pts = np.concatenate([tri.mean(1)] + [(tri.mean(1) + tri[:, k]) / 2 for k in range(3)])
    nrm = np.concatenate([SN[keep]] * 4)
    rel = pts - np.array(c0)
    hz = rel @ np.array(up)
    radial = rel - np.outer(hz, np.array(up))
    paz = np.degrees(np.arctan2(radial[:, 0], radial[:, 1]))
    # the stock's top and base line and its outer radius by azimuth, posed (per column, interpolated round the neck)
    ch = (cV - np.array(c0)) @ np.array(up)
    crad = np.linalg.norm((cV - np.array(c0)) - np.outer(ch, np.array(up)), axis=1)
    tops = np.array([ch[c].max() for c in COLS])
    bases = np.array([ch[c].min() for c in COLS])
    rads = np.array([crad[c].max() for c in COLS])
    # each column at its posed azimuth round the posed neck (the elf idle moves the neck 17 mm sideways)
    caz = np.degrees(np.arctan2(cV[:, 0] - c0.x, cV[:, 1] - c0.y))
    az = np.array([float(np.median(caz[c])) for c in COLS])
    o_ = np.argsort(az)
    ext = np.concatenate([az[o_] - 360, az[o_], az[o_] + 360])

    def line(a, vals):
        return np.interp(a, ext, np.tile(np.asarray(vals)[o_], 3))
    tz, bz = line(paz, tops), line(paz, bases)
    r = np.linalg.norm(radial, axis=1)
    zone = (hz < tz - 0.002) & (hz > bz - 0.030) & (r < 0.12) & (np.linalg.norm(rel, axis=1) < 0.13)
    cover = {}
    steps = np.arange(0, 0.15, 0.0005)
    for name, (va, ve) in VIEWS.items():
        a_, e_ = math.radians(va), math.radians(ve)
        d = np.array([math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)])
        cand = zone & (nrm @ d > 0.05)
        n_cov = n_top = n_band = 0
        where = []
        for p in pts[cand]:
            o = Vector(p + d * 0.0003)
            if tskin.ray_cast(o, Vector(d), 1.0)[0] is not None:
                continue
            if tworn.ray_cast(o, Vector(d), 1.0)[0] is not None:
                n_cov += 1
                continue
            # not hidden: where does the ray leave the stock's outer radius? Above its top: the neck seen over a collar
            # that stands off it (not a fault). Under its base (1 mm [mine] tolerance): through the slot between the
            # stock and the shirt (the fault). Between: past the band's edge (counted on its own).
            q = p + np.outer(steps, d) - np.array(c0)
            qh = q @ np.array(up)
            qr = np.linalg.norm(q - np.outer(qh, np.array(up)), axis=1)
            qa = np.degrees(np.arctan2(q[:, 0], q[:, 1]))
            k = np.where(qr > line(qa, rads) + 0.0005)[0]
            k = k[0] if len(k) else len(steps) - 1
            if qh[k] >= line(qa[k], tops) - 0.001:
                n_top += 1
            elif qh[k] <= line(qa[k], bases) + 0.001:
                where.append(p)
            else:
                n_band += 1
        wh = np.array(where)
        n_c = n_cov + len(where)
        cover[name] = dict(points=n_c, covered=round(n_cov / n_c, 4) if n_c else None, slot=len(where),
                           over_top=n_top, past_band_edge=n_band,
                           slot_z=[round(float(wh[:, 2].min()), 4), round(float(wh[:, 2].max()), 4)] if len(wh) else None,
                           slot_az=[round(float(x), 1) for x in np.percentile(
                               np.degrees(np.arctan2(wh[:, 0] - c0.x, wh[:, 1] - c0.y)), [0, 50, 100])] if len(wh) else None)
    # the stock's base off the shirt: per column, the nearest distance from its lowest point to the shirt
    near = {}
    for a, c in zip(COL_AZ, COLS):
        P = cV[c]
        base = P[np.argmin(P @ np.array(up))]
        near[a] = round(tsh.find_nearest(Vector(base))[3] * 1000, 2)
    return dict(slot_mm=slot, base_to_shirt_mm=near, cover=cover)


SKEL = anim_poses.Skeleton("HUM_M")
for _pb in rig.pose.bones:
    _pb.rotation_mode = "QUATERNION"
    _pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
_bV, _bT, _ = posed(body)
_bc = _bV[_bT].mean(1)
REST_NEAR_NECK = (_bc[:, 2] > 1.50) & (np.abs(_bc[:, 0]) < 0.12)
NF = int(OPT.get("frames", 4))
specs = ["rest"]
for _l, tag, rg, path in anim_poses.loop_files("HUM_M"):
    L = anim_poses.Animation(path).length
    specs += [f"{rg}:{tag}-{L * k / NF:.2f}" for k in range(NF)]
out = {"head": HEAD, "views": VIEWS, "columns_az": COL_AZ, "poses": {}}
for s in specs:
    out["poses"][s] = measure(s)
    cv = out["poses"][s]["cover"]
    sl = out["poses"][s]["slot_mm"]
    num = lambda keys: max([sl[k] for k in keys if sl[k] != "open"] or [0])   # noqa: E731
    nb = out["poses"][s]["base_to_shirt_mm"]
    print(f"OUT {s}: base-shirt R " + ",".join(str(nb[a]) for a in (-29.2, -38.8, -48.4, -58.0, -67.6, -77.1, -90.4)) + " L "
          + ",".join(str(nb[a]) for a in (29.2, 38.8, 48.4, 58.0, 67.6, 77.1, 90.4)) + " | " + " ".join(f"{k} {v['covered']}" for k, v in cv.items()))
# the worst over the loops, per view and side
summ = {"cover_min": {}, "slot_max_mm": {}}   # slot = the base's nearest distance to the shirt
for k in VIEWS:
    vals = [(p["cover"][k]["covered"], s) for s, p in out["poses"].items() if p["cover"][k]["covered"] is not None]
    summ["cover_min"][k] = dict(rest=out["poses"]["rest"]["cover"][k]["covered"], worst=min(vals))
for a in COL_AZ:
    vals = [(p["base_to_shirt_mm"][a], s) for s, p in out["poses"].items()]
    summ["slot_max_mm"][a] = dict(rest=out["poses"]["rest"]["base_to_shirt_mm"][a], worst=max(vals))
out["summary"] = summ
Path(OPT["json"]).parent.mkdir(parents=True, exist_ok=True)
Path(OPT["json"]).write_text(json.dumps(out, indent=1), encoding="utf-8")
print("SUMMARY", json.dumps(summ))
