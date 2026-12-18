"""Y2K Body Type 3: two pattern changes after the refit (2026-12-15, in-game check on Karlach).

1. The jeans' rise is cut taller. The jeans hide the body's Thighs region (code 184/185), which on the strong body reaches
   up to the waistband's top edge (Body Type 1 keeps 19-30 mm over it), so a ring of hidden body showed as a dark gap
   between the crop tee and the jeans. Every jeans piece above the hip is raised by RISE (blended in from Z0 to Z1) and
   graded to the body where it now sits: each height is scaled in width and depth by the torso's own ratio between its
   new and old height (GRADE_SIGMA). A tailor's taller rise cut to the waist at the new height; one smooth rule for every
   piece, so the waistband, loops, tab and hardware keep their places on the jeans. Two tries that set each point by its
   own distance from the body (and riders by the jeans under them) crushed the layers: 56 and 108 crossing pairs.
2. Optional (--ease=<m>), off: the tee's sleeve caps cut fuller over Karlach's infernal-engine plates
   (TIF_FS_NKD_Body_Karlach_A_MetalParts, never hidden by a mask), which stand 5 mm beyond the tee at the shoulder tips.
   Over the shoulder, both sides alike, the tee is eased out along the body's normal, fading over a broad zone. Three
   tries made the pose check worse (see EASE), so it waits for the user's choice.

  tools/bin/blender.cmd --background reference/game/workbench/y2k-fs.blend --python tools/regrade_y2k_fs.py -- [--ease=<m>] [--save]
"""
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BODY = "HUM_FS_NKD_Body_A_Mesh"
JEANS = ("Y2K_Jeans", "Y2K_Waistband", "Y2K_WaistTab", "Y2K_Fly", "Y2K_BackPockets", "Y2K_CargoPockets", "Y2K_CargoFlaps",
         "Y2K_FrontLoops", "Y2K_SideLoops", "Y2K_BackLoop", "Y2K_Patch", "Y2K_Button", "Y2K_Rivets")
RISE, Z0, Z1 = 0.025, 1.02, 1.15          # [mine] Body Type 1 keeps 19-30 mm over the hidden line; 25 mm restores that
EASE = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--ease=")), 0))
# [mine] off by default (2026-12-15): three tries made the pose check worse than no ease, the arm into the sleeve 6.3 mm
# without it: 10 mm ease over x 0.15-0.22 / z 1.48-1.56, re-skinned: 15.3 mm, folds 25.3k -> 53.0k pairs; 7 mm over
# x 0.08-0.26 / z 1.38-1.62, re-skinned: 10.7 mm, 31.6k; the same with the tee's weights kept: 10.7 mm, 34.6k
CAP = dict(x0=0.08, x1=0.26, z0=1.38, z1=1.62)   # shoulder zone: full ease beyond x1 and above z1, none inside x0 / below z0


def ss(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


body = bpy.data.objects[BODY]
me = body.data
col = me.color_attributes[0]
G = np.zeros(len(me.vertices))
if col.domain == "POINT":
    G = np.array([round(c.color[1] * 255) for c in col.data])
else:
    for li, loop in enumerate(me.loops):
        G[loop.vertex_index] = round(col.data[li].color[1] * 255)
torso = set(np.where(np.isin(G.astype(int), [184, 185, 50]))[0].tolist())   # hips, belly, waist: no arms or hands
bm = bmesh.new()
bm.from_mesh(me)
bm.transform(body.matrix_world)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in torso for v in f.verts)], context="FACES")
body_tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())


# The taller rise is graded height by height: each height of the jeans goes up by RISE x blend and is scaled, in width and
# in depth about the body's own centre, by the body's ratio between its new and old height (the torso's section, cut by a
# plane, smoothed over GRADE_SIGMA). One smooth rule for every piece, so each layer keeps its gap to the next.
GRADE_SIGMA = 0.015
ZG = np.arange(Z0 - 0.05, 1.42, 0.005)
SEC = []
for z in ZG:
    cut = bm.copy()
    res = bmesh.ops.bisect_plane(cut, geom=cut.verts[:] + cut.edges[:] + cut.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    pts = np.array([tuple(g.co) for g in res["geom_cut"] if isinstance(g, bmesh.types.BMVert)])
    cut.free()
    pts = pts[np.abs(pts[:, 0]) < 0.25] if len(pts) else pts
    SEC.append((pts[:, 0].max() - pts[:, 0].min(), pts[:, 1].max() - pts[:, 1].min(),
                (pts[:, 1].max() + pts[:, 1].min()) / 2) if len(pts) > 8 else (np.nan, np.nan, np.nan))
SEC = np.array(SEC)
for k in range(3):
    col_ = SEC[:, k]
    good = ~np.isnan(col_)
    col_ = np.interp(ZG, ZG[good], col_[good])
    kern = np.exp(-0.5 * (np.arange(-12, 13) * 0.005 / GRADE_SIGMA) ** 2)
    pad = np.pad(col_, 12, mode="edge")
    SEC[:, k] = np.convolve(pad, kern / kern.sum(), mode="valid")
WID, DEP, CY = (lambda z: np.interp(z, ZG, SEC[:, 0]), lambda z: np.interp(z, ZG, SEC[:, 1]),
                lambda z: np.interp(z, ZG, SEC[:, 2]))
print("OUT torso width/depth (mm) at", ", ".join(f"{z:.2f}: {WID(z) * 1000:.0f}/{DEP(z) * 1000:.0f}" for z in (1.05, 1.15, 1.20, 1.25, 1.30)))

for name in JEANS:
    o = bpy.data.objects[name]
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    worst, n = 0.0, 0
    for v in o.data.vertices:
        p = mw @ v.co
        w = ss(Z0, Z1, p.z)
        if w <= 0:
            continue
        z1 = p.z + RISE * w
        sx, sy = WID(z1) / WID(p.z), DEP(z1) / DEP(p.z)
        new = Vector((p.x * sx, CY(z1) + (p.y - CY(p.z)) * sy, z1))
        worst = max(worst, (new - p).length)
        v.co = mi @ new
        n += 1
    if n:
        print(f"OUT {name}: {n} vertices on the taller rise, largest move {worst * 1000:.1f} mm")

tee = bpy.data.objects["Y2K_Tee"]
mw, mi = tee.matrix_world, tee.matrix_world.inverted()
eased = 0
for v in (tee.data.vertices if EASE else []):
    p = mw @ v.co
    w = ss(CAP["x0"], CAP["x1"], abs(p.x)) * ss(CAP["z0"], CAP["z1"], p.z)
    if w <= 0:
        continue
    loc, nrm, _, _ = body_tree.find_nearest(p)
    out = p - loc
    out = out.normalized() if out.length > 1e-6 else nrm
    v.co = mi @ (p + out * EASE * w)
    eased += 1
if EASE:
    print(f"OUT Y2K_Tee: {eased} vertices eased over the shoulders (max {EASE * 1000:.0f} mm)")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
