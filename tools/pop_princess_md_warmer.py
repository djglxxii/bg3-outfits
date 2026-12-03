"""Pop Princess shoes item: the leg warmer from the Marvelous Designer drape the user picked (2026-12-03, "C looks
perfect": low-gauge knit, 15 mm collision thickness, the lower piece lengthened to 2.8x; review/md-warmer-trial-
textured-v1.png). Replaces PP_Warmer; the rolled warmer built by tools/create_pop_princess_warmers.py goes to the hidden
collection v1_PP_WarmerRolls (renamed v1_PP_WarmerRolls).

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\pop-princess.blend --python-exit-code 1
      --python tools\\pop_princess_md_warmer.py -- [--drape=<obj>] [--drape-right=<obj>|same] [--low=2.8] [--thick=10] [--ribs=40] [--save]

The drape (reference/game/pop-princess/md/, made by tools/md_tube_drape.py; docs/developer-handbook.md, 2026-12-03
"Bunched tubes" and "Bunching a tube in Marvelous Designer") is her left warmer only: three pieces (top band, upper, lower), MD's thin OBJ.
- Each corner's UV is placed by its pattern position: MD's UV box of each piece mapped onto the piece's pattern mm
  (width x its 85% width shrinkage, height x its height shrinkage), the three stacked as one tube (lower, upper, band),
  then scaled to the warmer maps' own 5,167 px/m with the circumference at exactly --ribs rib periods (48.48 px,
  measured on Warmer_NM as 48.48 and straightened to 48 by the maps script), so the rib meets itself at the back seam. tools/pop_princess_md_warmer_maps.py paints the
  maps for this layout.
- Welded at MD's seams (equal positions), smoothed as in the approved render (factor 0.5, 3 rounds) and given
  --thick mm centred on the sheet (Solidify, even, with a rim), as rendered.
- Her right leg: a second drape of the same tube (--drape-right; lengthened by another path, so its folds differ),
  built the same way and mirrored. --drape-right=same mirrors the left drape, as up to 1.0.0.18.
- Both legs' lining kept 2.5 mm [mine] outside the leg skin, the sock and the shoe where it comes nearer (after the
  mirror: the right shoe is not an exact mirror of the left, and the mirrored copy crossed its sole and upper), and
  lifted over the buckles to their height + 2.5 mm (their corners poked 0.7 mm through).
Weights come after (tools/skin_pop_princess_maryjanes.py), as for the rolled warmer.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdlib  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
DRAPE = ROOT / OPT.get("drape", "reference/game/pop-princess/md/drape-t15-280.obj")
# her right leg: its own drape of the same tube, mirrored, so the two legs aren't copies (user 2026-12-03: "I would like for
# them not to be copied"); --drape-right=same mirrors the left as before
DRAPE_R = OPT.get("drape-right", "reference/game/pop-princess/md-right/drape-r15-280.obj")
DRAPE_R = DRAPE if DRAPE_R == "same" else ROOT / DRAPE_R
LOW = float(OPT.get("low", 2.8))                 # the lower piece's height shrinkage at export (MD run t15)
THICK = float(OPT.get("thick", 10)) / 1000       # as rendered for the pick [mine]
RIBS = int(OPT.get("ribs", 40))                  # rib periods round the tube [mine: 0.85 x 421-453 mm / 9.4 mm = 38-41]
PXM, PERIOD, SIZE, PAD = 5167.0, 48, 4096, 16    # Warmer maps: px per metre (measured), rib period (the maps' straightened rib, 48.48 measured), size, inset
# pattern mm of the three pieces (MD, after import) and their width shrinkage (md_sim.py: 85% on the upper and lower)
SIZES = [(383.4, 17.4, 1.0), (421.3, 172.3, 0.85), (452.6, 174.9, 0.85)]
CLEAR = 0.0025                                  # [mine] off the leg, sock and shoe
FOOT, FADE = 0.008, 0.008                       # [mine] round each buckle vertex: full lift, then fading (its corners poked 0.7 mm through)
NAME, OLD = "PP_Warmer", "v1_PP_WarmerRolls"

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")


def build(path, tag):
    """One left-leg drape: UVs from the pattern, welded, smoothed, thickened, the shell's and rims' UVs fixed."""
    V, pieces, UV = mdlib.read_obj(str(path), uv=True)
    pieces = sorted(pieces, key=lambda p: int(p[0].split("_")[-1]))      # Pattern_<id> in creation order: band, top, low
    assert len(pieces) == 3, [p[0] for p in pieces]
    y0 = {2: 0.0, 1: SIZES[2][1] * LOW}
    y0[0] = y0[1] + SIZES[1][1]
    total_mm = y0[0] + SIZES[0][1]
    faces, fuv = [], []
    for k, (name, fs) in enumerate(pieces):
        ix = sorted({i for f in fs for i in f})
        lo, hi = UV[ix].min(0), UV[ix].max(0)
        W, H, ws = SIZES[k]
        hs = LOW if k == 2 else 1.0
        for f in fs:
            faces.append(f)
            cu = []
            for i in f:
                a, c = (UV[i] - lo) / (hi - lo)              # MD: u round the piece, v along it (corr(v, height) = 1.0)
                y_mm = y0[k] + c * H * hs
                cu.append(((PAD + a * RIBS * PERIOD) / SIZE, (PAD + y_mm / 1000 * PXM) / SIZE))
            fuv.append(cu)
    print(f"OUT {tag}: island {RIBS * PERIOD:.0f} x {total_mm / 1000 * PXM:.0f} px of {SIZE} (tube {total_mm:.0f} mm long as cut)")

    me = bpy.data.meshes.new("PP_WarmerMD_" + tag)
    me.from_pydata([tuple(v) for v in V], [], faces)
    me.update()
    ul = me.uv_layers.new(name="UVMap")
    for p, cu in zip(me.polygons, fuv):
        for l, q in zip(p.loop_indices, cu):
            ul.data[l].uv = q
    bm = bmesh.new()
    bm.from_mesh(me)
    n0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    print(f"OUT {tag}: welded {n0} -> {len(bm.verts)} vertices")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    for _ in range(3):                               # empty slots, so Solidify can tag the shell (1) and the rims (2)
        me.materials.append(None)
    ob = bpy.data.objects.new("PP_WarmerMD_" + tag, me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("smooth", "SMOOTH")
    m.factor, m.iterations = 0.5, 3
    m = ob.modifiers.new("solid", "SOLIDIFY")
    m.thickness, m.offset, m.use_even_offset, m.use_rim = THICK, 0.0, True, True
    m.material_offset, m.material_offset_rim = 1, 2   # tags the inner shell (its copied UVs run against its reversed faces) and the rims
    dg = bpy.context.evaluated_depsgraph_get()
    solid = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = solid
    # the inner shell: its UVs mirrored across the island (u -> island's far side), so they wind with its faces (the
    # exporter's fold gate counted 17,610 folded triangles otherwise); its knit is the outside's, mirrored
    u0, u1 = PAD / SIZE, (PAD + RIBS * PERIOD) / SIZE
    shell, inner = 0, set()
    uvd = solid.uv_layers.active.data
    for poly in solid.polygons:
        if poly.material_index == 1:
            shell += 1
            inner.update(poly.vertices)
            for li in poly.loop_indices:
                uvd[li].uv.x = u0 + u1 - uvd[li].uv.x
    print(f"OUT {tag}: inner shell: {shell} faces, UVs mirrored")
    # the rims at the open ends: their inner corners kept the outside's UVs, so each rim had no UV area (the gate: 210
    # faces). Each rim's outer corners keep their u and step THICK into the island, a strip of the knit.
    vmid, dv, rims = (PAD + total_mm / 2000 * PXM) / SIZE, THICK * PXM / SIZE, 0
    for poly in solid.polygons:
        if poly.material_index == 2:
            rims += 1
            for li, vi in zip(poly.loop_indices, poly.vertices):
                if vi not in inner:                          # the outer corners step in (the inner ones folded all 420)
                    uv = uvd[li].uv
                    uv.y += dv if uv.y < vmid else -dv
    for poly in solid.polygons:
        poly.material_index = 0
    # UVs on a 1/2^20 grid: across MD's seams the same point's u came out one float step apart, the glTF exporter kept the
    # two corners apart, and LSLib (packing them equal) merged them and left the indices past the end (GR2 read-back failed)
    for d in uvd:
        d.uv = (round(d.uv.x * 1048576) / 1048576, round(d.uv.y * 1048576) / 1048576)
    print(f"OUT {tag}: rims: {rims} faces given a {THICK * 1000:.0f} mm strip")
    solid.materials.clear()
    bpy.data.meshes.remove(me)
    return ob


ob = build(DRAPE, "L")
# her right leg: its own drape, mirrored
rob = build(DRAPE_R, "R")
right = rob.data.copy()
right.transform(np.diag([-1.0, 1.0, 1.0, 1.0]).tolist())
bm = bmesh.new()
bm.from_mesh(right)
bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(right)
bm.free()
bm = bmesh.new()
bm.from_mesh(ob.data)
bm.from_mesh(right)
final = bpy.data.meshes.new(NAME)
bm.to_mesh(final)
bm.free()
bpy.data.meshes.remove(right)
for o in (ob, rob):
    me = o.data
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
# keep it off the leg: nearest point on the leg skin, sock and shoe; inside or nearer than CLEAR -> out along its normal
obs = [bpy.data.objects[n] for n in ("SH_Leg_Skin", "SH_Sock", "SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle")]
LV, LF = [], []
for o in obs:
    base = len(LV)
    LV += [o.matrix_world @ v.co for v in o.data.vertices]
    LF += [tuple(base + i for i in p.vertices) for p in o.data.polygons]
tree = BVHTree.FromPolygons(LV, LF)
moved = worst = 0
for v in final.vertices:
    q, n, _i, d = tree.find_nearest(v.co)
    s = (v.co - q).dot(n)
    if s < CLEAR:
        worst = min(worst, s)
        v.co = q + n * CLEAR + (v.co - q - n * s)
        moved += 1
print(f"OUT lining kept {CLEAR * 1000:.1f} mm off the leg: {moved} vertices moved (deepest {-worst * 1000:.1f} mm inside), both legs")
# the buckle stands off the strap and its corners reach between the warmer's vertices: over its footprint the warmer is
# lifted off the strap to the buckle's own height + CLEAR (each buckle vertex's offset from the strap, sock and shoe),
# fading out by FADE beyond it. Only vertices nearer than that move, so the knit thins a little there.
bk = bpy.data.objects["SH_ShoeBuckle"]
BK = [bk.matrix_world @ v.co for v in bk.data.vertices]
base = [o for o in obs if o.name != "SH_ShoeBuckle"]
BV, BF = [], []
for o in base:
    k = len(BV)
    BV += [o.matrix_world @ v.co for v in o.data.vertices]
    BF += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
btree = BVHTree.FromPolygons(BV, BF)
bh = []
for c in BK:
    q, n, _i, _d = btree.find_nearest(c)
    bh.append((c, q, (c - q).dot(n)))
moved, lift = 0, 0.0
for v in final.vertices:
    need = 0.0
    for c, q, h in bh:
        d = (v.co - c).length
        if d < FOOT + FADE:
            need = max(need, (h + CLEAR) * (1.0 if d < FOOT else 1.0 - (d - FOOT) / FADE))
    if need > 0:
        q, n, _i, _d = btree.find_nearest(v.co)
        s = (v.co - q).dot(n)
        if s < need:
            v.co += n * (need - s)
            moved += 1
            lift = max(lift, need - s)
print(f"OUT {moved} vertices lifted over the buckles, at most {lift * 1000:.1f} mm (buckle {max(h for _, _, h in bh) * 1000:.1f} mm off the strap)")

# where two rolls touch, smoothing and the thickness leave the outer skins crossing a little (the exporter's gate counts
# them at rest): each crossing triangle's corners step back against their own normal, 0.3 mm a round, until none cross
for rnd in range(30):
    final.calc_loop_triangles()
    TV = [v.co.copy() for v in final.vertices]
    TT = [tuple(t.vertices) for t in final.loop_triangles]
    tt = BVHTree.FromPolygons(TV, TT, all_triangles=True)
    pairs = [(i, j) for i, j in tt.overlap(tt) if i < j and not set(TT[i]) & set(TT[j])]
    if not pairs:
        break
    step = {}
    for i, j in pairs:
        for t in (i, j):
            n = final.loop_triangles[t].normal
            for k in TT[t]:
                step.setdefault(k, Vector())
                step[k] -= n
    for k, d in step.items():
        final.vertices[k].co += d.normalized() * 0.0003
    print(f"OUT round {rnd}: {len(pairs)} crossing pairs, {len(step)} vertices stepped back")
else:
    raise SystemExit("OUT self-crossings left after 30 rounds")
final.calc_loop_triangles()
tris = len(final.loop_triangles)

old = bpy.data.objects.get(NAME)
coll = bpy.data.collections["PP_ShoesItem"]
if old is not None:
    keep = bpy.data.collections.get(OLD) or bpy.data.collections.new(OLD)
    if keep.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(keep)
    mats = list(old.data.materials)
    if bpy.data.objects.get(OLD) is None:              # the first run keeps the rolled warmer; later runs replace
        for c in list(old.users_collection):
            c.objects.unlink(old)
        keep.objects.link(old)
        old.name = OLD
        old.hide_render = True
    else:
        bpy.data.objects.remove(old)
    keep.hide_render = True
    for vl in bpy.context.scene.view_layers:
        lc = vl.layer_collection.children.get(OLD)
        if lc:
            lc.exclude = True
else:
    mats = []
new = bpy.data.objects.new(NAME, final)
coll.objects.link(new)
for mt in mats:
    final.materials.append(mt)
arm = bpy.data.objects["Armature"]
new.parent = arm
mod = new.modifiers.new("Armature", "ARMATURE")
mod.object = arm
zs = [v.co.z for v in final.vertices]
print(f"OUT {NAME}: {len(final.vertices)} vertices, {tris} triangles (both legs), z {min(zs):.3f}-{max(zs):.3f}; "
      f"rolled warmer kept as {OLD}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
