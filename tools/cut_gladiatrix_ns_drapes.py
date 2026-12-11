"""Gladiatrix drapes cut from Larian's Nightsong side drapes (user 2026-12-10: "go with Nightsong, widen them as far as it
allows"; the MD cascades, tools/gladiatrix_md_drapes.py, stay on the workbench hidden as GX_Drapes).

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/cut_gladiatrix_ns_drapes.py -- [measure] [--save]

Source: HUM_F_ARM_Nightsong_A_Body_OLD (Models, Shared; extract reference/game/nightsong/, ignored): one 55,826-triangle
skinned mesh on the vanilla HUM_F body. Its side drapes are four islands, two per side (a face and a back layer each,
the same outline). In the base game they are skinned only: the GR2 has no cloth paint and no proxy.

Step 1 (this file): the four islands, their UVs and weights, into GX_DrapesNS (collection GX_CostumeItem) on the
workbench rig, with an untouched copy GX_DrapesNS_Larian (excluded) as the baseline; then each layer's edges by height.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import bmesh
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC = ROOT / "reference/game/nightsong/HUM_F_ARM_Nightsong_A_Body_OLD.glb"
NAME, REFN, COLL, MAT = "GX_DrapesNS", "GX_DrapesNS_Larian", "GX_CostumeItem", "GX_Costume"
REPORT = ROOT / "projects/gladiatrix-costume/review/drapes-ns-cut.json"


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
SOLE = min((body.matrix_world @ v.co).z for v in body.data.vertices)

for n in (NAME, REFN):
    o = bpy.data.objects.get(n)
    if o is not None:
        bpy.data.objects.remove(o, do_unlink=True)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(SRC))
new = [o for o in bpy.data.objects if o not in before]
src = next(o for o in new if o.type == "MESH" and len(o.data.vertices) > 1000)
arm = next(o for o in new if o.type == "ARMATURE")
diffs = sorted(((arm.matrix_world @ b.head_local - rig.matrix_world @ rig.data.bones[b.name].head_local).length, b.name)
               for b in arm.data.bones if b.name in rig.data.bones)
out(f"bind vs workbench rest: largest {1000 * diffs[-1][0]:.2f} mm ({diffs[-1][1]})")

# the drape islands: whole islands lying outside |x| .14 and below the belt
mw = src.matrix_world.copy()
bm = bmesh.new(); bm.from_mesh(src.data); bm.verts.ensure_lookup_table()
seen, keep_v = set(), set()
for v in bm.verts:
    if v.index in seen:
        continue
    st, comp = [v], []
    seen.add(v.index)
    while st:
        x = st.pop(); comp.append(x.index)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen:
                seen.add(y.index); st.append(y)
    P = np.array([tuple(mw @ src.data.vertices[i].co) for i in comp])
    if len(comp) > 1000 and np.abs(P[:, 0]).min() > .14 and P[:, 2].max() < 1.12:
        keep_v |= set(comp)
        out(f"island {len(comp)} vertices, x {P[:, 0].min():+.3f}..{P[:, 0].max():+.3f}, z {P[:, 2].min():.3f}..{P[:, 2].max():.3f}")
bm.free()
assert len(keep_v) == 2 * (1685 + 1543), len(keep_v)
o = src
o.parent = None
bmk = bmesh.new(); bmk.from_mesh(o.data); bmk.verts.ensure_lookup_table()
bmesh.ops.delete(bmk, geom=[v for v in bmk.verts if v.index not in keep_v], context="VERTS")
bmk.to_mesh(o.data); bmk.free()
o.matrix_world = mw
o.parent = rig
o.matrix_world = mw
o.matrix_parent_inverse.identity()
for m in list(o.modifiers):
    o.modifiers.remove(m)
o.modifiers.new("Armature", "ARMATURE").object = rig
missing = [g.name for g in o.vertex_groups if g.name not in rig.data.bones]
assert not missing, missing
used = {g.group for v in o.data.vertices for g in v.groups if g.weight > 0}
for g in [g for g in o.vertex_groups if g.index not in used]:
    o.vertex_groups.remove(g)
o.data.materials.clear()
mat = bpy.data.materials.get(MAT)
if mat:
    o.data.materials.append(mat)
o.name = o.data.name = NAME
o["base"] = "HUM_F_ARM_Nightsong_A_Body_OLD side drapes"
o["source"] = str(SRC.relative_to(ROOT)).replace("\\", "/")
for c in list(o.users_collection):
    c.objects.unlink(o)
bpy.data.collections[COLL].objects.link(o)
ref = o.copy(); ref.data = o.data.copy(); ref.name = ref.data.name = REFN
ref["note"] = "Larian's Nightsong side drapes exactly as they ship: the baseline. Do not edit."
bpy.data.collections[COLL].objects.link(ref)
ref.hide_render = ref.hide_viewport = True
for x in new:
    if x.name in bpy.data.objects and x is not o:
        bpy.data.objects.remove(x, do_unlink=True)
md = bpy.data.objects.get("GX_Drapes")
if md is not None:
    md.hide_render = md.hide_viewport = True                 # the MD cascades, kept

# --- step 2, the reshape [targets: pack/edges.json, drapes] -------------------------------------------------------------
# (a) shortened: z below Z_KEEP mapped linearly so the lowest point lands at POINT_Z (Larian's reach 15 cm, the ankle)
# (b) widened: each height's strip spread round her side SPREAD times about its middle angle [mine: "as far as it
#     allows": 1.6 keeps it off the front of the thigh and off the seat, angles about -30..+35 deg]
# (c) set out from the leg: each height pushed out along its radius to the pack's outer edge where Larian's is inside it
# The two layers of a side move together, so their gap is kept.
POINT_Z, Z_KEEP = .265, .95
SPREAD = float(dict(a.split("=", 1) for a in ARGS if "=" in a).get("spread", 1.6))
OUTER = {100: .215, 80: .245, 60: .29, 50: .31, 26: .31}     # the pack's outer edge (x, m) by height (cm)
sl0 = [body.matrix_world @ v.co for v in body.data.vertices if abs((body.matrix_world @ v.co).z - 1.0) < .01
       and abs((body.matrix_world @ v.co).x) < .12]
CY0 = (max(q.y for q in sl0) + min(q.y for q in sl0)) / 2
EXACT = "exact" in ARGS     # the user, 2026-12-10: "take what I circle in it's exact position and stitch that to the
#                            mini-skirt": Larian's side drape where it hangs, full length; only (d), the ease over the mini
if "reshape" in ARGS or EXACT:
    from mathutils import Vector
    V = [o.matrix_world @ v.co for v in o.data.vertices]
    k, push = 1.0, np.zeros(1)
    if not EXACT:
        zlo = min(q.z for q in V) - SOLE
        k = (Z_KEEP - POINT_Z) / (Z_KEEP - zlo)
        for q in V:
            zz = q.z - SOLE
            if zz < Z_KEEP:
                q.z = SOLE + Z_KEEP - (Z_KEEP - zz) * k
        A = np.array([math.atan2(q.y - CY0, abs(q.x)) for q in V])
        R = np.array([math.hypot(q.x, q.y - CY0) for q in V])
        Z = np.array([q.z - SOLE for q in V])
        zb = np.round(Z / .02).astype(int)
        mid = {b_: (A[zb == b_].max() + A[zb == b_].min()) / 2 for b_ in set(zb)}
        bins = sorted(mid)
        midz = np.interp(Z, [b_ * .02 for b_ in bins], [mid[b_] for b_ in bins])
        A2 = midz + (A - midz) * SPREAD
        # (b2) turned toward the back clear of the idle hands (user 2026-12-10: "slowly moving them towards the rear so that
        # the hands don't make contact"): the idle hands hang 7-42 deg in front of her side at 80-95 cm (human and elf
        # loops, scratchpad hand_zone.py), where the drape reached 26 deg. The turn starts at the belt (108 cm) and is
        # whole by 97 cm, under the hip plates [BACK mine: front edge to about 4 deg, ~1.5 cm clear of the fingertips]
        BACK = math.radians(float(dict(a.split("=", 1) for a in ARGS if "=" in a).get("back", 22)))
        ramp = np.clip((1.08 - Z) / .11, 0, 1)
        # below the hands it comes forward again, to LOW of the turn by 50 cm: turned whole to the hem, the back of the
        # drape lay over the back of the thigh, and the run's thigh crossed it (290-388 pairs) [LOW mine]
        LOW = float(dict(a.split("=", 1) for a in ARGS if "=" in a).get("low", .35))
        down = np.clip((.78 - Z) / .28, 0, 1)
        down = down * down * (3 - 2 * down)
        A2 = A2 - BACK * ramp * ramp * (3 - 2 * ramp) * (1 - (1 - LOW) * down)
        # the radius each height's outer edge (front view x) needs, smoothed over 6 cm
        X2 = R * np.cos(A2)
        need = {}
        for b_ in bins:
            m = zb == b_
            tgt = float(np.interp(b_ * 2, sorted(OUTER), [OUTER[z] for z in sorted(OUTER)]))
            need[b_] = max(0.0, tgt - X2[m].max())
        kz = np.exp(-.5 * (np.arange(-3, 4) / 1.5) ** 2); kz /= kz.sum()
        nv = np.convolve(np.pad([need[b_] for b_ in bins], 3, mode="edge"), kz, mode="valid")
        push = np.interp(Z, [b_ * .02 for b_ in bins], nv)
        # the push fades in over the top 15 cm below the belt: the held top stays on the belt
        push *= np.clip((1.08 - Z) / .15, 0, 1)
        R2 = R + push
        for i, (q, a2, r2) in enumerate(zip(V, A2, R2)):
            s = 1 if q.x > 0 else -1
            V[i] = Vector((s * r2 * math.cos(a2), CY0 + r2 * math.sin(a2), q.z))
        inv = o.matrix_world.inverted()
        for v, q in zip(o.data.vertices, V):
            v.co = inv @ q
        o.data.update()
    # (d) over the mini skirt and the body: Larian's tops hang from Nightsong's belt, inside our gathered mini (3,140
    # crossings) and partly in the hip (294). Each vertex's need: the outermost of mini and body along its radius,
    # sampled 15 mm above and below, + CLEAR; the push taken as the most in its 2 cm x 4 deg cell, so a side's two
    # layers move together, then spread over 3 cm and faded out below the mini's reach [mine: CLEAR 4 mm]
    from mathutils.bvhtree import BVHTree
    CLEAR = .004
    mini = bpy.data.objects["GX_Mini"]
    dg = bpy.context.evaluated_depsgraph_get()
    TV, TF = [], []
    for ob in (mini, body):
        e = ob.evaluated_get(dg); m_ = e.to_mesh()
        n0 = len(TV)
        TV += [ob.matrix_world @ v.co for v in m_.vertices]
        TF += [tuple(n0 + i for i in p_.vertices) for p_ in m_.polygons]
        e.to_mesh_clear()
    TT = BVHTree.FromPolygons(TV, TF)
    need2 = np.zeros(len(V))
    for i, q in enumerate(V):
        if EXACT or q.z - SOLE > 1.12 or q.z - SOLE < .80:      # EXACT: no ease; tucked under the mini below
            continue
        d = Vector((q.x, q.y - CY0, 0)); Rq = d.length; d.normalize()
        for dz in (-.015, -.0075, 0, .0075, .015):
            o_ = Vector((0, CY0, q.z + dz))
            h = TT.ray_cast(o_ + d * .35, -d, .35)     # from 35 cm: from 70 the A-pose arms were hit (a 56 cm push)
            if h[0] is not None:
                need2[i] = max(need2[i], (h[0] - o_).length + CLEAR - Rq)
    # the push a smooth field of height and angle (per side): every vertex at one (z, angle) moves the same, so folds
    # lying one over another keep their order (a per-vertex or per-cell push crossed them: 1,152 and 240 pairs)
    A3 = np.array([math.degrees(math.atan2(q.y - CY0, abs(q.x))) for q in V])
    Z3 = np.array([q.z - SOLE for q in V]); S3 = np.array([1 if q.x > 0 else 0 for q in V])
    zg = np.arange(.40, 1.14, .01); ag = np.arange(-60, 62, 2.0)
    push2 = np.zeros(len(V))
    for s in (0, 1):
        G = np.zeros((len(zg), len(ag)))
        m = (S3 == s) & (need2 > 0)
        zi = np.clip(np.round((Z3[m] - zg[0]) / .01).astype(int), 0, len(zg) - 1)
        ai = np.clip(np.round((A3[m] - ag[0]) / 2).astype(int), 0, len(ag) - 1)
        for a_, b_, w in zip(zi, ai, need2[m]):
            G[a_, b_] = max(G[a_, b_], w)
        for _ in range(3):                                  # dilate 3 cm / 6 deg, then blur, never below the need
            G = np.maximum.reduce([np.roll(np.roll(G, dz_, 0), da_, 1) for dz_ in (-1, 0, 1) for da_ in (-1, 0, 1)])
        # what is eased out over the mini hangs straight down from there: the most from above, at every height below
        # (tucking back in under the mini's hem crossed the folds there, 166 pairs at z 87-95)
        G = np.maximum.accumulate(G[::-1], axis=0)[::-1]
        G0 = G.copy()
        # blurred 3 cm in height and 12 deg round the side: Larian's tight folds lie a degree or two apart, and a push
        # that changed faster than that across them crossed them (232 pairs)
        for ax, sg in ((0, 3.0), (1, 6.0)):
            kk = np.exp(-.5 * (np.arange(-18, 19) / sg) ** 2); kk /= kk.sum()
            G = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 18, mode="edge"), kk, mode="valid"), ax, G)
        G = np.maximum(G, G0 * .0) + 0
        G = np.maximum(G, np.minimum(G0, G0))            # keep the dilated need as a floor
        mm = S3 == s
        zf = np.clip((Z3[mm] - zg[0]) / .01, 0, len(zg) - 1.001); af = np.clip((A3[mm] - ag[0]) / 2, 0, len(ag) - 1.001)
        z0_, a0_ = zf.astype(int), af.astype(int); fz, fa = zf - z0_, af - a0_
        val = (G[z0_, a0_] * (1 - fz) * (1 - fa) + G[z0_ + 1, a0_] * fz * (1 - fa) +
               G[z0_, a0_ + 1] * (1 - fz) * fa + G[z0_ + 1, a0_ + 1] * fz * fa)
        if EXACT:                                       # Larian's line again just under the mini's hem (86 cm): carried to
            val *= np.clip((Z3[mm] - .88) / .04, 0, 1)  # 70 cm it moved the drape into the idle hands (21 mm; Larian's 9.5)
        else:
            val *= np.clip((Z3[mm] - .70) / .22, 0, 1)    # back to the pack's line from the mini's hem to 70 cm [mine]
        push2[mm] = val
    for i, q in enumerate(V):
        if push2[i] > 0:
            d = Vector((q.x, q.y - CY0, 0)).normalized()
            V[i] = q + d * push2[i]
    inv = o.matrix_world.inverted()
    for v, q in zip(o.data.vertices, V):
        v.co = inv @ q
    o.data.update()
    out(f"eased over the mini and hips: {int((push2 > .0005).sum())} vertices, up to {1000 * push2.max():.0f} mm")
    if not EXACT:
        out(f"reshaped: z below {100 * Z_KEEP:.0f} cm x{k:.3f}, spread x{SPREAD}, push up to {1000 * push.max():.0f} mm")

# --- EXACT: stitched to the mini: everything stays where Larian put it, except what lies inside the mini skirt: that
# part is sewn under it. A point inside the mini's outer surface goes to TUCK inside it; faces wholly inside, above the
# mini's hem, are cut away (hidden). Eased out over the mini instead, the drape stood where the idle hand rests on the
# hip (21 mm into it at 91-95 cm; Larian's drape: 3-9 mm at 83 cm) [TUCK mine]
if EXACT:
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    TUCK = .003
    mini = bpy.data.objects["GX_Mini"]
    dg = bpy.context.evaluated_depsgraph_get()
    e = mini.evaluated_get(dg); m_ = e.to_mesh()
    MT = BVHTree.FromPolygons([mini.matrix_world @ v.co for v in m_.vertices], [tuple(p_.vertices) for p_ in m_.polygons])
    e.to_mesh_clear()
    V = [o.matrix_world @ v.co for v in o.data.vertices]
    inside = np.zeros(len(V), bool)
    moved = 0
    for i, q in enumerate(V):
        if q.z - SOLE < .80:
            continue
        d = Vector((q.x, q.y - CY0, 0)); Rq = d.length; d.normalize()
        o_ = Vector((0, CY0, q.z))
        h = MT.ray_cast(o_ + d * .35, -d, .35)
        if h[0] is not None:
            r_out = (h[0] - o_).length
            if Rq > r_out - TUCK:
                continue
            inside[i] = True
    # what lies inside the mini, but outside it by less than TUCK: nothing; the rest is hidden. Cut whole faces inside.
    bm2 = bmesh.new(); bm2.from_mesh(o.data); bm2.faces.ensure_lookup_table()
    gone = [f for f in bm2.faces if all(inside[v.index] for v in f.verts)]
    bmesh.ops.delete(bm2, geom=gone, context="FACES_ONLY")
    loose = [v for v in bm2.verts if not v.link_faces]
    bmesh.ops.delete(bm2, geom=loose, context="VERTS")
    bm2.to_mesh(o.data); bm2.free(); o.data.update()
    out(f"stitched under the mini: {len(gone)} faces inside it cut away, {int(inside.sum())} points were inside")
# --- measure: each side's edges by height, its layers' gap, its bones -------------------------------------------------
P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
sl = [v for v in body.data.vertices if abs((body.matrix_world @ v.co).z - 1.0) < .01 and abs((body.matrix_world @ v.co).x) < .12]
ys = [(body.matrix_world @ v.co).y for v in sl]
CY = (max(ys) + min(ys)) / 2
L = P[P[:, 0] > 0]
rows = {}
for zc in (108, 100, 90, 80, 70, 60, 50, 40, 30, 20):
    m = np.abs(L[:, 2] - SOLE - zc / 100) < .01
    if not m.any():
        continue
    Q = L[m]
    ang = np.degrees(np.arctan2(Q[:, 1] - CY, Q[:, 0]))
    rows[zc] = dict(x_min=round(100 * Q[:, 0].min(), 1), x_max=round(100 * Q[:, 0].max(), 1),
                    y_front=round(100 * (Q[:, 1].max() - CY), 1), y_back=round(100 * (Q[:, 1].min() - CY), 1),
                    angle_front=round(float(ang.max()), 0), angle_back=round(float(ang.min()), 0))
    out(f"z {zc}: x {rows[zc]['x_min']}..{rows[zc]['x_max']} cm, y {rows[zc]['y_back']}..{rows[zc]['y_front']} cm, "
        f"angles {rows[zc]['angle_back']:.0f}..{rows[zc]['angle_front']:.0f}")
w = defaultdict(float)
gi = {g.index: g.name for g in o.vertex_groups}
for v in o.data.vertices:
    for g in v.groups:
        w[gi[g.group]] += g.weight
out("weights:", {k: round(v / len(o.data.vertices), 3) for k, v in sorted(w.items(), key=lambda kv: -kv[1])})
out(f"lowest {100 * (L[:, 2].min() - SOLE):.1f} cm; {len(o.data.polygons)} faces, "
    f"{sum(len(p.vertices) - 2 for p in o.data.polygons)} triangles")
REPORT.write_text(json.dumps(dict(rows=rows, weights={k: round(v / len(o.data.vertices), 3) for k, v in w.items()},
                                  lowest_cm=round(float(100 * (L[:, 2].min() - SOLE)), 1)), indent=1))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)

# --- crossings with the body and the mini (the save above holds them; checked after) -----------------------------------
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
me = {NAME: ml.world_mesh(o, True), "body": ml.world_mesh(body, True), "GX_Mini": ml.world_mesh(bpy.data.objects["GX_Mini"], True)}
own, pairs = ml.crossings(me)
out(f"crossings: self {own}; with the others {pairs}")
if "where" in ARGS:
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    _V, _F = me[NAME]
    _t = BVHTree.FromPolygons(_V, _F, all_triangles=True); _s = ml.keyed(_V, _F)
    C = [sum((Vector(_V[i]) for i in _F[p_]), Vector()) / 3 for p_, q_ in _t.overlap(_t) if p_ < q_ and not (_s[p_] & _s[q_])]
    if C:
        zz = np.array([100 * (c.z - SOLE) for c in C]); aa = np.array([math.degrees(math.atan2(c.y - CY0, abs(c.x))) for c in C])
        out(f"self: z p5/25/50/75/95 {np.percentile(zz, [5, 25, 50, 75, 95]).round(1)}, angle {np.percentile(aa, [5, 50, 95]).round(0)}")
if "where" in ARGS:
    import bmesh as _bm
    b_ = _bm.new(); b_.from_mesh(o.data); b_.faces.ensure_lookup_table(); b_.verts.ensure_lookup_table()
    isl, lab = {}, 0
    for v in b_.verts:
        if v.index in isl:
            continue
        st = [v]; isl[v.index] = lab
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in isl:
                    isl[y.index] = lab; st.append(y)
        lab += 1
    # world_mesh triangulates: map triangles back through their vertices (same vertex order as the mesh)
    pairs_ = [(p_, q_) for p_, q_ in _t.overlap(_t) if p_ < q_ and not (_s[p_] & _s[q_])]
    same = sum(1 for p_, q_ in pairs_ if isl[_F[p_][0]] == isl[_F[q_][0]])
    out(f"self pairs within one layer: {same}; between a side's two layers: {len(pairs_) - same}")
