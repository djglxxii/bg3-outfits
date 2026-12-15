"""Pleated skirt with a front pocket, built from the blind tailor's pattern (run in Blender).

  tools/external/blender-4.5.14-windows-x64/blender.exe --background --python tools/create_pouch_skirt_test.py

Source: docs/pattern-from-description/pouch-skirt-pattern-2.md, through the build sheet
(pouch-skirt-build-sheet.md). Body Type 1 (HUM_F). Heights in cm above the sole.

Objects: band (a shell of the hip band 113-117), skirt (a cone through the tailor's girths with the 22 knife pleats
faked as a fixed sawtooth and the pocket as one flat pleat), pocket face (brown panel lying in pleat 14, under
pleat 13's fold, ending 1 cm above the hem), two rings (frames formed to the panel, brown leather filling them).
Writes projects/pouch-skirt-test/art/pouch_skirt.blend and review renders.
"""
import math, sys
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
BODY = ROOT / "reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf"
PROJ = ROOT / "projects/pouch-skirt-test"
ART = PROJ / "art"; REV = PROJ / "review"
ART.mkdir(parents=True, exist_ok=True); REV.mkdir(parents=True, exist_ok=True)
DEPTH = float(next((a.split("=")[1] for a in sys.argv if a.startswith("--depth=")), "0.7"))  # pleat depth, cm

# ---- the tailor's numbers (cm) ----
BAND_TOP, BAND_BOT = 117.0, 113.0
HEM = 90.0
def skirt_girth(h):      # inside girth, linear 80.5 at 113 to 124.0 at 90
    return 80.5 + (113.0 - h) * (124.0 - 80.5) / 23.0
def band_girth(h):       # 72.4 at 117, 76.2 at 115, 80.5 at 113
    return float(np.interp(h, [113, 115, 117], [80.5, 76.2, 72.4]))
def lerp_h(h, at_band, at_hem):
    t = (113.0 - h) / 23.0
    return at_band + (at_hem - at_band) * t
N_PLEATS = 22
POCKET_CF = (4.9, 6.5)       # pocket's centre-front edge, outside length left of CF (band, hem)
POCKET_SIDE = (14.4, 20.0)   # its side edge (the fold C14)
OUT_TOTAL = (82.28, 125.78)  # outside length round (band, hem)
POCKET_BOTTOM = HEM + 1.0
RINGS = [(5.6, 8.8, 7.2), (16.5, 10.6, 9.0)]  # centre below the band seam along the pocket, outside, inside dia
RING_THICK = 0.2
LEATHER = 0.11

# ---- scene and body ----
bpy.ops.wm.read_factory_settings(use_empty=True)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(BODY))
new = [o for o in bpy.data.objects if o not in before]
arm = next((o for o in new if o.type == "ARMATURE"), None)
meshes = []
for o in new:
    if o.type == "MESH" and ("_LOD" in o.name or o.name.startswith("Icosphere")):
        bpy.data.objects.remove(o)
    elif o.type == "MESH":
        meshes.append(o)
body = max(meshes, key=lambda o: len(o.data.vertices))
dg = bpy.context.evaluated_depsgraph_get()
bm_ = body.evaluated_get(dg).to_mesh()
V = np.array([body.matrix_world @ v.co for v in bm_.vertices]) * 100.0   # cm
E = np.array([e.vertices[:] for e in bm_.edges])
FLOOR = V[:, 2].min()
Z = lambda h: (FLOOR + h) / 100.0
torso = np.abs(V[:, 0]) < 30.0
E = E[torso[E[:, 0]] & torso[E[:, 1]]]
print("floor cm", round(FLOOR, 2))

def hull2d(P):
    P = np.unique(np.round(P, 5), axis=0); P = P[np.lexsort((P[:, 1], P[:, 0]))]
    cr = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    def half(pts):
        out = []
        for p in pts:
            while len(out) >= 2 and cr(out[-2], out[-1], p) <= 0: out.pop()
            out.append(p)
        return out
    lo, hi = half(P), half(P[::-1]); return np.array(lo[:-1] + hi[:-1])

def body_hull(h):
    z = FLOOR + h
    a, b = V[E[:, 0]], V[E[:, 1]]; da, db = a[:, 2] - z, b[:, 2] - z
    m = da * db < 0; t = da[m] / (da[m] - db[m]); p = a[m] + (b[m] - a[m]) * t[:, None]
    return hull2d(p[:, :2])

def perim(P): return float(np.sum(np.linalg.norm(P - np.roll(P, -1, 0), axis=1)))

def offset_outline(H, girth, n_dir=1440):
    """Convex outline H grown by an even gap so its perimeter is the girth (support-function offset)."""
    d = (girth - perim(H)) / (2 * math.pi)
    phi = np.linspace(0, 2 * math.pi, n_dir, endpoint=False)
    n = np.stack([np.cos(phi), np.sin(phi)], 1)
    idx = np.argmax(H @ n.T, axis=0)
    return H[idx] + d * n, d

def resample_from_cf(P, M):
    """Resample a closed outline by arc length into M points, starting at centre front, running toward +x."""
    # orient counter-clockwise seen from above: from front (+y) that runs toward -x; we want +x (wearer's left
    # is +x, Hip_L sits at +x), so run clockwise.
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if area > 0: P = P[::-1]
    # drop repeated points, then start exactly at the front crossing of x = 0
    keep = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 1e-6
    P = P[keep]
    Q = np.roll(P, -1, 0)
    cross = np.where((P[:, 0] <= 0) & (Q[:, 0] > 0) | (P[:, 0] > 0) & (Q[:, 0] <= 0))[0]
    best = None
    for i in cross:
        tt = P[i, 0] / (P[i, 0] - Q[i, 0]); pt = P[i] + (Q[i] - P[i]) * tt
        if best is None or pt[1] > best[1][1]: best = (i, pt)
    i, pt = best
    P = np.vstack([pt[None], np.roll(P, -(i + 1), 0)])
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]; Pc = np.vstack([P, P[:1]])
    def at(u):  # u in [0,1)
        u = (np.asarray(u) % 1.0) * L
        x = np.interp(u, s, Pc[:, 0]); y = np.interp(u, s, Pc[:, 1]); return np.stack([x, y], -1)
    return at, L

# check the side: Hip_L
if arm:
    hipL = arm.matrix_world @ arm.pose.bones["Hip_L"].head if "Hip_L" in arm.pose.bones else None
    print("Hip_L x (m):", hipL.x if hipL else None)

# ---- skirt rings ----
SK_TOP = BAND_BOT + 0.8          # the skirt runs up into the band
heights = [SK_TOP] + list(np.arange(113.5, HEM + 1e-6, -0.5))
if heights[-1] > HEM + 1e-6: heights.append(HEM)
H98 = body_hull(98.0)

def depth_at(h):                  # stitched closed down to 110, opening to full by 106
    return float(np.interp(h, [106.0, 110.0, 113.0], [DEPTH, 0.15, 0.15]))

def ring_layout(h):
    """Return list of (u, offset, part) round the ring, u = fraction of the outside length from CF toward +x."""
    T = lerp_h(h, *OUT_TOTAL); a = lerp_h(h, *POCKET_CF) / T; b = lerp_h(h, *POCKET_SIDE) / T
    w = (1.0 - (b - a)) / N_PLEATS; dl = depth_at(h); eps = 0.12 / T
    pts = []
    # pocket (pleat 14): starts under pleat 13's fold, flat, its side edge a fold
    # offsets run outward from the skirt line (the innermost layer, the tailor's inside girth): a pleat's
    # under-edge lies on it, its fold edge stands out by the fold depth
    pocket_in = max(dl - 0.15, 0.0)
    for j in range(13):
        t = j / 12.0
        u = a + eps + (b - a - eps) * t
        pts.append((u, 0.0 if j == 0 else pocket_in, "pocket"))
    # 22 pleats from b round to a + 1
    for i in range(N_PLEATS):
        u0 = b + i * w; u1 = u0 + w
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            u = u0 + eps + (u1 - u0 - eps) * t
            off = dl * t
            pts.append((u, off, "pleat"))
    return pts, a, b

rows = []
for h in heights:
    base = body_hull(h) if h >= 98.0 else H98
    G = skirt_girth(min(h, BAND_BOT)) if h <= BAND_BOT else skirt_girth(BAND_BOT) - (h - BAND_BOT) * 1.9
    O, d = offset_outline(base, G)
    at, L = resample_from_cf(O, 0)
    lay, a, b = ring_layout(h)
    row = []
    for (u, off, part) in lay:
        p = at(u); q = at(u + 1e-4)
        tng = (q - p); tng /= np.linalg.norm(tng); nrm = np.array([tng[1], -tng[0]])
        # outward normal: away from the outline's centre
        if nrm @ (p - O.mean(0)) < 0: nrm = -nrm
        xy = p + nrm * off
        row.append((xy[0], xy[1], FLOOR + h, part, u))
    rows.append(row)

nu = len(rows[0])
def make_obj(name, verts, faces, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(np.array(v) / 100.0) for v in verts], [], faces); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob

def material(name, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m
M_OR = material("orange_leather", (0.80, 0.30, 0.07), 0.45)
M_BR = material("brown_suede", (0.20, 0.11, 0.06), 0.9)
M_RING = material("ring_metal", (0.72, 0.72, 0.70), 0.3, 1.0)
M_BAND = M_OR

verts = [r[:3] for row in rows for r in row]
faces = []
for j in range(len(rows) - 1):
    for i in range(nu):
        i2 = (i + 1) % nu
        faces.append((j * nu + i, j * nu + i2, (j + 1) * nu + i2, (j + 1) * nu + i))
skirt = make_obj("skirt", verts, faces, M_OR)
sol = skirt.modifiers.new("thick", "SOLIDIFY"); sol.thickness = LEATHER / 100; sol.offset = 0; sol.use_rim = True
sol.use_even_offset = True

# ---- pocket face (brown), lying in pleat 14 just above the orange ----
pk_rows = []
for row, h in zip(rows, heights):
    if h < POCKET_BOTTOM - 1e-6: continue
    pr = [(x, y, z) for (x, y, z, part, u) in row if part == "pocket"][1:]  # from just past the start to the fold
    pk_rows.append((h, pr))
# add the exact bottom row by interpolation between rows straddling it
pverts, pfaces = [], []
npk = len(pk_rows[0][1])
centre_xy = np.array([0.0, 2.0])
for (h, pr) in pk_rows:
    for (x, y, z) in pr:
        v = np.array([x, y]); rdir = (v - centre_xy) / np.linalg.norm(v - centre_xy)
        pverts.append((x + rdir[0] * (LEATHER + 0.02), y + rdir[1] * (LEATHER + 0.02), z))
for j in range(len(pk_rows) - 1):
    for i in range(npk - 1):
        pfaces.append((j * npk + i, j * npk + i + 1, (j + 1) * npk + i + 1, (j + 1) * npk + i))
pocket = make_obj("pocket_face", pverts, pfaces, M_BR)
ps = pocket.modifiers.new("thick", "SOLIDIFY"); ps.thickness = LEATHER / 100; ps.offset = 0; ps.use_rim = True

# ---- band: shell of the hip band, sitting over the skirt top ----
bh = list(np.arange(BAND_TOP, BAND_BOT - 1e-6, -0.5))
brow = []
NB = 240
for h in bh:
    G = band_girth(h) + 2 * math.pi * 0.25   # its middle 0.25 outside the skirt line, 0.4 thick
    O, d = offset_outline(body_hull(h), G)
    at, L = resample_from_cf(O, 0)
    brow.append([(*at(i / NB), FLOOR + h) for i in range(NB)])
bverts = [p for r in brow for p in r]; bfaces = []
for j in range(len(brow) - 1):
    for i in range(NB):
        i2 = (i + 1) % NB
        bfaces.append((j * NB + i, j * NB + i2, (j + 1) * NB + i2, (j + 1) * NB + i))
band = make_obj("band", bverts, bfaces, M_BAND)
bs = band.modifiers.new("thick", "SOLIDIFY"); bs.thickness = 0.004; bs.offset = 0; bs.use_rim = True

# ---- rings, formed to the pocket face ----
bpy.context.view_layer.update()
pg = np.array(pverts).reshape(len(pk_rows), npk, 3)
mid = npk // 2
# centre line, walked down from the band seam
cl = pg[:, mid, :]
# the pocket rows start at SK_TOP (inside the band); measure from the band seam (113)
hs = np.array([h for h, _ in pk_rows])
seam_pt = np.array([np.interp(BAND_BOT, hs[::-1], cl[::-1, k]) for k in range(3)])
below = cl[hs <= BAND_BOT]; path = np.vstack([seam_pt, below])
dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])


for n_r, (down, d_out, d_in) in enumerate(RINGS):
    c = np.array([np.interp(down, dist, path[:, k]) for k in range(3)])
    # local frame: up along the panel, across the panel, normal outward
    j = int(np.argmin(np.abs(pg[:, mid, 2] - c[2])))
    j2 = min(j + 1, len(pk_rows) - 1); j1 = max(j - 1, 0)
    up = pg[j1, mid] - pg[j2, mid]; up /= np.linalg.norm(up)
    across = pg[j, -1] - pg[j, 0]; across -= up * (across @ up); across /= np.linalg.norm(across)
    nrm = np.cross(across, up);
    if nrm @ np.array([c[0], c[1] - 2.0, 0]) < 0: nrm = -nrm
    # the panel's outer surface as a point cloud, to form the ring onto it
    surf = pg + 0  # rows x cols x 3, pocket face mid-surface (outer layer is + LEATHER)
    S = surf.reshape(-1, 3)
    def on_surface(p):
        # project along nrm onto the panel: nearest panel points, plane fit
        dd = np.linalg.norm(S - p, axis=1); idx = np.argsort(dd)[:6]
        q = S[idx]; w = 1 / (dd[idx] + 1e-3); q0 = (q * w[:, None]).sum(0) / w.sum()
        return p + nrm * ((q0 - p) @ nrm) + nrm * LEATHER
    segs = 96; ro, ri = d_out / 2, d_in / 2
    rv, rf = [], []
    for s in range(segs):
        a = 2 * math.pi * s / segs
        for r in (ri, ro):
            p = c + (across * math.cos(a) + up * math.sin(a)) * r
            q = on_surface(p)
            rv.append(tuple(q)); rv.append(tuple(q + nrm * RING_THICK))
    # quads: per segment 4 verts: inner-bottom, inner-top, outer-bottom, outer-top
    for s in range(segs):
        a0 = s * 4; a1 = ((s + 1) % segs) * 4
        ib0, it0, ob0, ot0 = a0, a0 + 1, a0 + 2, a0 + 3
        ib1, it1, ob1, ot1 = a1, a1 + 1, a1 + 2, a1 + 3
        rf += [(it0, ot0, ot1, it1), (ob0, ib0, ib1, ob1), (ot0, ob0, ob1, ot1), (ib0, it0, it1, ib1)]
    make_obj(f"ring_{n_r+1}", rv, rf, M_RING)
    # the leather filling the ring, brought flush with it by the felt behind
    dv, df = [], []
    rings_n = 8
    dv.append(tuple(on_surface(c) + nrm * (RING_THICK - 0.03)))
    for k in range(1, rings_n + 1):
        r = ri * k / rings_n
        for s in range(segs):
            a = 2 * math.pi * s / segs
            p = c + (across * math.cos(a) + up * math.sin(a)) * r
            dv.append(tuple(on_surface(p) + nrm * (RING_THICK - 0.03) * (1 - (k / rings_n) ** 6)))
    for s in range(segs):
        df.append((0, 1 + s, 1 + (s + 1) % segs))
    for k in range(rings_n - 1):
        for s in range(segs):
            a0 = 1 + k * segs; b0 = 1 + (k + 1) * segs
            df.append((a0 + s, b0 + s, b0 + (s + 1) % segs, a0 + (s + 1) % segs))
    make_obj(f"ring_{n_r+1}_leather", dv, df, M_BR)
    print(f"ring {n_r+1}: centre height {c[2]-FLOOR:.1f} cm, x {c[0]:.1f}, y {c[1]:.1f}")

for o in bpy.data.objects:
    if o.type == "MESH" and o not in (body,) and o.name in bpy.context.scene.objects:
        for p in o.data.polygons: p.use_smooth = True
print("pleat depth", DEPTH, "skirt verts per ring", nu, "rings", len(rows))
bpy.ops.wm.save_as_mainfile(filepath=str(ART / "pouch_skirt.blend"))
print("SAVED")
