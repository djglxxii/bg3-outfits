"""Harlequin Body Type 2 (HUM_M), the Finery's monocle: ONE seat for Larian's HUM_M_CLT_Headwear_Monocle on every
masculine player head that wears the HUM_M mesh (human, half-elf, elf (drow use the elf heads), tiefling: 28 heads).

The game has one HUM_M visual whatever head the player chose, so the rim and lens are one rigid shape for every head
(references/accessories.md §2). This reads Larian's monocle and the 28 heads' glTF conversions directly (no workbench),
measures the rim against each head's skin, and searches one rigid move of rim and lens (an offset, and at most a small
tilt about the lens centre) that keeps the rim out of every head's skin without floating it off any.

  tools\\bin\\blender.cmd --background --python-exit-code 1 --python tools/seat_harlequin_m_monocle.py
      -- [--json=<file>] [--at=dx,dy,dz,pitch,yaw]   (mm and degrees: measure one seat only)

Measures, per head (signed distance to the head's skin mesh, its own LOD0, mm; negative = inside):
- rim: every vertex of HUM_M_CLT_Headwear_Monocle_Mesh (ring, its two wire gallery bows and the cord lug): least (deepest
  embed), and where it lies; the share inside.
- contact ("float"): the rim's least clearance when it embeds nowhere (> 0 means it touches nothing: it floats).
  brow and cheek: the least clearance of the rim's upper and lower thirds (a monocle is held between the two).
- lens: least distance from the lens to the eyeball on its side (Eyes mesh, x < 0), signed along the lens's normal
  (positive: the lens is in front), and the eyelashes (Eyelashes mesh) the same way. Brows are painted on the head,
  not a mesh; hair, beards and horns are other visuals, not read here.

Where the numbers come from:
- HEADS: every masculine player head converted in reference/game/vanilla/monocles/heads (HUM_M 9, HEL_M 6, ELF_M 7,
  TIF_M 6). The HUM_M mesh is worn by human, half-elf, elf, drow and tiefling men.
- EMBED_MAX 2 mm, FLOAT_MAX 8 mm: the main session's targets [mine, the main session's].
- The search [mine]: offsets of 1 mm, the lens kept within X_RANGE (+-3 mm) of Larian's place across and Z_RANGE
  (8 mm lower to 3 mm higher), 0 to Y_MAX (12 mm) forward; pitch (about x, through the lens centre) and yaw (about z)
  in 2-degree steps to +-TILT_MAX (8 degrees, "at most a small tilt"); then 0.5 mm and 1 degree about the best. Read
  from a 1 mm signed-distance grid per head (trilinear, every third rim vertex; the chosen seat is then measured
  exactly on the meshes, every vertex). --dump=<npz> writes every seat searched with its four scores.
- The choice [mine]: among seats whose rim is within EMBED_SEARCH (= EMBED_MAX, 2 mm) of every head's skin and floats
  under FLOAT_MAX, first the lens centre nearest the pupils' axis (worst head, whole mm: the lens must stay over the
  eye; an earlier search that minimised the embed alone moved the lens 7 mm down, the pupils at its upper edge),
  then the least worst "hold gap" (per head, the larger of the rim's least gap at the brow (upper third) and at the
  cheek (lower third): a monocle is held between the two), in 0.5 mm steps, then the smallest move (a degree of tilt
  counted as TILT_COST, 0.3 mm). The trade-off is in the report (tradeoff_least_embed_by_float_mm); --at measures any
  other seat. 2026-12-10 result: (0.5, 7.0, -4.5) mm, pitch -7, yaw -2 (projects/harlequin/review/bt2/monocle-r1/seat.json).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "reference/game/vanilla/monocles"
MONOCLE = SRC / "HUM_M_CLT_Headwear_Monocle/HUM_M_CLT_Headwear_Monocle.gltf"
RACES = {"HUM_M": "human", "HEL_M": "half-elf", "ELF_M": "elf (and drow)", "TIF_M": "tiefling"}
EMBED_MAX, FLOAT_MAX = 2.0, 8.0
EMBED_SEARCH = EMBED_MAX   # the search keeps every head within the target
X_RANGE = (-3.0, 3.0)       # [mine]: the lens stays within 3 mm of Larian's place across
Z_RANGE = (-8.0, 3.0)       # and from 8 mm lower to 3 mm higher
Y_MAX = 12.0
TILT_MAX = 8.0
TILT_COST = 0.3             # [mine]: a degree of tilt counts as 0.3 mm of move when two seats hold alike
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(path):
    """{mesh name without the file's stem and _Mesh ("Main" for the file's own mesh): (P in the workbench's axes,
    triangles)}, LOD0 only."""
    g = json.loads(path.read_text())
    buf = (path.parent / g["buffers"][0]["uri"]).read_bytes()

    def acc(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        d, k = np.dtype(CT[a["componentType"]]), NC[a["type"]]
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        st = v.get("byteStride", d.itemsize * k)
        raw = np.frombuffer(buf, np.uint8, count=st * (a["count"] - 1) + d.itemsize * k, offset=off)
        return np.lib.stride_tricks.as_strided(raw, (a["count"], d.itemsize * k), (st, 1)).copy().reshape(-1).view(d).reshape(a["count"], k)
    out = {}
    for m in g["meshes"]:
        if "_LOD" in m["name"]:
            continue
        p = m["primitives"][0]
        P = acc(p["attributes"]["POSITION"]).astype(float)
        key = m["name"].replace(path.stem + "_", "").replace("_Mesh", "").replace("Mesh", "") or "Main"
        out[key] = (
            np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), acc(p["indices"]).reshape(-1, 3).astype(int))
    return out


def tree(P, I):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in t) for t in I], all_triangles=True)


def signed(t, pts, reach=0.05):
    out = np.full(len(pts), np.nan)
    for k, p in enumerate(pts):
        q, n, _, d = t.find_nearest(Vector(p), reach)
        if q is not None:
            out[k] = d if (Vector(p) - q).dot(n) >= 0 else -d
    return out


def rot(pitch, yaw):
    a, b = math.radians(pitch), math.radians(yaw)
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    return rz @ rx


def moved(P, c, seat):
    dx, dy, dz, pitch, yaw = seat
    return (P - c) @ rot(pitch, yaw).T + c + np.array([dx, dy, dz]) * 1e-3


M = load(MONOCLE)
RIM, LENS = M["Main"][0], M["Glass"][0]
LENS_I = M["Glass"][1]
C = LENS.mean(0)                                         # the lens centre: the pivot of any tilt
# the lens's outward normal: the mean of its triangles' normals
_n = np.cross(LENS[LENS_I[:, 1]] - LENS[LENS_I[:, 0]], LENS[LENS_I[:, 2]] - LENS[LENS_I[:, 0]]).sum(0)
NL = _n / np.linalg.norm(_n)
# rim vertices' thirds by height about the lens centre: upper (brow), lower (cheek)
_rel = RIM[:, 2] - C[2]
_r = np.abs(RIM - C)[:, [0, 2]].max(1)
UPPER, LOWER = _rel > 0.33 * (_rel.max()), _rel < 0.33 * (_rel.min())
SUB = np.arange(len(RIM))                                 # every rim vertex in the final measure
COARSE = np.arange(0, len(RIM), 3)                        # every third in the search

heads = {}
for f in sorted((SRC / "heads").glob("*/*.gltf")):
    race = f.stem[:5]
    if race not in RACES:
        continue
    H = load(f)
    E, EI = H["Eyes"]
    side = E[:, 0] < 0
    keep = np.flatnonzero(side)
    remap = -np.ones(len(E), int)
    remap[keep] = np.arange(len(keep))
    tri = EI[np.all(side[EI], 1)]
    heads[f.stem] = dict(race=race, skin=tree(*H["Main"]), eye=tree(E[keep], remap[tri]),
                         eye_c=(E[keep].max(0) + E[keep].min(0)) / 2,
                         lash=tree(*H["Eyelashes"]), lashP=H["Eyelashes"][0], eyeP=E[keep])
print("OUT heads", {r: sum(1 for h in heads.values() if h["race"] == r) for r in RACES}, flush=True)


def lens_gap(t, P, lens, pts=None):
    """Least distance (mm) between the lens and the mesh `t` (or points `pts`), signed by the lens normal: positive
    where the mesh lies behind the lens."""
    best = 1e9
    for p in lens:
        q, n, _, d = t.find_nearest(Vector(p), 0.06)
        if q is None:
            continue
        s = d if np.dot(np.array(p) - np.array(q), NL) >= 0 else -d
        best = min(best, s)
    return best * 1e3


def score(seat, idx=COARSE, detail=False):
    P = moved(RIM, C, seat)[idx]
    rows = {}
    for name, h in heads.items():
        s = signed(h["skin"], P) * 1e3
        lo = float(np.nanmin(s))
        row = dict(race=h["race"], embed=max(0.0, -lo), float=max(0.0, lo), least=lo)
        if detail:
            k = int(np.nanargmin(s))
            row.update(median=float(np.nanmedian(s)), inside_share=round(float((s < 0).mean()), 3),
                       least_at_mm=[round(float(v), 1) for v in (P[k] - C) * 1e3],
                       brow=float(np.nanmin(s[UPPER[idx]])), cheek=float(np.nanmin(s[LOWER[idx]])))
            L = moved(LENS, C, seat)
            nl = rot(seat[3], seat[4]) @ NL
            c = C + np.array(seat[:3]) * 1e-3
            row["lens_to_eyeball"] = round(lens_gap(h["eye"], None, L), 1)
            row["lens_to_lashes"] = round(lens_gap(h["lash"], None, L), 1)
            ahead = (h["lashP"] - c) @ nl
            front = ((L - c) @ nl).min()
            radial = np.linalg.norm((h["lashP"] - c) - np.outer(ahead, nl), axis=1)
            rl = np.linalg.norm((L - c) - np.outer((L - c) @ nl, nl), axis=1).max()
            row["lashes_past_lens_back"] = int(((ahead > front) & (radial < rl)).sum())
            ec = (h["eyeP"].max(0) + h["eyeP"].min(0)) / 2
            row["eye_centre_to_lens_centre"] = round(float(np.linalg.norm(ec - c)) * 1e3, 1)
            rel = (c - ec)                                 # the lens centre off the eye's forward axis (+y), in mm
            row["lens_off_eye_axis"] = round(float(np.hypot(rel[0], rel[2])) * 1e3, 1)
            row["lens_off_eye_xz_mm"] = [round(float(rel[0]) * 1e3, 1), round(float(rel[2]) * 1e3, 1)]
        rows[name] = row
    return rows


# the search reads each head's signed distance from a grid (GRID_MM) over the box the moved rim can reach, trilinear;
# the chosen seat is then measured exactly on the meshes (score(..., detail=True))
GRID_MM = 1.0
LO = RIM.min(0) - 0.014
HI = RIM.max(0) + 0.014


def build_grid(t):
    h = GRID_MM * 1e-3
    xs, ys, zs = (np.arange(LO[i], HI[i] + h, h) for i in range(3))
    G = np.empty((len(xs), len(ys), len(zs)))
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            for k, z in enumerate(zs):
                q, n, _, d = t.find_nearest(Vector((x, y, z)), 0.04)
                if q is None:
                    G[i, j, k] = 0.04
                else:
                    G[i, j, k] = d if (Vector((x, y, z)) - q).dot(n) >= 0 else -d
    return G


def sample(G, P):
    h = GRID_MM * 1e-3
    f = (P - LO) / h
    i0 = np.clip(np.floor(f).astype(int), 0, np.array(G.shape) - 2)
    w = np.clip(f - i0, 0, 1)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                wt = (w[:, 0] if a else 1 - w[:, 0]) * (w[:, 1] if b else 1 - w[:, 1]) * (w[:, 2] if c else 1 - w[:, 2])
                out = out + wt * G[i0[:, 0] + a, i0[:, 1] + b, i0[:, 2] + c]
    return out


def fast(seat, idx=None):
    """(worst embed, worst float, worst hold) over the heads, mm, from the grids. hold: per head the larger of the rim's
    least gap at the brow (upper third) and at the cheek (lower third): a monocle is held by both."""
    idx = COARSE if idx is None else idx
    P = moved(RIM, C, seat)[idx]
    up, low = UPPER[idx], LOWER[idx]
    E = F = H = -1e9
    for h in heads.values():
        s = sample(h["grid"], P) * 1e3
        lo = s.min()
        E, F = max(E, -lo), max(F, lo)
        H = max(H, max(s[up].min(), s[low].min()))
    c = C + np.array(seat[:3]) * 1e-3                      # a tilt turns about the lens centre: it stays put
    off = max(float(np.hypot(*(c - h["eye_c"])[[0, 2]])) for h in heads.values()) * 1e3
    return float(max(0.0, E)), float(max(0.0, F)), float(H), off


def worst(rows):
    return max(r["embed"] for r in rows.values()), max(r["float"] for r in rows.values())


def by_race(rows):
    out = {}
    for r in RACES:
        sel = [v for v in rows.values() if v["race"] == r]
        if not sel:
            continue
        e = dict(heads=len(sel), worst_embed_mm=round(max(v["embed"] for v in sel), 1),
                 worst_float_mm=round(max(v["float"] for v in sel), 1))
        if "brow" in sel[0]:
            e["worst_hold_gap_mm"] = round(max(max(v["brow"], v["cheek"]) for v in sel), 1)
            e["lens_centre_off_pupil_axis_mm"] = [min(v["lens_off_eye_axis"] for v in sel), max(v["lens_off_eye_axis"] for v in sel)]
        if "median" in sel[0]:
            e.update(median_clearance_mm=round(float(np.median([v["median"] for v in sel])), 1),
                     heads_embedding=sum(v["embed"] > 0 for v in sel),
                     brow_gap_mm=[round(min(v["brow"] for v in sel), 1), round(max(v["brow"] for v in sel), 1)],
                     cheek_gap_mm=[round(min(v["cheek"] for v in sel), 1), round(max(v["cheek"] for v in sel), 1)],
                     lens_to_eyeball_mm=[min(v["lens_to_eyeball"] for v in sel), max(v["lens_to_eyeball"] for v in sel)],
                     lens_to_lashes_mm=[min(v["lens_to_lashes"] for v in sel), max(v["lens_to_lashes"] for v in sel)],
                     lash_vertices_past_lens_back=max(v["lashes_past_lens_back"] for v in sel))
        out[RACES[r]] = e
    return out


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
out = Path(opt.get("json", ROOT / "projects/harlequin/review/bt2/monocle-r1/seat.json"))
report = dict(monocle=str(MONOCLE.relative_to(ROOT)).replace("\\", "/"), lens_centre_m=[round(float(v), 4) for v in C],
              lens_normal=[round(float(v), 3) for v in NL], targets_mm=dict(embed_max=EMBED_MAX, float_max=FLOAT_MAX),
              heads=len(heads))
zero = (0, 0, 0, 0, 0)
base = score(zero, SUB, detail=True)
report["before"] = dict(by_race=by_race(base), heads=base)
print("OUT before", json.dumps(report["before"]["by_race"], indent=1), flush=True)

if "at" in opt:
    seat = tuple(float(v) for v in opt["at"].split(","))
else:
    import time
    t0 = time.time()
    for h in heads.values():
        h["grid"] = build_grid(h["skin"])
    print("OUT grids %.0fs" % (time.time() - t0), flush=True)
    print("OUT grid vs exact at Larian's seat (embed, float):", fast(zero, SUB)[:2], worst(score(zero, SUB)), flush=True)
    tried = []

    def search(xs, ys, zs, pitches, yaws):
        for pitch in pitches:
            for yaw in yaws:
                for dx in xs:
                    for dy in ys:
                        for dz in zs:
                            s = (float(dx), float(dy), float(dz), float(pitch), float(yaw))
                            tried.append((s, *fast(s)))

    def cost(s):
        return float(np.linalg.norm(s[:3])) + TILT_COST * (abs(s[3]) + abs(s[4]))

    def pick(rows):
        ok = [r for r in rows if r[1] <= EMBED_SEARCH and r[2] <= FLOAT_MAX]
        if not ok:
            return None
        return min(ok, key=lambda r: (round(r[4]), round(r[3] * 2) / 2, cost(r[0])))

    search(np.arange(X_RANGE[0], X_RANGE[1] + 1e-9, 1.0), np.arange(0, Y_MAX + 1e-9, 1.0),
           np.arange(Z_RANGE[0], Z_RANGE[1] + 1e-9, 1.0), np.arange(-TILT_MAX, TILT_MAX + 1e-9, 2.0),
           np.arange(-TILT_MAX, TILT_MAX + 1e-9, 2.0))
    if "dump" in opt:
        np.savez_compressed(opt["dump"], seats=np.array([r[0] for r in tried]), scores=np.array([r[1:] for r in tried]))
    best = pick(tried)
    print("OUT coarse", len(tried), "seats %.0fs" % (time.time() - t0), best, flush=True)
    if best is None:
        best = min(tried, key=lambda r: (r[1], r[2]))
        print("OUT no seat meets the search's limits; the least embed:", best, flush=True)
    s1 = best[0]
    n0 = len(tried)
    h = np.arange(-1.0, 1.0 + 1e-9, 0.5)
    search(np.clip(s1[0] + h, *X_RANGE), np.clip(s1[1] + h, 0, None), np.clip(s1[2] + h, *Z_RANGE),
           s1[3] + np.array([-1.0, 0, 1.0]), s1[4] + np.array([-1.0, 0, 1.0]))
    best = pick(tried[n0:]) or best
    seat = best[0]
    # the trade-off, Larian's tilt and the chosen limits: the least worst embed for each worst float (1 mm bins)
    front = {}
    for s, e, f, hold, off in tried:
        k = int(math.ceil(f))
        if k not in front or e < front[k][0]:
            front[k] = (round(e, 2), round(f, 2), round(hold, 2), round(off, 1), [round(float(v), 2) for v in s])
    report["tradeoff_least_embed_by_float_mm"] = {str(k): front[k] for k in sorted(front)}
    report["search"] = dict(seats=len(tried), x_range_mm=X_RANGE, z_range_mm=Z_RANGE, y_max_mm=Y_MAX, tilt_max_deg=TILT_MAX,
                            embed_limit_mm=EMBED_SEARCH, float_limit_mm=FLOAT_MAX, tilt_cost_mm_per_deg=TILT_COST,
                            rule="least worst lens-off-pupil (1 mm steps), then the least worst hold gap (0.5 mm steps), then the "
                                 "smallest move, among seats within the limits")
seat = tuple(float(v) for v in seat)
after = score(seat, SUB, detail=True)
report["seat"] = dict(offset_mm=[round(v, 2) for v in seat[:3]], pitch_deg=seat[3], yaw_deg=seat[4],
                      pivot="the lens centre", axes="workbench: +x his left, +y forward, z up; pitch about x, yaw about z")
report["after"] = dict(by_race=by_race(after), heads=after)
report["meets_targets"] = all(v["embed"] <= EMBED_MAX and v["float"] <= FLOAT_MAX for v in after.values())
print("OUT seat", json.dumps(report["seat"]), flush=True)
print("OUT after", json.dumps(report["after"]["by_race"], indent=1), flush=True)
print("OUT meets targets", report["meets_targets"])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("WROTE", out)
