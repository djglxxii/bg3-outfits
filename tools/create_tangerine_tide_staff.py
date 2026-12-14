"""Tangerine Tide bo staff: a straight, slightly tapered hardwood staff with rounded ends and a cord-wrapped grip,
written as art/mesh/WPN.gltf on the attach dummies of Larian's quarterstaff.

  python tools/create_tangerine_tide_staff.py [--grip=<z0>,<z1>] [--out=projects/tangerine-tide-staff/art/mesh]

The first weapon we have made (2026-12-14). What comes from the game, read from the local extract of
WPN_HUM_Quarterstaff_A_0.GR2 (reference/game/weapons, converted to glTF by Divine; never committed):
  - the dummy hierarchy the game hangs a weapon by (Dummy_<model>, Dummy_Sheath*, Dummy_Attachment*, Dummy_FX*), with
    their transforms and inverse bind matrices, copied as numbers; the root is renamed to our model;
  - the staff's axis and length: centred on x 0, y 0.017, from z -1.363 to +0.541 (1.904 m), and the hand's
    attachment at its middle, z -0.411. Larian's grip-zone guide (WPN_Quarterstaff_REF) runs z -0.814 to -0.008,
    radius 22 mm.
Ours: the shape (round, tapering from the middle to the ends, domed ends), the wrapped grip and the UV layout.
The mesh is one rigid mesh bound to its own node, as vanilla's are (EXT_lslib_profile Rigid).
"""
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VANILLA = ROOT / "reference/game/weapons/WPN_HUM_Quarterstaff_A_0.gltf"
args = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
OUT = ROOT / args.get("out", "projects/tangerine-tide-staff/art/mesh")
MODEL = "WPN_TangerineTideStaff"

# ---- shape [mine unless said] ------------------------------------------------------------------------------------
AXIS_Y = 0.017                     # vanilla's axis
Z_BOT, Z_TOP = -1.363, 0.541       # vanilla's ends
Z_MID = (Z_BOT + Z_TOP) / 2        # -0.411, the attachment
R_MID, R_END = 0.0190, 0.0165      # a bo tapers to its ends; inside vanilla's 16-28 mm and the 22 mm grip guide
DOME = 0.012                       # how far the rounded end runs back along the staff
GRIP = tuple(float(v) for v in args.get("grip", f"{Z_MID - 0.18},{Z_MID + 0.18}").split(","))
WRAP_T = 0.0016                    # cord wrap thickness
SIDES = 20


def radius(z):
    t = np.clip(np.abs(z - Z_MID) / ((Z_TOP - Z_BOT) / 2), 0, 1)
    return R_MID + (R_END - R_MID) * t ** 1.6


def wrap(z):
    """The wrap's raised height: full between the grip ends, with a 3 mm bevel at each end."""
    a = np.clip((z - GRIP[0]) / 0.003, 0, 1) * np.clip((GRIP[1] - z) / 0.003, 0, 1)
    return WRAP_T * a


# rings along the staff: dense at the domes and the wrap's edges, ~2 cm elsewhere
zs = set(np.round(np.linspace(Z_BOT + DOME, Z_TOP - DOME, 40), 5))
for g in GRIP:
    zs |= {round(g + d, 5) for d in (-0.003, 0.0, 0.003)}
zs = np.array(sorted(zs))
profile = [(z, radius(z) + wrap(z)) for z in zs]
# domes: quarter ellipses closing to the axis
dome_n = 8
bot = [(Z_BOT + DOME - DOME * math.sin(a), radius(Z_BOT + DOME) * math.cos(a)) for a in np.linspace(0, math.pi / 2, dome_n + 1)[1:]]
top = [(Z_TOP - DOME + DOME * math.sin(a), radius(Z_TOP - DOME) * math.cos(a)) for a in np.linspace(0, math.pi / 2, dome_n + 1)[1:]]
rings = bot[::-1] + profile + top          # from the bottom tip to the top tip
rings[0] = (Z_BOT, 0.0)
rings[-1] = (Z_TOP, 0.0)

# arc length along the profile, for the texture's v
s = [0.0]
for (z0, r0), (z1, r1) in zip(rings, rings[1:]):
    s.append(s[-1] + math.hypot(z1 - z0, r1 - r0))
S = s[-1]

# ---- UVs: four columns, each a quarter of the staff's length, side by side in a square map ---------------------
COLS = 4
GUTTER = 8 / 512          # each column keeps 8 texels of its own wrapped-round texture on every side, so filtering
                          # and mip levels never reach the next column (another place on the staff)
def uv(si, k):
    """Column c holds arc length [c*S/4, (c+1)*S/4]; u runs round the staff within the column."""
    c = min(int(si / (S / COLS)), COLS - 1)
    v = (si - c * S / COLS) / (S / COLS)
    return c, ((c + GUTTER + (1 - 2 * GUTTER) * k / SIDES) / COLS, 1 - (GUTTER + (1 - 2 * GUTTER) * v))


P, UV, N, idx = [], [], [], []
col_of_ring = []
ring_verts = []
for i, ((z, r), si) in enumerate(zip(rings, s)):
    row = []
    for k in range(SIDES + 1):           # a seam column: the last copies the first with u + 1/COLS
        a = 2 * math.pi * k / SIDES
        P.append((r * math.cos(a), AXIS_Y + r * math.sin(a), z))
        c, t = uv(si, k)
        UV.append(t)
        row.append(len(P) - 1)
    ring_verts.append(row)
    col_of_ring.append(uv(si, 0)[0])
P = np.array(P, np.float64)
UV = np.array(UV, np.float64)

# where a quad crosses from one column to the next, give the next ring its own copy in the earlier column
tris = []
for i in range(len(rings) - 1):
    a_row, b_row = ring_verts[i], ring_verts[i + 1]
    if col_of_ring[i + 1] != col_of_ring[i]:
        # duplicate ring i+1 in ring i's column (v past 0 runs onto the column's bottom edge: clamp)
        dup = []
        c = col_of_ring[i]
        for k, vi in enumerate(b_row):
            P = np.vstack([P, P[vi]])
            UV = np.vstack([UV, ((c + GUTTER + (1 - 2 * GUTTER) * k / SIDES) / COLS, GUTTER)])
            dup.append(len(P) - 1)
        b_row = dup
    for k in range(SIDES):
        p0, p1, p2, p3 = a_row[k], a_row[k + 1], b_row[k + 1], b_row[k]
        tris += [(p0, p1, p2), (p0, p2, p3)]
T = np.array(tris, np.uint32)

# smooth normals from the surface (radial, tilted by the profile's slope); seams share positions so stay smooth
N = np.zeros_like(P)
fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
for j in range(3):
    np.add.at(N, T[:, j], fn)
key = {}
for vi, p in enumerate(np.round(P, 7)):
    key.setdefault(tuple(p), []).append(vi)
for group in key.values():
    if len(group) > 1:
        N[group] = N[group].sum(0)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
# outward check: the radial part must point away from the axis
radial = P[:, :2] - np.array([0, AXIS_Y])
if (np.einsum("ij,ij->i", N[:, :2], radial) < -1e-6).any():
    N = -N
    T = T[:, ::-1].copy()

# tangents (MikkTSpace-like per-vertex average of dP/du)
tan = np.zeros_like(P)
bit = np.zeros_like(P)
for t in T:
    p0, p1, p2 = P[t]; w0, w1, w2 = UV[t]
    e1, e2 = p1 - p0, p2 - p0
    d1, d2 = w1 - w0, w2 - w0
    det = d1[0] * d2[1] - d2[0] * d1[1]
    if abs(det) < 1e-12:
        continue
    f = 1 / det
    tan[t] += f * (e1 * d2[1] - e2 * d1[1])
    bit[t] += f * (e2 * d1[0] - e1 * d2[0])
tan -= N * np.einsum("ij,ij->i", tan, N)[:, None]
weak = np.linalg.norm(tan, axis=1) < 1e-9          # the tips' points on the axis: any tangent across the normal
if weak.any():
    alt = np.cross(N[weak], np.array([0.0, 1.0, 0.0]))
    alt[np.linalg.norm(alt, axis=1) < 1e-6] = (1.0, 0.0, 0.0)
    tan[weak] = alt
    tan -= N * np.einsum("ij,ij->i", tan, N)[:, None]
tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
w = np.where(np.einsum("ij,ij->i", np.cross(N, tan), bit) < 0, -1.0, 1.0)
TAN = np.hstack([tan, w[:, None]])

# ---- glTF on the vanilla dummies -------------------------------------------------------------------------------
v = json.loads(VANILLA.read_text(encoding="utf-8"))
vbuf = (VANILLA.parent / v["buffers"][0]["uri"]).read_bytes()
old_root = v["nodes"][0]["name"]                       # Dummy_WPN_HUM_Quarterstaff_A_0
old_mesh = v["meshes"][0]["name"]                      # WPN_HUM_Quarterstaff_A_0_Mesh
keep = [n["name"] for n in v["nodes"][:11]]            # root .. Dummy_FX, then the LOD0 mesh bone
if keep[10] != old_mesh:
    sys.exit(f"vanilla layout changed: node 10 is {keep[10]}")
rename = {old_root: "Dummy_" + MODEL, old_mesh: MODEL + "_Mesh"}
nodes = []
for i, n in enumerate(v["nodes"][:11]):
    m = {k: val for k, val in n.items() if k in ("translation", "rotation", "scale")}
    m["name"] = rename.get(n["name"], n["name"])
    kids = [c for c in n.get("children", []) if c < 11]
    if kids:
        m["children"] = kids
    nodes.append(m)
nodes.append({"mesh": 0, "skin": 0})                   # node 11: the drawn mesh

skin0 = v["skins"][0]
ibm_acc = v["accessors"][skin0["inverseBindMatrices"]]
bv = v["bufferViews"][ibm_acc["bufferView"]]
IBM = np.frombuffer(vbuf, np.float32, ibm_acc["count"] * 16, bv.get("byteOffset", 0) + ibm_acc.get("byteOffset", 0)).reshape(-1, 16)
by_name = {v["nodes"][j]["name"]: IBM[k] for k, j in enumerate(skin0["joints"])}
joints = [10] + list(range(10))                        # the mesh bone first, as vanilla's skin lists it
ibm = np.array([by_name[keep[j]] for j in joints], np.float32)

blobs, views, accessors = [], [], []
def add(arr, ctype, gtype, target=None, minmax=False):
    data = np.ascontiguousarray(arr).tobytes()
    off = sum(len(b) for b in blobs)
    pad = (-len(data)) % 4
    blobs.append(data + b"\0" * pad)
    view = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
    if target:
        view["target"] = target
    views.append(view)
    acc = {"bufferView": len(views) - 1, "componentType": ctype, "count": len(arr), "type": gtype}
    if minmax:
        acc["min"] = np.asarray(arr).min(0).tolist(); acc["max"] = np.asarray(arr).max(0).tolist()
    accessors.append(acc)
    return len(accessors) - 1

n_v = len(P)
a_pos = add(P.astype(np.float32), 5126, "VEC3", 34962, True)
a_nrm = add(N.astype(np.float32), 5126, "VEC3", 34962)
a_tan = add(TAN.astype(np.float32), 5126, "VEC4", 34962)
a_uv = add(UV.astype(np.float32), 5126, "VEC2", 34962)
a_j = add(np.zeros((n_v, 4), np.uint8), 5121, "VEC4", 34962)
a_w = add(np.tile(np.array([1, 0, 0, 0], np.float32), (n_v, 1)), 5126, "VEC4", 34962)
a_i = add(T.reshape(-1).astype(np.uint32), 5125, "SCALAR", 34963)
a_ibm = add(ibm, 5126, "MAT4")

profile_ext = dict(v["meshes"][0]["extensions"]["EXT_lslib_profile"])
profile_ext.update({"Rigid": True, "LOD": 0, "LODDistance": 0, "ExportOrder": 0})
scene_ext = dict(v["scenes"][0]["extensions"]["EXT_lslib_profile"])
scene_ext["ModelName"] = "Dummy_" + MODEL
scene_ext["BoneOrder"] = {nodes[i]["name"]: i + 1 for i in range(11)}
gltf = {
    "asset": {"version": "2.0", "generator": "tools/create_tangerine_tide_staff.py"},
    "extensionsUsed": ["EXT_lslib_profile"],
    "scene": 0,
    "scenes": [{"nodes": [0, 11], "extensions": {"EXT_lslib_profile": scene_ext}}],
    "nodes": nodes,
    "skins": [{"inverseBindMatrices": a_ibm, "joints": joints}],
    "materials": [{"name": "Dummy", "pbrMetallicRoughness": {}}],
    "meshes": [{"name": MODEL + "_Mesh", "extensions": {"EXT_lslib_profile": profile_ext},
                "primitives": [{"attributes": {"POSITION": a_pos, "NORMAL": a_nrm, "TANGENT": a_tan, "TEXCOORD_0": a_uv,
                                               "JOINTS_0": a_j, "WEIGHTS_0": a_w}, "indices": a_i, "material": 0}]}],
    "buffers": [{"uri": "WPN.bin", "byteLength": sum(len(b) for b in blobs)}],
    "bufferViews": views,
    "accessors": accessors,
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "WPN.bin").write_bytes(b"".join(blobs))
(OUT / "WPN.gltf").write_text(json.dumps(gltf, indent=1), encoding="utf-8")
report = {"verts": n_v, "tris": len(T), "length_m": round(Z_TOP - Z_BOT, 4), "radius_mm": [R_END * 1000, R_MID * 1000],
          "grip_z": GRIP, "grip_len_m": round(GRIP[1] - GRIP[0], 3), "wrap_mm": WRAP_T * 1000,
          "uv_cols": COLS, "arc_m": round(S, 4), "px_per_mm_at_2048": round(2048 / (S / COLS) / 1000, 2)}
(ROOT / "projects/tangerine-tide-staff/review").mkdir(parents=True, exist_ok=True)
(ROOT / "projects/tangerine-tide-staff/review/staff-mesh.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT", json.dumps(report))
