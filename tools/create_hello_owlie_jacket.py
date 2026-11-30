"""Hello Owlie stage 3, item 2: the padded jacket, worn open (objects.md rows 18-25).

Objects first (docs/reference-pack-workflow.md, rule 1). A bomber jacket is three padded tubes joined: a body hung
from the shoulders and two sleeves. So:
- the body is the tube of cloth the crop top is (found from the chest's centre outward, closed over the arms' roots,
  drawn taut), but standing PAD off the skin, falling nearly plumb below the bust and the shoulder blades, and
  gathered in at the hem band;
- each sleeve is a tube round the arm (mp_objlib.Limb on the arm alone), PAD off it, fuller at the elbow and
  gathered into the cuff;
- the three are JOINED into one shell (a voxel union, then smoothed), so the armhole is a real join and not two
  surfaces passing through each other;
- then the shell is cut, each cut one plane: a level hem, a leaning plane at the neck, two upright planes for the
  open front, one plane square to each forearm at the wrist;
- and given its thickness inward, so the inside is a real lining.
The collar is the shell's own neck edge carried up (part of the jacket, standing open). Made on their own and put on: the zip (a tape along each front
edge, with a pull), and the large mascot patch on the back (tools/ho_patch.py).
Hem band and cuffs are the shell's own lowest 4 cm and last 6 cm, gathered in; yoke, panels, hearts and the sleeve's
white panel are colour (stage 6).

Readings (pack front-jacket.png, back-jacket.png, left-jacket.png with a 1 cm grid; cm over the sole, 2026-11-29):
hem 118.5, its band 3.8 deep; body 18.5 out at the chest, 16 at the band; front edges 9.5-10.3 out; collar from
about 152 to 160-161, its front corners 14.5 out at 154; sleeve about 11.5 across at the upper arm; cuff 7 long,
ending at the wrist.

Objects (collection HO_Jacket, material HO_Jacket, tags in HO_Region): HO_Jacket (outside 100, lining 101, cut edges
102, collar 103, the collar's lining 106), HO_JacketFur 110, HO_Zip 104 (pull 105), HO_JacketMascot 50 (rim 51).

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/create_hello_owlie_jacket.py -- [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mp_objlib as ob  # noqa: E402
import ho_patch  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/hello-owlie-jacket/review"
report = {}
Z = lambda h_cm: h_cm * CM - H0
ss = ml.smoothstep

PAD, THICK = 14.0, 5.0                                          # mm off the skin; the padded cloth's own thickness [mine]
HEM, BAND, CUFF = 118.5, 3.8, 7.0                               # cm
VARIANT = next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--variant=")), "a")
OPEN_X, OPEN_TOP = (98.0, -36.0) if VARIANT == "a" else (98.0, 40.0)                                  # mm: the front edges at the hem, and how much further out at the neck
# The SOURCE image has the front edges about 10 cm out at the hem and about 7 at the collarbone, closing toward the
# neck (the user, 2026-11-29: "the jacket should pull closer to the neck then roll open like in the source image").
# An earlier pass leaned them OUT 3 cm, from a cut-off sentence read as "more open" and the pack's wide funnel collar.
XE = lambda z: (OPEN_X + OPEN_TOP * (z - Z(HEM)) / (Z(NECK[0]) - Z(HEM))) * MM     # the edge's x at height z
NECK = (155.4, -0.0294) if VARIANT == "a" else (153.6, -0.0294)   #                                         # the neck cut: cm at y 0, cm per mm forward
SLEEVE_MORE = 4.0                                               # mm more room round the arm than round the body: in game the
# arms came through the sleeves a little (1.0.0.1; the user: "not very noticeable")
VOXEL = 5.0                                                     # mm
TARGET_TRIS = 14000

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV, BF = ml.world_mesh(body, triangles=True)
arm_groups = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger"))}
arm_w = [sum(g.weight for g in v.groups if g.group in arm_groups) for v in body.data.vertices]
TORSO = BVHTree.FromPolygons([tuple(v) for v in BV], [f for f in BF if max(arm_w[i] for i in f) < 0.5], all_triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local

# ---- the body tube (as the crop top's: tools/create_hello_owlie_crop_top.py) -------------------------------------
C = Vector((0.0, -0.012, Z(136.0)))
NT, NP = 120, 96
TH = [math.tau * j / NT for j in range(NT)]
PS = np.radians(np.linspace(-80.0, 80.0, NP))
direction = lambda th, ps: Vector((math.sin(th) * math.cos(ps), math.cos(th) * math.cos(ps), math.sin(ps)))
LOWEST = Z(HEM) - 0.05
Rr = np.full((NP, NT), np.nan)
for i, ps in enumerate(PS):
    for j, th in enumerate(TH):
        d = direction(th, ps)
        o, far = C + d * 0.7, 0.7
        for _ in range(5):
            hit = TORSO.ray_cast(o, -d, far)
            if hit[0] is None:
                break
            if hit[1].dot(d) > 0.05 and hit[0].z > LOWEST:
                Rr[i, j] = (hit[0] - C).length
                break
            o = hit[0] - d * 1e-4
            far = (o - C).length
gap = np.isnan(Rr)
fill = Rr.copy()
for _ in range(400):
    if not np.isnan(fill).any():
        break
    nb = [np.roll(fill, 1, 1), np.roll(fill, -1, 1), np.vstack([fill[:1], fill[:-1]]), np.vstack([fill[1:], fill[-1:]])]
    ok = [~np.isnan(n) for n in nb]
    cnt = sum(o.astype(float) for o in ok)
    mean = sum(np.where(o, n, 0.0) for n, o in zip(nb, ok)) / np.maximum(cnt, 1)
    fill = np.where(np.isnan(fill) & (cnt > 0), mean, fill)
for _ in range(150):
    mean = (np.roll(fill, 1, 1) + np.roll(fill, -1, 1) + np.vstack([fill[:1], fill[:-1]]) + np.vstack([fill[1:], fill[-1:]])) / 4
    fill = np.where(gap, mean, fill)
Rr = fill
obst = np.where(gap, 0.0, Rr + PAD * MM)
taut = np.where(gap, Rr + PAD * MM, obst)


def relax(t, rounds, across_only, where=None):
    for _ in range(rounds):
        nb = [np.roll(t, 1, 1), np.roll(t, -1, 1)]
        if not across_only:
            nb += [np.vstack([t[:1], t[:-1]]), np.vstack([t[1:], t[-1:]])]
        new = np.fmax(obst, 0.5 * t + 0.5 * sum(nb) / len(nb))
        t = new if where is None else np.where(where, new, t)
    return t


TT, PP = np.meshgrid(np.array(TH), PS)
side = np.abs(np.sin(TT)) > 0.62
taut = relax(relax(taut, 80, True), 20, False)
taut = relax(taut, 90, False, where=side)
taut = relax(taut, 10, False)
# A padded jacket hangs: below its widest ring (the bust in front, the shoulder blades behind) each column falls nearly
# plumb, tucking in 0.12 per unit of drop [mine], and the hem band gathers the last BAND in by 12 mm.
rho = taut * np.cos(PP)
zz = C.z + taut * np.sin(PP)
for j in range(NT):
    rows = [i for i in range(NP) if Z(HEM - 2) < zz[i, j] < Z(150.0)]
    if not rows:
        continue
    ipk = max(rows, key=lambda i: rho[i, j])
    for i in range(NP):
        if zz[i, j] < zz[ipk, j]:
            want = rho[ipk, j] - 0.12 * (zz[ipk, j] - zz[i, j])
            if want > rho[i, j]:
                taut[i, j] = want / max(math.cos(PS[i]), 1e-3) if abs(PS[i]) < 1.2 else taut[i, j]
# Thick padded cloth does not flow over the bust (the user, 2026-11-29: "the type of material in these jackets will be
# rather thick and shouldn't flow over the bust ... it should rather puff out a bit and not follow the contours of the
# bust so closely"). So each column, from the hem to the shoulder, is drawn TAUT in profile: the straight line over
# its high points (the upper hull of radius against height), and then stands PUFF further out at mid height.
PUFF = 7.0 * MM
rho = taut * np.cos(PP)
zz = C.z + taut * np.sin(PP)
for j in range(NT):
    rows = [i for i in range(NP) if Z(HEM - 1) < zz[i, j] < Z(151.0) and abs(PS[i]) < 1.2]
    if len(rows) < 3:
        continue
    pts_ = sorted((float(zz[i, j]), float(rho[i, j]), i) for i in rows)
    hull_ = []
    for q in pts_:
        while len(hull_) >= 2 and (hull_[-1][0] - hull_[-2][0]) * (q[1] - hull_[-2][1]) - (hull_[-1][1] - hull_[-2][1]) * (q[0] - hull_[-2][0]) >= 0:
            hull_.pop()
        hull_.append(q)
    hz_, hr_ = [q[0] for q in hull_], [q[1] for q in hull_]
    z0_, z1_ = pts_[0][0], pts_[-1][0]
    for z_, r_, i in pts_:
        want = float(np.interp(z_, hz_, hr_)) + PUFF * math.sin(math.pi * (z_ - z0_) / (z1_ - z0_)) ** 0.8
        taut[i, j] = max(taut[i, j], want / math.cos(PS[i]))
taut = relax(taut, 8, False)
zz = C.z + taut * np.sin(PP)
_t = np.clip((zz - Z(HEM + BAND - 0.5)) / (2.0 * CM), 0, 1)
gather = 12.0 * MM * (1 - _t * _t * (3 - 2 * _t)) * (zz > Z(HEM - 6))
taut = np.where(np.abs(PP) < 1.2, taut - gather / np.maximum(np.cos(PP), 0.3), taut)
# A band gathered round the waist is taut all the way round: it does not dip into the hollow of the back. In game the
# first jacket had "an odd dimple at the bottom back of the jacket edge" (the user, 1.0.0.1, 2026-11-29). So from the
# hem up to 6 cm above the band each ring is its own convex outline, fading to the cloth's own shape by 12 cm.
for i in range(NP):
    if abs(PS[i]) > 1.2:
        continue
    zrow = float(np.mean(C.z + taut[i] * math.sin(PS[i])))
    wgt = 1.0 - min(1.0, max(0.0, (zrow - Z(HEM + BAND + 6.0)) / (6.0 * CM)))
    if wgt <= 0 or zrow < Z(HEM - 8.0):
        continue
    rh = taut[i] * math.cos(PS[i])
    hull_ = ob.hull2d([(float(rh[j] * math.sin(TH[j])), float(rh[j] * math.cos(TH[j]))) for j in range(NT)])
    for j in range(NT):
        r_h = ob.ray_hull(hull_, math.atan2(math.cos(TH[j]), math.sin(TH[j])))
        if r_h and r_h > rh[j]:
            taut[i, j] += wgt * (r_h - rh[j]) / math.cos(PS[i])
PTS = [[C + direction(TH[j], PS[i]) * float(taut[i, j]) for j in range(NT)] for i in range(NP)]
blob = ml.Part()
for i in range(NP - 1):
    for j in range(NT):
        k = (j + 1) % NT
        ob.quad(blob, [PTS[i][j], PTS[i][k], PTS[i + 1][k], PTS[i + 1][j]], PTS[i][j] - C, 100)
for row, sgn in ((PTS[0], -1), (PTS[-1], 1)):                   # closed at both poles: the cuts take these away
    pole = sum(row, Vector()) / NT
    for j in range(NT):
        ob.quad(blob, [pole, row[j], row[(j + 1) % NT]], Vector((0, 0, sgn)), 100)

# The tube closes to a point under the chest's centre, above the hem at the middle; so the band's own ring is carried
# straight down past the hem as a second closed piece, and the union joins them.
ZB = Z(HEM + 1.0)
band_ring = []
for j in range(NT):
    col = [PTS[i][j] for i in range(NP)]
    ks = [i for i in range(NP - 1) if col[i].z <= ZB < col[i + 1].z]
    if ks:
        k = max(ks, key=lambda i: math.hypot(col[i].x, col[i].y - C.y))
        band_ring.append(col[k].lerp(col[k + 1], (ZB - col[k].z) / (col[k + 1].z - col[k].z)))
    else:                                                         # the column never comes down to the band: its lowest wide point, set level
        q = min((c for c in col if math.hypot(c.x, c.y - C.y) > 0.06), key=lambda c: c.z)
        band_ring.append(Vector((q.x, q.y, ZB)))
# The band's ring is taut too: its convex outline. Some columns at the middle of the back never come down to the band
# (the tube closes above it there) and gave a point too far in: the dimple in the back hem seen in game (1.0.0.1).
_hull = ob.hull2d([(q.x, q.y - C.y) for q in band_ring])
_ring = []
for q in band_ring:
    ang_ = math.atan2(q.y - C.y, q.x)
    r_ = ob.ray_hull(_hull, ang_) or math.hypot(q.x, q.y - C.y)
    _ring.append(Vector((r_ * math.cos(ang_), C.y + r_ * math.sin(ang_), q.z)))
for _ in range(3):
    _ring = [(_ring[j - 1] + _ring[j] * 2 + _ring[(j + 1) % NT]) / 4 for j in range(NT)]
band_ring = _ring
low_ring = [Vector((q.x, q.y, Z(HEM - 6.0))) for q in band_ring]
up_ring = [Vector((q.x * 0.9, C.y + (q.y - C.y) * 0.9, Z(HEM + 6.0))) for q in band_ring]
for ra, rb in ((low_ring, band_ring), (band_ring, up_ring)):
    for j in range(NT):
        k = (j + 1) % NT
        ob.quad(blob, [ra[j], ra[k], rb[k], rb[j]], (ra[j] - C) * Vector((1, 1, 0)), 100)
for ring, sgn in ((low_ring, -1), (up_ring, 1)):
    pole = sum(ring, Vector()) / NT
    for j in range(NT):
        ob.quad(blob, [pole, ring[j], ring[(j + 1) % NT]], Vector((0, 0, sgn)), 100)

# ---- the sleeves: a padded tube round each arm --------------------------------------------------------------------
ARMV = BVHTree.FromPolygons([tuple(v) for v in BV], [f for f in BF if min(arm_w[i] for i in f) > 0.5], all_triangles=True)
wrist_cut = {}
for sgn, n in ((1, "_L"), (-1, "_R")):
    sh, el, wr = J("Shoulder" + n), J("Elbow" + n), J("Wrist" + n)
    limb = ob.Limb(ARMV, [sh, el, wr])
    s_el, s_wr = limb.s_at_z(el.z), limb.s_at_z(wr.z)
    s_end = s_wr - 0.005                                         # the cuff ends just above the wrist joint
    NS, NPH = 56, 40
    HEAD = 0.05                                                   # the sleeve's first true ring, 5 cm down the arm
    ring_pts = []
    o0, a0 = limb.frame(HEAD)[:2]
    head = [limb.point(HEAD, math.tau * b / NPH) for b in range(NPH)]
    for back in (0.10, 0.05):                                    # the same ring carried back along the arm, into the body
        ring_pts.append([p + d * ((PAD + SLEEVE_MORE) * MM) - a0 * back for p, d in head])
    for a in range(NS + 1):
        s = HEAD + (s_end + 0.02 - HEAD) * a / NS
        cuff = ss(s_end - CUFF * CM - 0.01, s_end - CUFF * CM + 0.012, s)        # 1 on the cuff
        puff = 8.0 * MM * math.sin(math.pi * min(1.0, s / (s_end - CUFF * CM))) ** 0.7   # fuller between shoulder and cuff
        pad = ((PAD + SLEEVE_MORE) * MM + puff) * (1 - cuff) + 6.0 * MM * cuff
        row = []
        for b in range(NPH):
            phi = math.tau * b / NPH
            try:
                p, d = limb.point(min(s, limb.length - 1e-4), phi)
            except Exception:
                p, d = limb.point(s_end, phi)
            row.append(p + d * pad)
        ring_pts.append(row)
    for a in range(len(ring_pts) - 1):
        for b in range(NPH):
            k = (b + 1) % NPH
            c0 = sum(ring_pts[a], Vector()) / NPH
            ob.quad(blob, [ring_pts[a][b], ring_pts[a][k], ring_pts[a + 1][k], ring_pts[a + 1][b]], ring_pts[a][b] - c0, 100)
    for row, want in ((ring_pts[0], sh - el), (ring_pts[-1], wr - el)):
        c0 = sum(row, Vector()) / NPH
        for b in range(NPH):
            ob.quad(blob, [c0, row[b], row[(b + 1) % NPH]], want, 100)
    o_end, a_end = limb.frame(s_end)[:2]
    wrist_cut[sgn] = (o_end, a_end)
ob.weld(blob)
obj, _n = ml.make_object("HO_JacketBlob", blob, "HO_Jacket", "HO_Jacket", tag_attr="HO_Region")

# ---- one shell: joined, smoothed, cut --------------------------------------------------------------------------------
bpy.context.view_layer.objects.active = obj
for o_ in bpy.context.selected_objects:
    o_.select_set(False)
obj.select_set(True)
obj.data.remesh_voxel_size = VOXEL * MM
obj.data.use_remesh_fix_poles = True
bpy.ops.object.voxel_remesh()
bm = bmesh.new()
bm.from_mesh(obj.data)
for _ in range(8):
    bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)


def cut(co, no, also=None):
    """Remove what lies on the side `no` points to, across the plane through co."""
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no, clear_outer=True, clear_inner=False)


cut(Vector((0, 0, Z(HEM))), Vector((0, 0, -1)))
nrm_neck = Vector((0, -NECK[1] * CM / MM, 1.0)).normalized()     # the plane z = a + b y: its upward normal
cut(Vector((0, 0, Z(NECK[0]))), nrm_neck)
for sgn in (1, -1):
    o_end, a_end = wrist_cut[sgn]
    cut(o_end, a_end)
# the open front: each edge is one plane, leaning out toward the neck; the cloth between them in front of the body goes
_dz = Z(NECK[0]) - Z(HEM)
for sgn in (1, -1):
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=Vector((sgn * OPEN_X * MM, 0, Z(HEM))),
                           plane_no=Vector((_dz, 0, -sgn * OPEN_TOP * MM)).normalized())
# "in front of the body": in front of the chest's middle low down, and of the neck's middle at the neck, so the
# opening carries on up the front of the neck and the collar is open in front
_nk0 = [v for v in BV if v.z > max(q.z for q in BV) - 0.012 and abs(v.x) < 0.09]
NECK_Y = (max(v.y for v in _nk0) + min(v.y for v in _nk0)) / 2
y_front = lambda z: C.y + 0.01 + (NECK_Y - C.y - 0.01) * min(1.0, max(0.0, (z - Z(149.0)) / (Z(156.0) - Z(149.0))))
gone = [f for f in bm.faces if abs(f.calc_center_median().x) < XE(f.calc_center_median().z) and f.calc_center_median().y > y_front(f.calc_center_median().z)]
bmesh.ops.delete(bm, geom=gone, context="FACES")
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context="VERTS")
# keep the one big piece (the cuts can leave crumbs)
seen, parts = set(), []
for f in bm.faces:
    if f in seen:
        continue
    stack, comp = [f], []
    seen.add(f)
    while stack:
        g = stack.pop()
        comp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h not in seen:
                    seen.add(h)
                    stack.append(h)
    parts.append(comp)
parts.sort(key=len, reverse=True)
for comp in parts[1:]:
    bmesh.ops.delete(bm, geom=comp, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
report["crumbs_removed"] = len(parts) - 1
bmesh.ops.triangulate(bm, faces=bm.faces[:])
bm.to_mesh(obj.data)
bm.free()
n0 = len(obj.data.polygons)
dec = obj.modifiers.new("dec", "DECIMATE")
dec.ratio = min(1.0, TARGET_TRIS / n0)
bpy.ops.object.modifier_apply(modifier=dec.name)
report["shell_tris"] = dict(after_cuts=n0, after_thinning=len(obj.data.polygons))

# ---- its thickness: the lining THICK inside, the cut edges closed ----------------------------------------------------
me = obj.data
me.calc_loop_triangles() if hasattr(me, "calc_loop_triangles") else None
V = [obj.matrix_world @ v.co for v in me.vertices]
Nn = [v.normal.copy() for v in me.vertices]
cen = Vector((0, C.y, 0))
shell = ml.Part()
shell.verts = [v.copy() for v in V]
faces = [tuple(p.vertices) for p in me.polygons]
# outward: away from the body's surface under it
flip = sum(1 for f in faces[:400] if ml.newell(V, f).dot(sum((V[i] for i in f), Vector()) / 3 - SKIN.find_nearest(sum((V[i] for i in f), Vector()) / 3)[0]) < 0) > 200
if flip:
    faces = [f[::-1] for f in faces]
    Nn = [-n for n in Nn]
# ---- the collar: the jacket's own cloth carried up from the neck cut ---------------------------------------------------
# The user, 2026-11-29: "the problem is that you're making it a separate thing when in reality is integrated into the
# jacket itself, as the collar splays open. Can you make the collar a part of the jacket and structure as the
# reference image?" So the shell's own neck edge is carried up, row by row, to the collar's top edge; the lining, the
# thickness and the front edges then run through it as through the rest. Worn open it stands away from the neck: its
# top edge is an oval 20 cm across (the base at the shoulders is wider, so the sides lean in toward the neck), 161 cm
# high behind... (superseded: see the SOURCE reading below: it stands close to the neck and its top rolls open.)
# The collar's top edge hugs the neck: an oval COL_OFF outside the neck's own outline at 160 cm, read from the body.
_ztop = max(v.z for v in BV)                                    # the workbench body ends at the neck
_nk = [v for v in BV if v.z > _ztop - 0.012 and abs(v.x) < 0.09]
report["neck_top_cm"] = round((_ztop + H0) / CM, 1)
COL_OFF, COL_Z, COL_DROP, COL_ROWS, COL_END, COL_ROLL, COL_FLARE = 15.0, 162.0, 1.5, 12, 0.30, 3.0, (5.0, 16.0)
COL_AX = max(abs(v.x) for v in _nk) / MM + COL_OFF
COL_YC = (max(v.y for v in _nk) + min(v.y for v in _nk)) / 2 / MM
COL_AY = (max(v.y for v in _nk) - min(v.y for v in _nk)) / 2 / MM + COL_OFF
COL_AY = max(COL_AY, 0.95 * COL_AX)                             # the body's top slice is slanted and reads the neck too thin
plane_h = lambda q: (q.z + H0) / CM - (NECK[0] + NECK[1] * q.y / MM)   # cm above the neck plane
_th = np.radians(np.linspace(128.0, -128.0, 241))               # the top oval, from her left front round the back
_top = [Vector((COL_AX * MM * math.sin(t_), COL_YC * MM - COL_AY * MM * math.cos(t_), Z(COL_Z - COL_DROP * (1 - math.cos(t_))))) for t_ in _th]
_tcum = np.concatenate([[0.0], np.cumsum([(a_ - b_).length for a_, b_ in zip(_top[1:], _top[:-1])])])


def top_at(u):
    d_ = u * _tcum[-1]
    k_ = min(int(np.searchsorted(_tcum, d_, side="right") - 1), len(_top) - 2)
    return _top[k_].lerp(_top[k_ + 1], (d_ - _tcum[k_]) / (_tcum[k_ + 1] - _tcum[k_]))


_use = {}
for f in faces:
    for a_, b_ in zip(f, f[1:] + f[:1]):
        _use[(a_, b_)] = 1
# the neck edge: the run of the shell's boundary that lies on the neck cut, walked along the boundary itself (thinning
# moves edge points a little off the plane, so the test is loose and the order comes from the edge, not from angles)
_adj = {}
for (a_, b_) in _use:
    if (b_, a_) not in _use:
        _adj.setdefault(a_, []).append(b_)
        _adj.setdefault(b_, []).append(a_)
near = lambda v: abs(plane_h(V[v])) < 0.35 and V[v].z > Z(NECK[0] - 6.0)
_cands = [v for v in _adj if near(v) and any(not near(n_) for n_ in _adj[v])]
_start = max(_cands, key=lambda v: V[v].x)                          # her left front end
chain, prev = [_start], None
while True:
    nxt = [v for v in _adj[chain[-1]] if v != prev and near(v) and v not in chain[-3:]]
    if not nxt:
        break
    prev = chain[-1]
    chain.append(nxt[0])
if "--debug-collar" in ARGS:
    nb_ = [v for v in _adj if near(v)]
    print("OUT near", len(nb_), "cands", [( [round(c * 100, 1) for c in V[v]], round(plane_h(V[v]), 2)) for v in _cands], "chain", len(chain))
    print("OUT near pts", sorted(([round(c * 100, 1) for c in V[v]] + [round(plane_h(V[v]), 2)]) for v in nb_)[::4])
    print("OUT stop at", [round(c * 100, 1) for c in V[chain[-1]]], [([round(c * 100, 1) for c in V[n_]], round(plane_h(V[n_]), 2)) for n_ in _adj[chain[-1]]])
cumc = np.concatenate([[0.0], np.cumsum([(V[a_] - V[b_]).length for a_, b_ in zip(chain[1:], chain[:-1])])])
col_ids = []
COL_H = 60.0                                                      # mm [source: a stand collar about 6 cm; mine]
# The collar opened and laid out (the user, 2026-11-29: "now it needs to open up and lie out further ... without
# modifying the structure (as in making any longer or shorter -- just open up the neck area more and have those pieces
# lie flat)"). Each strip of the collar, from the neck edge to its top, keeps its length COL_H and is laid along a
# path in its own upright plane: a short stand, a turn outward of radius COL_TURN, then straight on. At the back it
# stands and rolls over; toward the front ends it turns right over and lies flat on the jacket, lining up. A point
# that would sink into the jacket is lifted to COL_GAP over it.
COL_ROWS = 9
# A first pass turned it on a 7 mm radius through 100 to 176 degrees; the user: "could you lessen the amount of curl? it's
# needs to lay open more naturally instead of looking like it's tightly curled up". So the turn is a wide, soft one.
COL_STAND, COL_BETA, COL_TURN, COL_GAP = (20.0, 3.0), (72.0, 112.0), 22.0, 2.0
# Then, with the fur trim on it (the user, 1.0.0.5, 2026-11-29): "Could we possible bring in the collar to the point where
# it's resting on the shoulders?" So it turns right over and lies down, all round, and rests on its own fur: toward its
# edge and its two front ends it stays the fur's radius and 2 mm above the jacket under it. [numbers mine]
COL_STAND, COL_BETA, COL_TURN = (12.0, 3.0), (150.0, 168.0), 13.0
FUR_REST = float(next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--fur-r=")), 21.0)) + 3.0
if VARIANT == "b":
    # Variant B, after the user's reference model (reference/game/hello-owlie/gen3d, 2026-11-29: "a jacket as that
    # separate item that includes the collar so we have a better feel for how it splays open"): there the front edges
    # run from 6.5 cm out at the hem to 16 cm at the collar's top (its zips, scaled to our body), and the collar is the
    # fronts' own upper end standing up and leaning out, not turned over. Never saved: for comparison.
    COL_STAND, COL_BETA, COL_TURN = (6.0, 6.0), (16.0, 32.0), 40.0
    assert not SAVE, "variant b is for looking at"     # mm back / front ends; deg; mm; mm [mine]
up_c = Vector((0, -NECK[1] * CM / MM, 1.0)).normalized()
axis_xy = Vector((0.0, COL_YC * MM, 0.0))
_v0 = [tuple(v) for v in V]
SHELL0 = BVHTree.FromPolygons(_v0, [tuple(f) for f in faces], all_triangles=True)        # the jacket before its collar
lifted = 0
tapers = []
COL_NARROW, COL_TIP = 0.26, 0.42                                  # the share of the neck edge over which it narrows; its width at the tip [mine]
for k, vi in enumerate(chain):
    B = V[vi]
    u = cumc[k] / cumc[-1]
    e = min(min(u, 1 - u) / COL_END, 1.0)
    e = e * e * (3 - 2 * e)                                       # 0 at a front end, 1 round the back
    # The collar narrows toward each front end, down to COL_TIP of its width, so its fur-trimmed edge sweeps down to the
    # neckline and there is no cut-off end to see (the user, 1.0.0.5: the ends "look cut-off"). A roll run round the
    # end's square corner crossed itself 842 times; a collar with no corner needs none.
    e_w = min(min(u, 1 - u) / COL_NARROW, 1.0)
    taper = COL_TIP + (1 - COL_TIP) * e_w * e_w * (3 - 2 * e_w)
    tapers.append(taper)
    stand = (COL_STAND[1] + (COL_STAND[0] - COL_STAND[1]) * e) * MM * taper
    beta = math.radians(COL_BETA[1] + (COL_BETA[0] - COL_BETA[1]) * e)
    R = max(COL_TURN * taper, THICK + 2.5) * MM                  # never a tighter turn than the cloth's own thickness allows
    rad = (B - axis_xy) * Vector((1, 1, 0))
    r_base = rad.length
    dirn = rad.normalized()
    th_ = math.atan2(dirn.x, -dirn.y)
    r_neck = (COL_AX * COL_AY) / math.hypot(COL_AY * math.sin(th_), COL_AX * math.cos(th_)) * MM   # the oval COL_OFF outside the neck
    pull_in = max(0.0, r_base - r_neck) * e * (1.0 if VARIANT == "a" else 0.55)   # round the back it first pulls in close to the neck
    ids = [vi]
    for r in range(1, COL_ROWS + 1):
        l_ = COL_H * MM * taper * r / COL_ROWS                    # length along the strip from the neck edge
        if l_ <= stand:
            up_, out_, phi = l_, 0.0, 0.0
        else:
            phi = min((l_ - stand) / R, beta)
            rest = max(0.0, l_ - stand - R * beta)
            up_ = stand + R * math.sin(phi) + rest * math.cos(beta)
            out_ = R * (1 - math.cos(phi)) + rest * math.sin(beta)
        t_in = min(1.0, l_ / max(stand, 1e-6))
        q = B + up_c * up_ + dirn * (out_ - pull_in * t_in * t_in * (3 - 2 * t_in))
        n_ = (dirn * math.cos(phi) - up_c * math.sin(phi)).normalized()      # the strip's outer face, turned with it
        if phi > math.radians(60.0):                               # laid over: never nearer the jacket under it than its gap
            t_edge = max(0.0, (l_ / (COL_H * MM * taper) - 0.35) / 0.65)   # toward the collar's edge ...
            d_end = min(u, 1 - u) * float(cumc[-1])                    # ... and toward its two front ends: room for the fur
            w_ = t_edge * t_edge * (3 - 2 * t_edge)
            need_ = (COL_GAP + ((FUR_REST - 2.0) * taper ** 0.8 + 2.0 - COL_GAP) * w_) * MM   # the fur thins with the collar
            hit = SHELL0.find_nearest(q)
            if hit[0] is not None and (q - hit[0]).length < 0.07:
                o_ = hit[1] if hit[1].dot((hit[0] - axis_xy) * Vector((1, 1, 0)) + Vector((0, 0, 0.03))) > 0 else -hit[1]
                g_ = (q - hit[0]).dot(o_)
                if g_ < need_:
                    q = q + o_ * (need_ - g_)
                    lifted += 1
        ids.append(len(V))
        V.append(q)
        Nn.append(n_)
    col_ids.append(ids)
report["collar_points_lifted_onto_the_jacket"] = lifted
collar_faces = set()
for k in range(len(col_ids) - 1):
    for r in range(COL_ROWS):
        quad_ = (col_ids[k][r], col_ids[k + 1][r], col_ids[k + 1][r + 1], col_ids[k][r + 1])
        for tri in ((quad_[0], quad_[1], quad_[2]), (quad_[0], quad_[2], quad_[3])):
            pa, pb, pc = (V[i] for i in tri)
            if (pb - pa).cross(pc - pa).dot(Nn[tri[0]] + Nn[tri[1]] + Nn[tri[2]]) < 0:
                tri = tri[::-1]
            collar_faces.add(len(faces))
            faces.append(tri)
shell.verts = [v.copy() for v in V]
if "--debug-collar" in ARGS:
    for k in range(0, len(chain), 3):
        B, Tp = V[col_ids[k][0]], V[col_ids[k][-1]]
        print("OUT col", k, round(cumc[k] / cumc[-1], 2), [round(c * 100, 1) for c in B], [round(c * 100, 1) for c in Tp], [round(c, 2) for c in Nn[col_ids[k][-1]]])
report["collar"] = dict(neck_edge_mm=round(float(cumc[-1]) / MM, 1), columns=len(chain), height_mm=COL_H, oval_cm=[round(COL_AX / 5, 1), round(COL_AY / 5, 1)])

_sv, _sf = [tuple(v) for v in BV], [tuple(f) for f in BF]
for _n in ("HO_CropTop",):                                        # worn over the top: clear of it as of the skin
    if _n in bpy.data.objects:
        _v, _f = ml.world_mesh(bpy.data.objects[_n], triangles=True)
        _k = len(_sv)
        _sv += [tuple(q) for q in _v]
        _sf += [tuple(i + _k for i in t) for t in _f]
UNDER = BVHTree.FromPolygons(_sv, _sf, all_triangles=True)


def room_over(p_):
    """How far p_ is outside whatever is under the jacket (mm); negative inside."""
    hit = UNDER.find_nearest(p_)
    d_ = (p_ - hit[0]).length / MM
    return d_ if (p_ - hit[0]).dot(hit[1]) >= 0 or (p_ - SKIN.find_nearest(p_)[0]).dot(SKIN.find_nearest(p_)[1]) > 0 and hit[2] >= len(BF) else -d_


nbr = [set() for _ in V]
for f in faces:
    for a, b in zip(f, f[1:] + f[:1]):
        nbr[a].add(b)
        nbr[b].add(a)
for _ in range(12):                                               # a thinned mesh's normals are noisy: even them out
    Nn = [(Nn[i] * 2 + sum((Nn[k] for k in nbr[i]), Vector())).normalized() for i in range(len(V))]
# along a front edge the thickness runs in the edge's own plane, so the closing strip is flat and the lining can't fold over it
for i, p_ in enumerate(V):
    if p_.y > C.y and abs(abs(p_.x) - XE(p_.z)) < 0.0004 and Z(HEM) - 0.001 < p_.z < Z(NECK[0]) + 0.02:
        pn = Vector((Z(NECK[0]) - Z(HEM), 0, -math.copysign(OPEN_TOP * MM, p_.x))).normalized()
        n_ = Nn[i] - pn * Nn[i].dot(pn)
        if n_.length > 0.2:
            Nn[i] = n_.normalized()
NEED = 4.0 + 2.5                                                  # mm: the outside never nearer what is under it than this
lift = [0.0] * len(V)
for i, p in enumerate(V):
    r = room_over(p)
    if r < NEED:
        lift[i] = NEED - r
for _ in range(3):
    lift = [max(lift[i], (lift[i] * 2 + sum(lift[k] for k in nbr[i])) / (2 + len(nbr[i]))) for i in range(len(V))]
V = [p + Nn[i] * (lift[i] * MM) for i, p in enumerate(V)]
shell.verts = [v.copy() for v in V]
report["shell_let_out_mm"] = round(max(lift), 1)
room = [room_over(p) for p in V]
thick = [max(0.8, min(THICK, r - 3.0)) for r in room]             # the lining never nearer what is under it than 3 mm
for _ in range(4):
    thick = [(thick[i] * 2 + sum(thick[k] for k in nbr[i])) / (2 + len(nbr[i])) for i in range(len(V))]
worst = int(np.argmin(room))
report["outside_nearest_skin"] = dict(mm=round(room[worst], 1), at_cm=[round(V[worst].x / CM, 1), round(V[worst].y / CM, 1), round((V[worst].z + H0) / CM, 1)])
inner_id = {}
for i, (p, n) in enumerate(zip(V, Nn)):
    q = p - n * (thick[i] * MM)
    inner_id[i] = len(shell.verts)
    shell.verts.append(q)
count = {}
for fi_, f in enumerate(faces):
    shell.faces.append(f)
    shell.tags.append(103 if fi_ in collar_faces else 100)
    shell.faces.append(tuple(inner_id[i] for i in f[::-1]))
    shell.tags.append(106 if fi_ in collar_faces else 101)        # the collar's lining apart: turned down, it lies over the body's in the layout
    for a, b in zip(f, f[1:] + f[:1]):
        count[(a, b)] = 1
edge_v = set()
for (a, b) in list(count):
    if (b, a) not in count:                                       # a cut edge: closed with a strip
        shell.faces.append((b, a, inner_id[a], inner_id[b]))
        shell.tags.append(102)
        edge_v |= {a, b}
bpy.data.objects.remove(obj, do_unlink=True)
made, tris = {}, {}


def finish(name, part, sharp=None, sharp_tags=()):
    ob.weld(part)
    ml.tidy(part)
    o_, n = ml.make_object(name, part, "HO_Jacket", "HO_Jacket", tag_attr="HO_Region", sharp_angle=sharp, sharp_tags=sharp_tags)
    made[name], tris[name] = part, n
    return o_


finish("HO_Jacket", shell, sharp_tags=((100, 102), (101, 102), (103, 102), (106, 102)))
# ---- a fur trim along the collar's top edge, matching the boots' cuffs ------------------------------------------------
# Not in the source (the user, 2026-11-29: "I do wonder if we can deviate from the original and give the collar a fur
# cuff matching the boots? That'll give the collar some thickness. Not a cuff as large as the boots of course but
# similar in style"). A roll of fur FUR_R in radius wrapped over the collar's top edge: its section is a C, open
# where the collar's cloth passes into it, so nothing crosses. The boots' cuff is about 29 mm thick; this is 42 (the user's pick).
FUR_R, FUR_SEG = float(next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--fur-r=")), 21.0)), 12   # the user picked D of four, 42 mm across (2026-11-29)
# The roll follows the collar's edge from one front tip to the other, thinning with the collar and closing to nothing
# at each tip.
_jv_now = [tuple(v) for v in shell.verts]
JACKET_NOW = BVHTree.FromPolygons(_jv_now, shell.faces)
fur_rows = []
_furred = [k_ for k_ in range(len(col_ids)) if tapers[k_] > 0.55]      # the roll stops short of the narrow tips
for n_, k_ in enumerate(_furred):
    ids = col_ids[k_]
    o2, o1, oT = (shell.verts[ids[r]] for r in (-3, -2, -1))            # the collar's outside, two rows down, one down, the edge
    i2, i1, iT = (shell.verts[inner_id[ids[r]]] for r in (-3, -2, -1))  # and its lining at the same places
    n2, n1, nT = (Nn[ids[r]] for r in (-3, -2, -1))
    e_up = (oT - o1).normalized()
    mid = (oT + iT) / 2
    thin = tapers[k_] ** 0.8 * min(1.0, (min(n_, len(_furred) - 1 - n_) + 1.5) / 6.0)
    R = FUR_R * MM * thin
    row = [o2 + n2 * (0.9 * MM), o2.lerp(o1, 0.5) + n1 * (0.45 * R), o1 + n1 * (0.80 * R), oT + nT * (0.95 * R) + e_up * (0.25 * R),
           mid + nT * (0.55 * R) + e_up * (0.85 * R), mid + e_up * R, mid - nT * (0.55 * R) + e_up * (0.85 * R),
           iT - nT * (0.95 * R) + e_up * (0.25 * R), i1 - n1 * (0.80 * R), i2.lerp(i1, 0.5) - n1 * (0.45 * R), i2 - n2 * (0.9 * MM)]
    fur_rows.append((row, mid - e_up * (0.4 * R)))
    fur_thin = globals().setdefault("fur_thin", [])
    fur_thin.append(thin)
for _ in range(4):                                                # even the roll along the edge
    sm_ = []
    for k, (row, c_) in enumerate(fur_rows):
        a_, b_ = fur_rows[max(k - 1, 0)][0], fur_rows[min(k + 1, len(fur_rows) - 1)][0]
        sm_.append(([row[i] if i in (0, len(row) - 1) else (row[i] * 2 + a_[i] + b_[i]) / 4 for i in range(len(row))], c_))   # its two feet stay on the cloth
    fur_rows = sm_
jfur = ml.Part()
for k in range(len(fur_rows) - 1):
    (ra, ca), (rb, cb) = fur_rows[k], fur_rows[k + 1]
    for i in range(len(ra) - 1):
        ob.quad(jfur, [ra[i], rb[i], rb[i + 1], ra[i + 1]], (ra[i] + ra[i + 1]) / 2 - ca, 110)
# its fibres: two see-through shells (as the boots' cuffs). A shell face that would cut the roll, the jacket or another
# shell face is left out (where the roll bends tightly round the side of the neck, and where it rests on the jacket).
_core = BVHTree.FromPolygons([tuple(v) for v in jfur.verts], jfur.faces)
kept_quads = []
for off, tag_ in ((3.0, 111), (6.0, 112)):
    for k in range(4, len(fur_rows) - 5):
        (ra, ca), (rb, cb) = fur_rows[k], fur_rows[k + 1]
        if min(fur_thin[k], fur_thin[k + 1]) < 0.85:                 # fibres only on the full roll, not where it thins
            continue
        for i in range(1, len(ra) - 2):
            qa = [ra[i] + (ra[i] - ca).normalized() * (off * MM), rb[i] + (rb[i] - cb).normalized() * (off * MM),
                  rb[i + 1] + (rb[i + 1] - cb).normalized() * (off * MM), ra[i + 1] + (ra[i + 1] - ca).normalized() * (off * MM)]
            if any((lambda h_: h_[0] is not None and h_[3] < 0.004)(SHELL0.find_nearest(q_)) for q_ in qa):
                continue
            one = BVHTree.FromPolygons([tuple(q_) for q_ in qa], [(0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)])   # either way it may be split
            if one.overlap(_core) or one.overlap(JACKET_NOW):
                continue
            kept_quads.append((qa, (ra[i] + ra[i + 1]) / 2 - ca, tag_, (k, i, off)))
# shell against shell: drop the later of any two that cut each other and are not neighbours
_sv, _sfc = [], []
for qa, _w, _t, _id in kept_quads:
    _sfc.append(tuple(range(len(_sv), len(_sv) + 4)))
    _sv += [tuple(q_) for q_ in qa]
_st = BVHTree.FromPolygons(_sv, _sfc) if _sfc else None
bad_ = set()
if _st:
    for a_, b_ in _st.overlap(_st):
        if a_ >= b_:
            continue
        (ka, ia, oa), (kb, ib, ob_) = kept_quads[a_][3], kept_quads[b_][3]
        if oa == ob_ and abs(ka - kb) <= 1 and abs(ia - ib) <= 1:
            continue                                              # neighbours share an edge
        bad_.add(b_)
for n_, (qa, want_, tag_, _id) in enumerate(kept_quads):
    if n_ not in bad_:
        ob.quad(jfur, qa, want_, tag_)
report["collar_fur_shell_faces"] = dict(kept=len(kept_quads) - len(bad_), left_out_for_each_other=len(bad_))
finish("HO_JacketFur", jfur)
report["collar_fur"] = dict(radius_mm=FUR_R, length_mm=round(sum((fur_rows[k + 1][1] - fur_rows[k][1]).length for k in range(len(fur_rows) - 1)) / MM, 1))

JV, JF = ml.world_mesh(bpy.data.objects["HO_Jacket"], True)
me = bpy.data.objects["HO_Jacket"].data
jt = [a.value for a in me.attributes["HO_Region"].data]
me.calc_loop_triangles()
OUTER = BVHTree.FromPolygons([tuple(v) for v in JV], [tuple(t.vertices) for t in me.loop_triangles if jt[t.polygon_index] == 100], all_triangles=True)   # not the collar

# ---- the mascot on the back ---------------------------------------------------------------------------------------
ART = ROOT / "projects/hello-owlie/art/mascot/owlie-full.png"
M_W, M_Z, M_T = 113.0, 136.0, 1.8                               # [pack: 14.5 wide, 15 tall; ours is narrower: 11.3 x 15.0, mine]
mascot, m_h, m_box = ho_patch.patch(ART, OUTER, Vector((0.0, 0.0, Z(M_Z))), Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)),
                                     M_W, M_T, cell_mm=4.0)
report["mascot_patch"] = dict(art=ART.relative_to(ROOT).as_posix(), centre_cm=[0.0, M_Z], width_mm=M_W, height_mm=round(m_h, 1),
                              proud_mm=M_T, art_crop_px=list(m_box), on="back")
finish("HO_JacketMascot", mascot, sharp=50)

# ---- the zip: a tape along each front edge with its teeth, and a pull at her left hem -------------------------------
TAPE_W, TAPE_T, TOOTH = 9.0, 1.4, 4.5                           # mm
zipp = ml.Part()
for sgn in (1, -1):
    zs = np.arange(Z(HEM) + 0.004, Z(NECK[0]) - 0.062, 0.004)      # up to where the turned collar lies over the edge
    rows_t, rows_b, kept = [], [], []
    for z in zs:
        row_t, row_b, ok_ = [], [], True
        for k in range(3):
            x = sgn * (XE(z) + (0.6 + TAPE_W * k / 2) * MM)
            hit = OUTER.ray_cast(Vector((x, 0.6, z)), Vector((0, -1, 0)), 1.0)
            if hit[0] is None or hit[1].y < 0.2:
                ok_ = False
                break
            row_t.append(hit[0] + hit[1] * ((TAPE_T + 1.5) * MM))
            row_b.append(hit[0] + hit[1] * (1.5 * MM))
        if ok_:
            rows_t.append(row_t)
            rows_b.append(row_b)
            kept.append(z)
    zipp.extend(ob.slab(rows_t, rows_b, 104, 104))
    # the teeth: a small block every TOOTH along the tape's edge, standing in the opening just clear of the cloth's edge
    edge_line = [row[0] for row in rows_t]
    nrm_line = [(t_[0] - b_[0]).normalized() for t_, b_ in zip(rows_t, rows_b)]
    cumz = np.concatenate([[0.0], np.cumsum([(a2 - b2).length for a2, b2 in zip(edge_line[1:], edge_line[:-1])])])
    for d_ in np.arange(TOOTH * MM / 2, cumz[-1] - TOOTH * MM / 2, TOOTH * MM):
        a_ = min(int(np.searchsorted(cumz, d_, side="right") - 1), len(edge_line) - 2)
        f_ = (d_ - cumz[a_]) / (cumz[a_ + 1] - cumz[a_])
        along = (edge_line[a_ + 1] - edge_line[a_]).normalized()
        n_ = nrm_line[a_].lerp(nrm_line[a_ + 1], f_).normalized()
        c_ = edge_line[a_].lerp(edge_line[a_ + 1], f_)
        c_ = Vector((sgn * (XE(c_.z) - 0.5 * MM), c_.y, c_.z)) - n_ * (0.5 * MM)        # 0.5 mm inside the opening
        ex, ez, ey = Vector((-sgn, 0, 0)) * (3.0 * MM), along * (1.3 * MM), n_ * (0.9 * MM)
        cs = [c_ + ex * a2 + ez * b2 + ey * c2 for a2 in (0.0, 1.0) for b2 in (-1, 1) for c2 in (-1, 1)]
        for ids, want in (((0, 1, 3, 2), -ex), ((4, 5, 7, 6), ex), ((0, 1, 5, 4), -ez), ((2, 3, 7, 6), ez), ((1, 3, 7, 5), ey), ((0, 2, 6, 4), -ey)):
            ob.quad(zipp, [cs[i] for i in ids], want, 104)
    if sgn > 0:                                                  # the pull: a tab hanging from the slider at her left hem
        low = rows_t[0][1]
        g_t = [[low + Vector((sgn * (a2 - 0.5) * 9 * MM, 5.5 * MM, -b2 * 24 * MM)) for b2 in np.linspace(0.3, 1.2, 5)] for a2 in (0, 0.5, 1)]
        g_b = [[q - Vector((0, 2.0 * MM, 0)) for q in row] for row in g_t]
        zipp.extend(ob.slab(g_t, g_b, 105, 105))
        zipp.extend(ob.slab(g_b, g_t, 105, 105, walls=""))
finish("HO_Zip", zipp, sharp=40)

# ---- checks ---------------------------------------------------------------------------------------------------
gapmm = np.array([(v - SKIN.find_nearest(v)[0]).dot(SKIN.find_nearest(v)[1]) / MM for v in shell.verts])
report["off_skin_mm"] = dict(min=round(float(gapmm.min()), 1), median=round(float(np.median(gapmm)), 1), max=round(float(gapmm.max()), 1))
names = list(made) + [n for n in ("HO_CropTop", "HO_Mascot", "HO_Belt", "HO_Cutoffs") if n in bpy.data.objects]
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v and k in made}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items() if a in made or b in made}
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-jacket.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
