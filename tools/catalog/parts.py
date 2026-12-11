"""Parts: each drawn mesh of a visual split into candidate parts (belt, bow, cuff ...), measured, and rendered one
image per part plus one sheet per visual. Names are left null: a separate naming pass fills them.

Called by run.py after a visual is done (reads its facts.json, the DAE bundle and the per-vertex measures that
render_sheet.py saved). Writes catalog/<mod>/<visual>/parts/{parts.json, <nn>.png, sheet.png}.

Segmentation, in order:
 1. connected components of the mesh's triangles after welding vertices that share a position (UV seams split them);
 2. a component holding over 60% of a mesh above 3,000 triangles is split by UV islands, unless it is a
    welded band (under 30 cm across and its thinnest side under 30% of its longest: a circlet, a garter), which stays
    whole (triangles that share an
    edge with the same UVs on both ends); UV islands under 80 triangles join the neighbouring island they share
    the most edges with; if that leaves one island the component stays whole with "fused": true;
 3. parts under 15 triangles or 2 cm join the nearest larger part of the same mesh;
 4. mirror twins across x = 0 (centroids mirrored within 1.5 cm, bounding-box sizes within 5% or 5 mm, surface area
    within 5%; triangle counts may differ) become one part with "mirrored_pair": true;
 5. above 25 parts: repeated small parts (3 or more with triangle counts within 5% and sizes within 15%) become one
    part with "count" and "group": "repeat"; then the smallest part joins a part of the same mesh it touches (within
    3 mm; "group": "touching"), else its nearest part of the same mesh ("group": "nearest"), until 25 remain.
    Every part lists its "members" (the components it was built from).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CATALOG, DYE_CONES, ROOT, WORK, log, read_json, run, safe_name, write_json, BLENDER_CMD  # noqa: E402

MAX_PARTS = 25
NAME_FIELDS = {"name": None, "type": None, "also": None, "features": None,
               "construction": {"held_by": None, "edges": None, "ends": None, "closure": None, "modelled": None,
                                "in_normal_map": None, "in_colour_only": None},
               "notes": None, "reference_value": None}

# Body zone from a vertex's dominant bone (BG3 skeleton names). Hip_L/R is the thigh bone's root joint, Knee_L/R
# drives the shin, Shoulder_L/R the upper arm, Elbow_L/R the forearm; Spine2 and above the chest or upper back,
# split by which side of the body's midplane (game z = 0) the part's centroid is on.
ZONES = [("head", ("head", "jaw", "eye", "brow", "lip", "cheek", "nose", "ear", "tongue", "hair")),
         ("neck", ("neck",)),
         ("hand", ("wrist", "hand", "thumb", "index", "middle", "ring", "pinky", "finger")),
         ("forearm", ("elbow",)),
         ("upper arm", ("shoulder",)),
         ("shoulders", ("scapula", "clavicle")),
         ("foot", ("ankle", "toe", "foot", "heel")),
         ("knee/shin", ("knee",)),
         ("thigh", ("hip_l", "hip_r", "thigh")),
         ("chest", ("spine2", "spine3", "chest", "breast")),
         ("waist", ("spine1",)),
         ("hips", ("root", "pelvis", "hip", "butt", "dummy"))]


def zone_of(bone):
    b = bone.lower()
    for z, keys in ZONES:
        if any(k in b for k in keys):
            return z
    return "other"


class UF:
    def __init__(self, n):
        self.p = np.arange(n)

    def find(self, a):
        p = self.p
        r = a
        while p[r] != r:
            r = p[r]
        while p[a] != r:
            p[a], a = r, p[a]
        return r

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def weld(P):
    key = np.round(P * 2000).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    return inv.ravel()


def components(T, inv):
    W = inv[T]
    uf = UF(inv.max() + 1)
    for a, b, c in W:
        uf.union(a, b)
        uf.union(a, c)
    root = np.array([uf.find(x) for x in W[:, 0]])
    return [np.where(root == r)[0] for r in np.unique(root)]


def uv_islands(tris, T, inv, uv):
    """Groups of the given triangles connected across edges whose UVs agree at both ends."""
    W = inv[T]
    UVk = np.round(uv.reshape(-1, 3, 2) * 4096).astype(np.int64)
    loc = {t: i for i, t in enumerate(tris)}
    uf = UF(len(tris))
    edges = {}
    geo = {}
    for i, t in enumerate(tris):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            va, vb = W[t, a], W[t, b]
            ua, ub = tuple(UVk[t, a]), tuple(UVk[t, b])
            if va > vb:
                va, vb, ua, ub = vb, va, ub, ua
            k = (va, vb, ua, ub)
            if k in edges:
                uf.union(edges[k], i)
            else:
                edges[k] = i
            geo.setdefault((va, vb), []).append(i)
    root = np.array([uf.find(i) for i in range(len(tris))])
    isl = {r: list(np.where(root == r)[0]) for r in np.unique(root)}
    # merge small islands into the neighbour they share most geometric edges with
    changed = True
    while changed:
        changed = False
        owner = np.empty(len(tris), int)
        for r, mem in isl.items():
            owner[mem] = r
        for r in sorted(isl, key=lambda r: len(isl[r])):
            if len(isl[r]) >= 80 or len(isl) == 1:
                continue
            counts = {}
            for (va, vb), ts in geo.items():
                own = {owner[t] for t in ts}
                if r in own and len(own) > 1:
                    for o in own - {r}:
                        counts[o] = counts.get(o, 0) + 1
            if counts:
                tgt = max(counts, key=counts.get)
                isl[tgt].extend(isl.pop(r))
                changed = True
                break
    return [tris[np.array(m)] for m in isl.values()]


def subsample(X, n=500):
    return X if len(X) <= n else X[np.linspace(0, len(X) - 1, n).astype(int)]


def min_dist(A, B):
    A, B = subsample(A), subsample(B)
    d = np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(-1))
    return float(d.min())


def segment(meshes_data):
    """meshes_data: list of (mesh_index, P, T, uv). Returns parts as dicts with mesh, tris and flags."""
    parts = []
    for k, P, T, uv in meshes_data:
        inv = weld(P)
        comps = components(T, inv)
        F = len(T)
        for c in comps:
            ext_c = np.sort(np.ptp(P[np.unique(T[c])], 0))
            band = ext_c[2] < 0.30 and ext_c[0] < 0.3 * ext_c[2]     # a welded ring or band: circlet, garter
            if F > 3000 and len(c) > 0.6 * F and uv is not None and not band:
                isl = uv_islands(c, T, inv, uv)
                if len(isl) > 1:
                    for s in isl:
                        parts.append({"mesh": k, "tris": s, "separable": False, "fused": False, "split_by": "uv island"})
                    continue
                parts.append({"mesh": k, "tris": c, "separable": True, "fused": True, "split_by": None})
            else:
                parts.append({"mesh": k, "tris": c, "separable": True, "fused": False, "split_by": None})
    pos = {k: P for k, P, T, uv in meshes_data}
    tri = {k: T for k, P, T, uv in meshes_data}

    def pts(p):
        return pos[p["mesh"]][np.unique(tri[p["mesh"]][p["tris"]])]

    def ext(p):
        q = pts(p)
        return float(np.ptp(q, axis=0).max())

    # tiny parts join the nearest larger part of the same mesh
    changed = True
    while changed:
        changed = False
        for p in sorted(parts, key=lambda p: len(p["tris"])):
            if len(p["tris"]) >= 15 and ext(p) >= 0.02:
                continue
            cands = [q for q in parts if q is not p and q["mesh"] == p["mesh"] and len(q["tris"]) > len(p["tris"])]
            if not cands:
                continue
            q = min(cands, key=lambda q: min_dist(pts(p), pts(q)))
            q["tris"] = np.concatenate([q["tris"], p["tris"]])
            q["absorbed_small"] = q.get("absorbed_small", 0) + 1
            parts = [x for x in parts if x is not p]
            changed = True
            break
    parts = intertwine(parts, pos, tri)
    # mirror twins: same mesh, centroids mirrored across x = 0 within 1.5 cm, bounding-box sizes within 5% (or 5 mm)
    # and surface area within 5%; triangle counts may differ (a stocking with and without its heart band)
    def area(p):
        P, T = pos[p["mesh"]], tri[p["mesh"]][p["tris"]]
        return float(0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1).sum())

    def size3(p):
        return np.ptp(pts(p), axis=0)

    for p in parts:
        p.setdefault("members", [{"triangles": int(len(p["tris"])),
                                   "centroid_game_cm": [round(float(x) * 100, 1) for x in pts(p).mean(0)]}])
    used = set()
    out = []
    cent = [pts(p).mean(0) for p in parts]
    sz = [size3(p) for p in parts]
    ar = [area(p) for p in parts]
    for i, p in enumerate(parts):
        if i in used:
            continue
        for j in range(i + 1, len(parts)):
            if j in used or parts[j]["mesh"] != p["mesh"]:
                continue
            a, b = cent[i], cent[j]
            if abs(a[0]) > 0.015 and abs(a[0] + b[0]) < 0.015 and np.abs(a[1:] - b[1:]).max() < 0.015 \
                    and np.all(np.abs(sz[i] - sz[j]) <= np.maximum(0.05 * np.maximum(sz[i], sz[j]), 0.005)) \
                    and abs(ar[i] - ar[j]) <= 0.05 * max(ar[i], ar[j]):
                p = {**p, "tris": np.concatenate([p["tris"], parts[j]["tris"]]), "mirrored_pair": True,
                     "members": p["members"] + parts[j]["members"]}
                used.add(j)
                break
        out.append(p)
    parts = out
    # repeated small parts (3 or more alike) first, then down to MAX_PARTS by merging the smallest part into a part
    # of the same mesh it touches (within 3 mm), else into its nearest part of the same mesh; merged parts are "group"
    if len(parts) > MAX_PARTS:
        groups = []
        for p in sorted(parts, key=lambda p: len(p["tris"])):
            e = ext(p)
            for g in groups:
                q = g[0]
                if q["mesh"] == p["mesh"] and abs(len(q["tris"]) - len(p["tris"])) <= 0.05 * len(q["tris"]) \
                        and abs(ext(q) - e) <= 0.15 * ext(q):
                    g.append(p)
                    break
            else:
                groups.append([p])
        parts = []
        for g in groups:
            if len(g) >= 3:
                parts.append({**g[0], "tris": np.concatenate([x["tris"] for x in g]), "count": len(g),
                              "separable": all(x["separable"] for x in g), "group": "repeat",
                              "members": sum((x["members"] for x in g), [])})
            else:
                parts.extend(g)
    while len(parts) > MAX_PARTS:
        merged = False
        for p in sorted(parts, key=lambda p: len(p["tris"])):
            cands = [q for q in parts if q is not p and q["mesh"] == p["mesh"]]
            if not cands:
                continue
            d = {id(q): min_dist(pts(p), pts(q)) for q in cands}
            touching = [q for q in cands if d[id(q)] < 0.003]
            q = min(touching or cands, key=lambda q: d[id(q)])
            q["tris"] = np.concatenate([q["tris"], p["tris"]])
            q["members"] = q["members"] + p["members"]
            if q.get("group") != "intertwined":
                q["group"] = "touching" if touching else "nearest"
            q["separable"] = q["separable"] and p["separable"]
            parts = [x for x in parts if x is not p]
            merged = True
            break
        if not merged:
            break
    parts.sort(key=lambda p: (-pts(p)[:, 1].mean()))      # top (game y) first
    return parts


def strand(P, T):
    """(length, tube thickness): length is the longest bounding-box side, thickness = surface area / (pi x length),
    which is about the diameter of a tube (a curved cord's bounding box says nothing about how thick it is)."""
    L = float(np.ptp(P[np.unique(T)], 0).max())
    A = float(0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1).sum())
    return L, A / (np.pi * max(L, 1e-6))


def boundary_points(P, T):
    W = weld(P)
    e = np.sort(np.concatenate([W[T][:, [0, 1]], W[T][:, [1, 2]], W[T][:, [2, 0]]]), axis=1)
    u, c = np.unique(e, axis=0, return_counts=True)
    first = {}
    for vi, w in enumerate(W):
        first.setdefault(w, vi)
    ids = np.unique(u[c == 1].ravel())
    return P[[first[w] for w in ids]] if len(ids) else np.zeros((0, 3))


def near_share(a, B, r=0.005):
    near = np.zeros(len(a), bool)
    for i in range(0, len(B), 4000):
        near |= np.sqrt(((a[:, None, :] - B[None, i:i + 4000, :]) ** 2).sum(-1)).min(1) < r
    return near


def intertwined(pa, pb, seams=False):
    """Two pieces of one mesh are one braided or woven object when:
     - the smaller is a strand (at least 4 cm long and 5 times longer than its tube thickness, see strand());
     - their bounding boxes overlap by more than half the smaller box's volume;
     - at least 70% of the smaller one's vertices (up to 300 sampled) lie within 5 mm of the other's vertices;
     - and fewer than half of those near vertices sit within 5 mm of the larger one's open edge (a trim sewn along a
       hem or edge runs beside it; braided strands wrap round each other, away from any edge).
    UV-island pieces of one welded mesh (the Eternal braids, garters and circlet are single meshes cut by UV islands)
    are tested with seams=True: their open edges are the UV seams they share, so the edge test is skipped, 50% of
    the smaller one's vertices within 5 mm is enough, both pieces must be strands, and 30% of the larger one's
    vertices must also be within 5 mm of the smaller (a strap and its UV-cut end piece meet only at the cut). A pendant on a cord or a bow on a belt touches only where it hangs and fails the 70% test; a ring linked
    through a buckle is short and compact and fails the strand test."""
    (A, TA), (B, TB) = pa, pb
    if len(np.unique(TA)) > len(np.unique(TB)):
        (A, TA), (B, TB) = (B, TB), (A, TA)
    L, t = strand(A, TA)
    if L < 0.04 or L < 5 * t:
        return False
    if seams:
        Lb, tb = strand(B, TB)
        if Lb < 0.04 or Lb < 5 * tb:
            return False             # both UV-island pieces must be strands (a panel and its trim are not)
    PA_, PB_ = A[np.unique(TA)], B[np.unique(TB)]
    lo, hi = np.maximum(PA_.min(0), PB_.min(0)), np.minimum(PA_.max(0), PB_.max(0))
    if np.any(hi <= lo):
        return False
    if np.prod(np.maximum(hi - lo, 1e-3)) < 0.5 * min(np.prod(np.maximum(np.ptp(PA_, 0), 1e-3)),
                                                      np.prod(np.maximum(np.ptp(PB_, 0), 1e-3))):
        return False
    a = PA_[np.linspace(0, len(PA_) - 1, min(300, len(PA_))).astype(int)]
    near = near_share(a, PB_)
    if near.mean() < (0.5 if seams else 0.7):
        return False
    if seams:
        b = PB_[np.linspace(0, len(PB_) - 1, min(300, len(PB_))).astype(int)]
        return bool(near_share(b, PA_).mean() >= 0.3)   # braided strands are near each other both ways
    edge = boundary_points(B, TB)
    if len(edge) and near_share(a[near], edge).mean() >= 0.5:
        return False
    return True


def intertwine(parts, pos, tri):
    n = len(parts)
    if n < 2:
        return parts
    geo = [(pos[p["mesh"]], tri[p["mesh"]][p["tris"]]) for p in parts]
    uf = UF(n)
    for i in range(n):
        for j in range(i + 1, n):
            seams = parts[i].get("split_by") == "uv island" and parts[j].get("split_by") == "uv island"
            if parts[i]["mesh"] == parts[j]["mesh"] and intertwined(geo[i], geo[j], seams):
                uf.union(i, j)
    groups = {}
    for i in range(n):
        groups.setdefault(uf.find(i), []).append(i)
    out = []
    for g in groups.values():
        if len(g) == 1:
            out.append(parts[g[0]])
            continue
        mem = [{"triangles": int(len(parts[i]["tris"])),
                "centroid_game_cm": [round(float(x) * 100, 1) for x in geo[i][0][np.unique(geo[i][1])].mean(0)]} for i in g]
        out.append({**parts[g[0]], "tris": np.concatenate([parts[i]["tris"] for i in g]), "group": "intertwined",
                    "members": mem, "separable": all(parts[i]["separable"] for i in g)})
    return out


def cone_of(rgb):
    best, bw = None, 0.0
    for name, ref in DYE_CONES.items():
        w = max(0.0, 1 - 4 * float(np.linalg.norm(np.array(rgb) - np.array(ref))) / np.sqrt(3))
        if w > bw:
            best, bw = name, w
    return best if bw >= 0.5 else "between cones"


def _data(meshes, npz):
    data = []
    for k, m in enumerate(meshes):
        if m["object_id"] is None or m.get("skin_piece") or m.get("cloth_physics_proxy"):
            continue
        uv = npz[f"m{k}_corner_uv0"] if f"m{k}_corner_uv0" in npz else None
        data.append((k, npz[f"m{k}_positions"].astype(np.float64), npz[f"m{k}_tris"], uv))
    return data


def prepare(name: str, meshes: list, npz_path: str, mod_key: str) -> dict | None:
    """Segments before Blender runs; returns the job's "parts" block (render_parts.py) or None when nothing to split."""
    npz = np.load(npz_path)
    data = _data(meshes, npz)
    if not data:
        return None
    parts = segment(data)
    pos = {k: P for k, P, T, uv in data}
    tri = {k: T for k, P, T, uv in data}
    tdir = WORK / mod_key / "tiles" / safe_name(name)
    tdir.mkdir(parents=True, exist_ok=True)
    arrays, entries = {}, []
    for n, p in enumerate(parts, 1):
        k, S = p["mesh"], p["tris"]
        arrays[f"p{n}"] = S
        shoot = S
        if p.get("mirrored_pair"):
            # one side only: the half on her right (game x > 0)
            cx = pos[k][tri[k][S]].mean(1)[:, 0]
            shoot = S[cx > 0] if (cx > 0).any() else S
        arrays[f"s{n}"] = shoot
        entries.append({"n": n, "mesh_index": k})
    np.savez_compressed(tdir / "parts_tris.npz", **arrays)
    pickle_path = tdir / "parts_seg.npz"
    np.savez_compressed(pickle_path, meta=np.array(json.dumps([{kk: v for kk, v in p.items() if kk != "tris"} for p in parts])))
    return {"parts_tris": str(tdir / "parts_tris.npz"), "parts": entries,
            "parts_out_dir": str(tdir / "parts"), "parts_result": str(tdir / "parts" / "result.json")}


def height_zone(c, H=None):
    """Body zone from the centroid's height (game y, metres) on the HUM_F body, the bands set from the body's own
    region codes (feet top 0.10, shins top 0.37, knees top 0.54, thighs top 1.135, torso top 1.53, body top 1.573:
    the body mesh has no head); arms by distance from the midline (|x| > 19 cm above 1.0 m)."""
    y = c[1]
    if abs(c[0]) > 0.19 and y > 1.0:
        return "arm"
    for z, lo in (("head", 1.60), ("neck", 1.50), ("chest", 1.30), ("waist", 1.13), ("hips", 0.98), ("thigh", 0.54),
                  ("knee", 0.37), ("shin", 0.10)):
        if y >= lo:
            return ("upper back" if c[2] > 0 else "chest") if z == "chest" else z
    return "foot"


ORDER = ["foot", "shin", "knee", "thigh", "hips", "waist", "chest", "neck", "head"]
ARM = {"upper arm", "forearm", "hand", "shoulders", "arm"}


def do_parts(vdir: Path, facts: dict, mod_key: str, block: dict | None) -> list[dict]:
    """After Blender: measured facts per part, part images, the parts sheet. names.json is created once and never
    rewritten here."""
    t0 = time.time()
    pdir = vdir / "parts"
    pdir.mkdir(parents=True, exist_ok=True)
    for f in pdir.glob("*"):
        if f.name != "names.json":
            f.unlink()
    name = facts["visual"]["name"]
    work = WORK / mod_key
    stem = Path(facts["visual"]["gr2"]["used"]).stem
    npz = np.load(work / "dae" / f"{stem}.npz")
    bundle = read_json(work / "dae" / f"{stem}.json")
    pv_path = work / "tiles" / safe_name(name) / "pervertex.npz"
    pv = np.load(pv_path) if pv_path.is_file() else {}
    mats = {m["uuid"]: m for m in facts["materials"]}
    if block is None:
        write_json(pdir / "parts.json", {"visual": name, "parts": [], "why": "no drawn mesh other than skin or proxies"})
        return []
    data = _data(facts["meshes"], npz)
    tris_npz = np.load(block["parts_tris"])
    meta = json.loads(str(np.load(Path(block["parts_tris"]).with_name("parts_seg.npz"))["meta"]))
    parts = [{**m_, "tris": tris_npz[f"p{n}"]} for n, m_ in enumerate(meta, 1)]
    H = float(np.load(WORK / "body_HUM_F.npz")["positions"][:, 1].max())
    pos = {k: P for k, P, T, uv in data}
    tri = {k: T for k, P, T, uv in data}
    uvs = {k: uv for k, P, T, uv in data}
    msk_cache = {}
    recs = []
    for n, p in enumerate(parts, 1):
        k = p["mesh"]
        m = facts["meshes"][k]
        P, T = pos[k], tri[k]
        S = p["tris"]
        vids = np.unique(T[S])
        Q = P[vids]
        lo, hi = Q.min(0), Q.max(0)
        c = Q.mean(0)
        names = bundle["meshes"][k].get("joint_names") or []
        dom = npz[f"m{k}_dom_bone"][vids] if f"m{k}_dom_bone" in npz else None
        bone_counts = {}
        if dom is not None and names:
            for b, cnt in zip(*np.unique(dom[dom >= 0], return_counts=True)):
                bone_counts[names[b]] = int(cnt)
        zc = {}
        for b, cnt in bone_counts.items():
            z = zone_of(b)
            if z == "chest" and c[2] > 0:
                z = "upper back"
            if z == "knee/shin":
                z = "knee" if 0.36 <= c[1] <= 0.56 else "shin"
            zc[z] = zc.get(z, 0) + cnt
        bone_zone = max(zc, key=zc.get) if zc else None
        hz = height_zone(c, H)
        zone, zone_from = bone_zone, "bones"
        if bone_zone is None:
            zone, zone_from = hz, "height (no bones)"
        elif bone_zone not in ARM and hz != "arm":
            bz = "chest" if bone_zone == "upper back" else bone_zone
            hzz = "chest" if hz == "upper back" else hz
            if bz not in ORDER or abs(ORDER.index(bz) - ORDER.index(hzz)) > 1 or (hzz in ("neck", "head") and bz != hzz):
                zone, zone_from = hz, "height (bones disagree)"
        infl = npz[f"m{k}_infl"][vids] if f"m{k}_infl" in npz else None
        red = npz[f"m{k}_corner_red"].reshape(-1, 3)[S].ravel() if f"m{k}_corner_red" in npz else None
        dist = pv[f"{k}_dist"] if f"{k}_dist" in pv else None
        hit = pv[f"{k}_hit"] if f"{k}_hit" in pv else None
        W = weld(P)
        e = np.sort(np.concatenate([W[T[S]][:, [0, 1]], W[T[S]][:, [1, 2]], W[T[S]][:, [2, 0]]]), axis=1)
        _, ec = np.unique(e, axis=0, return_counts=True)
        boundary = int((ec == 1).sum())
        # UV area, 3D area, dye shares
        A3 = 0.5 * np.linalg.norm(np.cross(P[T[S][:, 1]] - P[T[S][:, 0]], P[T[S][:, 2]] - P[T[S][:, 0]]), axis=1)
        uv = uvs[k]
        mrec = mats.get(m["material_uuid"]) or {}
        tex = {t.get("parameter"): t for t in mrec.get("textures", []) if t.get("width")}
        dye_share, density = None, None
        if uv is not None:
            U = uv.reshape(-1, 3, 2)[S]
            Auv = 0.5 * np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0]) * (U[:, 1, 1] - U[:, 0, 1]))
            density = {}
            for key, label in (("basecolor", "BM"), ("normalmap", "NM")):
                if key in tex and A3.sum() > 0:
                    density[label] = round(float(np.sqrt(Auv.sum() * tex[key]["width"] * tex[key]["height"] / A3.sum())), 1)
            if "MSKColor" in tex and tex["MSKColor"].get("png"):
                mp = tex["MSKColor"]["png"]
                if mp not in msk_cache:
                    msk_cache[mp] = np.asarray(Image.open(mp).convert("RGB"), dtype=np.float32) / 255
                im = msk_cache[mp]
                cu = U.mean(1)
                px = np.clip((cu[:, 0] % 1.0) * im.shape[1], 0, im.shape[1] - 1).astype(int)
                py = np.clip(((1.0 - cu[:, 1]) % 1.0) * im.shape[0], 0, im.shape[0] - 1).astype(int)
                dye_share = {}
                tot = Auv.sum() or 1
                for (x, y), a in zip(zip(px, py), Auv):
                    cn = cone_of(im[y, x])
                    dye_share[cn] = dye_share.get(cn, 0) + a / tot
                dye_share = {kk: round(float(v), 3) for kk, v in sorted(dye_share.items(), key=lambda kv: -kv[1]) if v >= 0.005}
        # x > 0 is her right in the bundles (convert.py mirrors Divine's x; Knee_R at x = +0.099)
        side = "pair" if p.get("mirrored_pair") else ("centre" if abs(c[0]) < 0.02 else ("her right" if c[0] > 0 else "her left"))
        bone_side = side_of_bones(bone_counts)
        side_check = None
        if bone_side and side in ("her left", "her right"):
            side_check = "agrees with bones" if bone_side == side else "disagrees with bones"
            if bone_side != side:
                log(f"   WARNING {name}#{n:02d}: side '{side}' disagrees with its bones ({bone_side})")
        rec = {"id": f"{name}#{n:02d}", "n": n, "mesh": m["name"], "mesh_index": k,
               "triangles": int(len(S)), "vertices": int(len(vids)),
               "bbox_game_m": {"min": [round(float(x), 4) for x in lo], "max": [round(float(x), 4) for x in hi]},
               "size_cm": [round(float(x) * 100, 1) for x in hi - lo],
               "z_range_m": [round(float(lo[1]), 3), round(float(hi[1]), 3)],
               "side": side, "side_check": side_check, "layer": m["name"], "body_zone": zone, "body_zone_from": zone_from,
               "bone_zone": bone_zone, "height_zone": hz, "zone_votes": zc,
               "bones": dict(sorted(bone_counts.items(), key=lambda kv: -kv[1])[:8]),
               "max_influences": int(infl.max()) if infl is not None and len(infl) else None,
               "rigid": bool(infl.max() <= 1) if infl is not None and len(infl) else None,
               "cloth": bool(m.get("cloth_flag")),
               "colour_red": None if red is None else {"share_nonzero": round(float((red > 0.002).mean()), 3),
                                                       "distinct": int(len(np.unique(np.round(red * 255))))},
               "off_skin_mm": None if dist is None else {"median": round(float(np.median(dist[vids])), 2),
                                                         "p10": round(float(np.percentile(dist[vids], 10)), 2),
                                                         "p90": round(float(np.percentile(dist[vids], 90)), 2)},
               "thickness_share": None if hit is None else round(float(hit[vids].mean()), 3),
               "open_sheet": boundary > 0, "boundary_edges": boundary,
               "separable": bool(p["separable"]), "fused": bool(p.get("fused")), "split_by": p.get("split_by"),
               "mirrored_pair": bool(p.get("mirrored_pair")), "count": p.get("count", 1),
               "absorbed_small_pieces": p.get("absorbed_small", 0), "group": p.get("group"),
               "members": p.get("members"),
               "material": m["material_name"], "dye_share_of_uv_area": dye_share,
               "texel_density_per_m": density, "touches": [],
               "match": {"mesh": m["name"], "triangles": int(len(S)),
                         "centroid_cm": [int(round(float(x) * 100)) for x in c]}}
        rec["_tris"] = S
        rec["_centre"] = c
        recs.append(rec)
    # touches: other parts within 3 mm
    pts = {r["id"]: pos[r["mesh_index"]][np.unique(tri[r["mesh_index"]][r["_tris"]])] for r in recs}
    for i, a in enumerate(recs):
        for b in recs[i + 1:]:
            if min_dist(pts[a["id"]], pts[b["id"]]) < 0.003:
                a["touches"].append(b["id"])
                b["touches"].append(a["id"])
    rr = read_json(Path(block["parts_result"]))
    tiles = []
    for r in recs:
        files = rr["parts"][str(r["n"])]
        out = pdir / f"{r['n']:02d}.png"
        compose_part(r, files, out)
        r["image"] = str(out)
        r["view_dir_blender"] = files.get("dir")
        tiles.append(out)
        del r["_tris"], r["_centre"]
    compose_parts_sheet(name, recs, pdir / "sheet.png")
    write_json(pdir / "parts.json", {"visual": name, "segmentation": __doc__.split("Segmentation, in order:")[1].strip(),
                                     "frame": "game frame: +Y up, metres, she faces -Z; x > 0 is her right (Divine's x mirrored at read, convert.py)",
                                     "side_check_rule": "when at least half the vertices' dominant bones are side-specific (_L/_R) and 80% of those are one side, that side is compared with `side`",
                                     "body_zone_rule": "majority of the vertices' dominant bones, mapped by bone name "
                                                       "(tools/catalog/parts.py ZONES); replaced by the zone from the "
                                                       "centroid's height (height_zone, game y in m: head >= 1.60, "
                                                       "neck >= 1.50, chest >= 1.30, waist >= 1.13, hips >= 0.98, "
                                                       "thigh >= 0.54, knee >= 0.37, shin >= 0.10, else foot; arm when "
                                                       "|x| > 19 cm above 1.0 m) when the two are more than one zone apart or the "
                                                       "height says neck/head; arm pieces keep the bone zone",
                                     "views": "each part shot one side only when it is a mirrored pair (her right); "
                                              "'alone' panels from the direction with the largest projected area, "
                                              "other meshes hidden; the context panel from the candidate direction "
                                              "with the most visible pixels of the part; framed on the part's "
                                              "projected bounding box",
                                     "parts": recs, "seconds": round(time.time() - t0, 1)})
    add_hints(vdir, mod_key)
    carry_names(pdir, name, recs)
    inherit_names(pdir)
    log(f"   parts {name}: {len(recs)} in {time.time() - t0:.0f} s")
    return recs


def side_of_bones(bone_counts):
    """'her left'/'her right' when the dominant bones are side-specific (_L/_R tokens) and one side clearly leads."""
    import re
    tot = sum(bone_counts.values())
    L = sum(v for b, v in bone_counts.items() if re.search(r"(^|_)L(_|$)", b))
    R = sum(v for b, v in bone_counts.items() if re.search(r"(^|_)R(_|$)", b))
    if not tot or (L + R) < 0.5 * tot:
        return None
    if L >= 0.8 * (L + R):
        return "her left"
    if R >= 0.8 * (L + R):
        return "her right"
    return None


def carry_names(pdir, name, recs):
    """names.json is the naming pass's work: never lose it. A new file gets null entries; an existing one is rewritten
    only to follow the parts: each new part takes the old entry with the same match signature (mesh, triangles,
    centroid within 1 cm), else a null entry; old entries that match no part move to "retired" (kept, not deleted)."""
    import names as NAMES
    path = pdir / "names.json"
    old = read_json(path)
    if old is None:
        write_json(path, {"visual": name, "_comment": "Filled by a naming pass; parts.py only re-keys it by match.",
                          "entries": [{"id": r["id"], "match": r["match"], **NAME_FIELDS} for r in recs]})
        return
    pool = list(old.get("entries", []))
    used, entries = set(), []
    for r in recs:
        k = next((i for i, e in enumerate(pool) if i not in used and NAMES.same_match(e.get("match"), r["match"])), None)
        if k is None:
            entries.append({"id": r["id"], "match": r["match"], **NAME_FIELDS})
        else:
            used.add(k)
            entries.append({**pool[k], "id": r["id"], "match": r["match"]})
    retired = old.get("retired", []) + [{**e, "retired": time.strftime("%Y-%m-%d")} for i, e in enumerate(pool) if i not in used]
    write_json(path, {**{k: v for k, v in old.items() if k not in ("entries", "retired")}, "entries": entries,
                      "retired": retired})


def inherit_names(pdir):
    """A part rebuilt by regrouping (no entry with its match) inherits the fields of the retired entries it absorbed:
    same mesh, old centroid inside the new part's bounding box (1 cm margin). The largest absorbed entry with a name
    is used; the entry is marked needs_review with inherited_from listing the old ids. Own filled entries never change."""
    import names as NAMES
    nj, pj = read_json(pdir / "names.json"), read_json(pdir / "parts.json")
    if not nj or not pj:
        return 0
    parts = {r["id"]: r for r in pj["parts"]}
    n = 0
    for e in nj["entries"]:
        r = parts.get(e["id"])
        if r is None or not NAMES.is_blank(e):
            continue
        lo = np.array(r["bbox_game_m"]["min"]) * 100 - 1
        hi = np.array(r["bbox_game_m"]["max"]) * 100 + 1
        src = [o for o in nj.get("retired", []) if not NAMES.is_blank(o) and o["match"]["mesh"] == r["match"]["mesh"]
               and np.all(np.array(o["match"]["centroid_cm"]) >= lo) and np.all(np.array(o["match"]["centroid_cm"]) <= hi)
               and o["match"]["triangles"] <= r["triangles"]]
        if not src:
            continue
        best = max(src, key=lambda o: o["match"]["triangles"])
        e.update({k: best.get(k) for k in NAMES.NAME_KEYS})
        e["inherited_from"] = sorted({o["id"] for o in src})
        e["needs_review"] = True
        n += 1
    write_json(pdir / "names.json", nj)
    return n


def add_hints(vdir, mod_key):
    """Measured hints added to parts.json (no Blender needed):
    facing: where the part's surface area sits round the body's vertical axis (game x = 0, z = 0; she faces -z):
      each triangle's area goes to front (within 50 degrees of straight ahead), back (within 50 degrees of straight
      behind) or side; the part is the bucket holding 60% or more of its area, else "all round".
    hangs_from: the one touching part (within 3 mm) whose centroid is higher than this part's top, when there is
      exactly one; else null. Intertwined pieces are already one part, so they never count."""
    pj_path = vdir / "parts" / "parts.json"
    pj = read_json(pj_path)
    if not pj or not pj.get("parts"):
        return
    f = read_json(vdir / "facts.json")
    stem = Path(f["visual"]["gr2"]["used"]).stem
    npz = np.load(WORK / mod_key / "dae" / f"{stem}.npz")
    tris = np.load(WORK / mod_key / "tiles" / safe_name(f["visual"]["name"]) / "parts_tris.npz")
    cent = {}
    for r in pj["parts"]:
        k = r["mesh_index"]
        P, T = npz[f"m{k}_positions"].astype(np.float64), npz[f"m{k}_tris"][tris[f"p{r['n']}"]]
        V = P[T]
        A = 0.5 * np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1)
        C = V.mean(1)
        ang = np.degrees(np.arctan2(C[:, 0], -C[:, 2]))          # 0 = straight ahead of her, +-180 = behind
        tot = A.sum() or 1
        share = {"front": A[np.abs(ang) <= 50].sum() / tot, "back": A[np.abs(ang) >= 130].sum() / tot}
        share["side"] = 1 - share["front"] - share["back"]
        best = max(share, key=share.get)
        r["facing"] = best if share[best] >= 0.6 else "all round"
        r["facing_share"] = {k_: round(float(v), 2) for k_, v in share.items()}
        cent[r["id"]] = (float((C * A[:, None]).sum(0)[1] / tot), r["z_range_m"][1])
    for r in pj["parts"]:
        up = [t for t in r.get("touches", []) if t in cent and cent[t][0] > r["z_range_m"][1]]
        r["hangs_from"] = up[0] if len(up) == 1 else None
    pj["hints"] = {"_comment": "facing and hangs_from are measured hints, not judgements", "facing": add_hints.__doc__}
    write_json(pj_path, pj)


def font(size):
    from PIL import ImageFont
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def compose_part(r, files, out):
    W = 500
    panels = [Image.open(files[k]).convert("RGB").resize((W, W)) for k in ("context", "claynm", "tex")]
    loc = Image.open(files["locator"]).convert("RGB")
    loc.thumbnail((150, 225))
    im = Image.new("RGB", (3 * W, W + 92), "white")
    for i, p in enumerate(panels):
        im.paste(p, (i * W, 92))
    im.paste(loc, (4, 96))
    d = ImageDraw.Draw(im)
    flags = [x for x, on in (("fused", r["fused"]), ("pair", r["mirrored_pair"]), ("cloth", r["cloth"]),
                             ("rigid", r["rigid"]), ("not separable (UV split)", not r["separable"])) if on]
    if r["count"] > 1:
        flags.append(f"x{r['count']}")
    d.text((8, 6), f"{r['id']}   {r['triangles']:,} tris   {r['size_cm'][0]:.0f} x {r['size_cm'][1]:.0f} x {r['size_cm'][2]:.0f} cm"
           f"   z {r['z_range_m'][0]:.2f}-{r['z_range_m'][1]:.2f} m", fill=(0, 0, 0), font=font(24))
    if r.get("group"):
        flags.append(f"group ({r['group']}, {len(r['members'])} pieces)")
    d.text((8, 38), f"zone {r['body_zone']}, {r['side']}; layer {r['layer']}; {', '.join(flags) or '-'}", fill=(50, 50, 50), font=font(18))
    d.text((8, 64), "context (part light, rest dark)  |  part alone, clay + normal map  |  part alone, textured with dyes",
           fill=(90, 90, 90), font=font(16))
    im.save(out)


def compose_parts_sheet(name, recs, out):
    cols = 4
    W = 600
    tiles = []
    for r in recs:
        im = Image.open(r["image"]).convert("RGB")
        # the context and clay+NM panels, side by side, under the id
        body = im.crop((0, 92, 1000, 592)).resize((W, 300))
        t = Image.new("RGB", (W, 340), "white")
        t.paste(body, (0, 40))
        ImageDraw.Draw(t).text((6, 20), f"layer {r['layer']}", fill=(90, 90, 90), font=font(13))
        ImageDraw.Draw(t).text((6, 2), f"#{r['n']:02d}  {r['body_zone']}, {r['side']}, {r['triangles']:,} tris"
                               + (" (fused)" if r["fused"] else "") + (f" x{r['count']}" if r["count"] > 1 else "")
                               + (f" group of {len(r['members'])}" if r.get("group") and r["count"] == 1 else ""),
                               fill=(0, 0, 0), font=font(18))
        tiles.append(t)
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, 60 + rows * 350), "white")
    ImageDraw.Draw(sheet).text((10, 12), f"{name}: {len(recs)} parts (context | clay + NM)", fill=(0, 0, 0), font=font(30))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * W, 60 + (i // cols) * 350))
    sheet.save(out)


if __name__ == "__main__":
    # python tools/catalog/parts.py --hints <mod_key> <visual dir> ...   (adds facing / hangs_from without re-rendering)
    if len(sys.argv) > 2 and sys.argv[1] == "--inherit":
        for v in sys.argv[2:]:
            print("inherited:", v, inherit_names(Path(v) / "parts"))
    if len(sys.argv) > 3 and sys.argv[1] == "--hints":
        for v in sys.argv[3:]:
            add_hints(Path(v), sys.argv[2])
            print("hints:", v)
