"""Crosswind bodysuit: the stand collar (suit_collar), its own piece, sewn over the bodysuit's neck edge.

Run (after tools/create_crosswind_bodysuit.py --save):
  tools\\bin\\blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/create_crosswind_collar.py -- [--save]

Route: the blind tailor's build sheet (docs/pattern-from-description/crosswind-bodysuit-build-sheet.md), heights as
Larian's Nightsong collar (answers 2). The collar is made as a garment, each line a shape placed by a few numbers
(AGENTS.md, "What would a real tailor do?"):
- the top: an oval in a plane leaning back, 157.7 cm at the front and 161.5 behind (the tailor's pattern 3), its radii
  and centre fitted once to stand TOP_OFF off the neck (the tailor: 0.71-0.84 cm);
- the foot: where a second plane cuts the bodysuit's outer surface, FOOT_UNDER or more under the bodysuit's neck edge
  all round, so the collar's foot, not the bodysuit's cut edge, is the line that shows (the user, 2026-12-17, accepted
  the bodysuit's neck edge as it is and the collar to cover it);
- the stand between: straight rulings foot to top (a cone), bowed out by BOW at mid-height where needed (one number);
- the edge band: BAND_H more, BAND_OUT out from upright (the tailor's 1.0 cm band at 15 deg), its top at the tailor's heights;
- outer and inner layers BACK_GAP apart, the top edge rolled closed; the foot is the seam onto the bodysuit.
The CF zip is painted (small hardware is painted: memory real-depth-not-painted).
"""
import json, math, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
MM = 0.001
Z0 = -0.0068                      # Blender z = height / 100 + Z0 (HUM_F sole)
def zb(h_cm):
    return h_cm / 100.0 + Z0

# ---- numbers [build sheet; mine where marked]
# The collar's top edge (the band's top) at the tailor's pattern 3 heights, Larian's Nightsong collar (the limit); the
# stand's top is the band's height lower.
BAND_H, BAND_OUT = 10 * MM, math.radians(15)   # the tailor's edge band
TOP_CF, TOP_CB = zb(157.7) - BAND_H * math.cos(BAND_OUT), zb(161.5) - BAND_H * math.cos(BAND_OUT)
TOP_OFF = float(OPT.get("top-off", 12.0)) * MM  # the tailor: 0.71-0.84 cm; at 7.5 the band touched the jaw at the side (0.8 mm), 12 keeps 2.7 mm [measured]
FOOT_CF, FOOT_CB = zb(float(OPT.get("foot-cf", 150.2))), zb(float(OPT.get("foot-cb", 155.9)))  # [mine]
FOOT_UNDER = 7 * MM                            # the foot at least this far under the bodysuit's neck edge [mine]
BACK_GAP = 1.6 * MM                            # outer to inner layer [mine; leather-look cloth]
FOOT_LIFT = 0.8 * MM                           # the foot's inner layer this far off the bodysuit [mine]
NA, NR = 96, 14                                 # columns round, rows foot to top
BOW = float(OPT.get("bow", 0.0)) * MM
REGION = dict(stand=1, band=2, roll=3, inner=4)

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
suit = bpy.data.objects["CW_SuitTop"]
BV, BF = ml.world_mesh(body, triangles=True)
SV, SF = ml.world_mesh(suit, triangles=True)
SKIN = BVHTree.FromPolygons(BV, BF, all_triangles=True)
SUIT = BVHTree.FromPolygons(SV, SF, all_triangles=True)


def load_head():
    """HUM_F's head (Head_B), from its glTF; glTF (x, y, z) to Blender (x, -z, y) as the body."""
    p = ROOT / "reference/game/vanilla/monocles/heads/HUM_F_NKD_Head_B/HUM_F_NKD_Head_B.gltf"
    g = json.loads(p.read_text(encoding="utf-8"))
    blob = (p.parent / g["buffers"][0]["uri"]).read_bytes()
    def acc(i):
        a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        stride = bv.get("byteStride", 0)
        item = np.dtype(dt).itemsize * n
        if stride and stride != item:
            raw = np.frombuffer(blob, np.uint8, count=stride * a["count"], offset=off).reshape(a["count"], stride)
            return raw[:, :item].copy().view(dt).reshape(a["count"], n)
        return np.frombuffer(blob, dt, count=a["count"] * n, offset=off).reshape(a["count"], n)
    V, F = [], []
    for m in g["meshes"]:
        for pr in m["primitives"]:
            pos = acc(pr["attributes"]["POSITION"]).astype(float)
            idx = acc(pr["indices"]).reshape(-1, 3)
            base = len(V)
            V += [Vector((x, -z, y)) for x, y, z in pos]
            F += [tuple(int(i) + base for i in t) for t in idx]
    return V, F


HV, HF = load_head()
HEAD = BVHTree.FromPolygons(HV, HF, all_triangles=True)
NECK_C = Vector((0.0, -0.020, 0.0))   # the neck zone's centre line (the bodysuit script's NECK_AXIS_Y)


def plane_z(z_cf, z_cb, x, y, yc=-0.020, half=0.06):
    """A plane leaning back: z_cf at the front of the neck, z_cb behind, level across."""
    t = (yc - y) / (2 * half) + 0.5         # 0 at the front (y = yc + half), 1 behind
    return z_cf + (z_cb - z_cf) * t


def skin_r(z, phi):
    """Distance from the neck's centre line out to the neck's surface (body or head, the nearer) at height z."""
    d = Vector((math.sin(phi), math.cos(phi), 0.0))
    o = Vector((NECK_C.x, NECK_C.y, z))
    best = None
    for tree in (SKIN, HEAD):
        h = tree.ray_cast(o, d, 0.3)
        if h[0] is not None:
            r = (h[0] - o).length
            best = r if best is None else min(best, r)
    return best


PHI = [math.tau * j / NA for j in range(NA)]

# ---- the top: an oval fitted once to stand TOP_OFF off the neck, in the leaning plane
want = []
for phi in PHI:
    z = TOP_CF
    for _ in range(4):                       # the plane's z depends on where the point is
        r = skin_r(z, phi) + TOP_OFF
        x, y = math.sin(phi) * r, NECK_C.y + math.cos(phi) * r
        z = plane_z(TOP_CF, TOP_CB, x, y)
    want.append((x, y))
W = np.array(want)
# oval: x = A sin t, y = C + B cos t, fitted by least squares over (A, B, C) with t = the point's own angle
best = None
for C in np.arange(-0.040, 0.0, 0.001):
    t = np.arctan2(W[:, 0], W[:, 1] - C)
    M = np.stack([np.sin(t), np.cos(t)], 1)
    A_, B_ = np.linalg.lstsq(np.stack([M[:, 0], np.zeros_like(t)], 1), W[:, 0], rcond=None)[0][0], None
    B_ = np.linalg.lstsq(M[:, 1:2], W[:, 1] - C, rcond=None)[0][0]
    res = np.hypot(A_ * np.sin(t) - W[:, 0], C + B_ * np.cos(t) - W[:, 1])
    if best is None or res.max() < best[0]:
        best = (res.max(), A_, B_, C)
_, TOP_A, TOP_B, TOP_C = best
TOP = []
for phi in PHI:
    x, y = TOP_A * math.sin(phi), TOP_C + TOP_B * math.cos(phi)
    TOP.append(Vector((x, y, TOP_CF + (TOP_CB - TOP_CF) * (1 - math.cos(phi)) / 2)))   # the plane through its ends


# ---- the foot: an oval cylinder on the bodysuit neck oval's own axis, FOOT_WIDER more across and front to back, where
# it cuts the bodysuit's outer surface: the collar's seam drawn parallel to the neckline (a plane could not: over the
# shoulders the strap is 3.5 cm wide on top and slopes away). Read from above along the axis: the first hit is the
# outer surface.
FOOT_WIDER = float(OPT.get("foot-wider", 14.0)) * MM   # 10 left the foot 4.7 mm under the neck edge; 14 keeps 6.9 [measured]
NK_CY, NK_ZR, NK_A, NK_B, NK_LEAN = -0.012, 1.53, 0.080, 0.052, math.radians(12)   # create_crosswind_bodysuit.py
AX = Vector((0.0, -math.sin(NK_LEAN), math.cos(NK_LEAN)))
U1 = Vector((1.0, 0.0, 0.0)); U2 = AX.cross(U1).normalized()
if U2.y < 0:
    U2 = -U2
NK_BASE = Vector((0.0, NK_CY, NK_ZR))
FOOT, FOOT_N = [], []
for phi in PHI:
    q = NK_BASE + U2 * ((NK_B + FOOT_WIDER) * math.cos(phi)) + U1 * ((NK_A + FOOT_WIDER) * math.sin(phi)) + AX * 0.3
    h = SUIT.ray_cast(q, -AX, 0.6)
    if h[0] is None:
        raise SystemExit("foot not found at phi %.0f" % math.degrees(phi))
    FOOT.append(h[0])
    FOOT_N.append(h[1].normalized() if h[1].dot(AX) > 0 else -h[1].normalized())

# the bodysuit's neck edge, for the overlap check
outline = json.loads((ROOT / ("reference/game/workbench/build-crosswind/bodysuit-outline" + ("-membrane" if "membrane" in OPT else "") + ".json")).read_text())
NECK_EDGE = [Vector(v) for v in outline["neck"]]


def edge_z_at(phi):
    best = None
    for v in NECK_EDGE:
        a = math.atan2(v.x, v.y - NECK_C.y)
        d = abs((a - phi + math.pi) % math.tau - math.pi)
        if best is None or d < best[0]:
            best = (d, v.z)
    return best[1]


overlap = [edge_z_at(math.atan2(abs(f.x), f.y - NECK_C.y)) - f.z for f in FOOT]


# ---- the stand: rulings foot to top, bowed out by BOW at mid-height; then the band
def stand_point(j, s):
    # the rulings start from the foot as it lies on the bodysuit (both layers' thickness out), not from its surface
    f, t = FOOT[j] + FOOT_N[j] * (FOOT_LIFT + BACK_GAP), TOP[j]
    p = f.lerp(t, s)
    out = Vector((p.x, p.y - NECK_C.y, 0.0)).normalized()
    return p + out * (BOW * 4 * s * (1 - s))


OUTER = [[stand_point(j, i / (NR - 1)) for j in range(NA)] for i in range(NR)]
# The band turns from the stand's line to BAND_OUT out from upright along an arc over its height, as a band pressed
# out over the top of a funnel stand turns, not at a corner (a 40 deg corner read as a spike at the silhouette).
band_rows = 5
for j in range(NA):
    up = (TOP[j] - FOOT[j]).normalized()
    out = Vector((TOP[j].x, TOP[j].y - NECK_C.y, 0.0)).normalized()
    fin = Vector((0, 0, math.cos(BAND_OUT))) + out * math.sin(BAND_OUT)
    p = TOP[j].copy()
    for k in range(1, band_rows + 1):
        d = up.slerp(fin, (k - 0.5) / band_rows)
        p = p + d * (BAND_H / band_rows)
        if len(OUTER) < NR + k:
            OUTER.append([None] * NA)
        OUTER[NR + k - 1][j] = p
NROW = len(OUTER)


def inward(i, j):
    p = OUTER[i][j]
    return -Vector((p.x, p.y - NECK_C.y, 0.0)).normalized()


INNER = [[OUTER[i][j] + inward(i, j) * BACK_GAP for j in range(NA)] for i in range(NROW)]
for j in range(NA):     # at the foot both layers lie on the bodysuit, along its normal: inner FOOT_LIFT off, outer
    INNER[0][j] = FOOT[j] + FOOT_N[j] * FOOT_LIFT          # BACK_GAP more
    OUTER[0][j] = FOOT[j] + FOOT_N[j] * (FOOT_LIFT + BACK_GAP)

# ---- checks: clearance from the neck and head, inside the collar
clear = []
for i in range(NROW):
    for j in range(NA):
        p = INNER[i][j]
        dmin = 9.0
        for tree in (SKIN, HEAD):
            loc = tree.find_nearest(p)
            if loc[0] is not None:
                dmin = min(dmin, (loc[0] - p).length)
        clear.append((i, j, dmin))
cl = np.array([c[2] for c in clear])
top_clear = [c[2] for c in clear if c[0] == NR - 1]
worst = min(clear, key=lambda c: c[2])
# the bodysuit inside the collar's foot must not come through the stand
through = 0
for i in range(1, NROW):
    for j in range(NA):
        p = INNER[i][j]
        loc = SUIT.find_nearest(p)
        if loc[0] is not None and (loc[0] - p).length < 0.5 * MM:
            through += 1
top_off_oval = 0.0
for p in TOP:
    t = math.atan2(p.x / TOP_A, (p.y - TOP_C) / TOP_B)
    top_off_oval = max(top_off_oval, math.hypot(TOP_A * math.sin(t) - p.x, TOP_C + TOP_B * math.cos(t) - p.y))

# ---- the mesh
part = ml.Part()
vid = {}
verts = []
def V(key, p):
    vid[key] = len(verts); verts.append(p)
for i in range(NROW):
    for j in range(NA):
        V(("o", i, j), OUTER[i][j]); V(("n", i, j), INNER[i][j])
faces, tags = [], []
for i in range(NROW - 1):
    reg = REGION["stand"] if i < NR - 1 else REGION["band"]
    for j in range(NA):
        j2 = (j + 1) % NA
        faces.append((vid["o", i, j], vid["o", i + 1, j], vid["o", i + 1, j2], vid["o", i, j2])); tags.append(reg)
        faces.append((vid["n", i, j], vid["n", i, j2], vid["n", i + 1, j2], vid["n", i + 1, j])); tags.append(REGION["inner"])
top_i = NROW - 1
for j in range(NA):       # the rolled top edge: outer to inner over the top
    j2 = (j + 1) % NA
    faces.append((vid["o", top_i, j], vid["o", top_i, j2], vid["n", top_i, j2], vid["n", top_i, j])); tags.append(REGION["roll"])
    faces.append((vid["o", 0, j2], vid["o", 0, j], vid["n", 0, j], vid["n", 0, j2])); tags.append(REGION["roll"])
part.add(verts, faces, tags)
# outer faces face out (away from the neck), inner faces in
obj, tris = ml.make_object("CW_SuitCollar", part, "CW_SuitTop", "CW_SuitTop", tag_attr="CW_Region")
CV, CF_ = ml.world_mesh(obj, triangles=True)
COL = BVHTree.FromPolygons(CV, CF_, all_triangles=True)
foot_ids = {vid["o", 0, j] for j in range(NA)} | {vid["n", 0, j] for j in range(NA)}
pairs = COL.overlap(SUIT)
foot_rows = {k for k, f in enumerate(CF_) if all(min((Vector(CV[i]) - FOOT[j]).length for j in range(NA)) < 3 * MM for i in f)}
# the bodysuit's vertices inside the collar's band 3-25 mm above the foot, nearer the collar's inner face than 0.5 mm
# or outside it, are what showed through (garment-reviewer, 2026-12-17)
crossing = [a for a, b in pairs if a not in foot_rows]


info = {
    "top_oval": {"a_mm": round(TOP_A / MM, 1), "b_mm": round(TOP_B / MM, 1), "centre_y_mm": round(TOP_C / MM, 1),
                 "fit_max_mm": round(best[0] / MM, 2), "built_top_off_its_oval_mm": round(top_off_oval / MM, 2)},
    "stand_top_cm": {d: round((TOP[int(d / 360 * NA)].z - Z0) * 100, 2) for d in (0, 45, 90, 135, 180)},
    "collar_top_cm": {d: round((OUTER[NROW - 1][int(d / 360 * NA)].z - Z0) * 100, 2) for d in (0, 45, 90, 135, 180)},
    "foot_heights_cm": {d: round((FOOT[int(d / 360 * NA)].z - Z0) * 100, 2) for d in (0, 45, 90, 135, 180)},
    "foot_under_neck_edge_mm": {"min": round(min(overlap) / MM, 1), "max": round(max(overlap) / MM, 1)},
    "clearance_inner_mm": {"min": round(cl.min() / MM, 2), "p5": round(float(np.percentile(cl, 5)) / MM, 2),
                           "top_row_min": round(min(top_clear) / MM, 2), "top_row_max": round(max(top_clear) / MM, 2),
                           "worst_at": [worst[0], round(math.degrees(PHI[worst[1]]))]},
    "inner_rows_on_the_bodysuit": through,
    "collar_through_bodysuit_tris_above_foot": len(set(crossing)),
    "triangles": tris,
}
def near(p):
    out = []
    for nm, tree in (("body", SKIN), ("head", HEAD)):
        loc = tree.find_nearest(p)
        out.append((round((loc[0] - p).length / MM, 1), nm))
    return min(out)
info["by_angle_inner"] = {d: {"top": near(INNER[NR - 1][int(d / 360 * NA)]), "band_top": near(INNER[NROW - 1][int(d / 360 * NA)]),
                              "mid": near(INNER[NR // 2][int(d / 360 * NA)]), "low": near(INNER[2][int(d / 360 * NA)])}
                          for d in (0, 45, 90, 135, 180)}
print("OUT collar", json.dumps(info))
if "save" in OPT:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
