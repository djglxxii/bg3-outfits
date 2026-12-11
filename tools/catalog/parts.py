"""Parts: each drawn mesh of a visual split into candidate parts (belt, bow, cuff ...), measured, and rendered one
image per part plus one sheet per visual. Names are left null: a separate naming pass fills them.

Called by run.py after a visual is done (reads its facts.json, the DAE bundle and the per-vertex measures that
render_sheet.py saved). Writes catalog/<mod>/<visual>/parts/{parts.json, <nn>.png, sheet.png}.

Segmentation, in order:
 1. connected components of the mesh's triangles after welding vertices that share a position (UV seams split them);
 2. a component holding over 60% of a mesh above 3,000 triangles is split by UV islands (triangles that share an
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
            if F > 3000 and len(c) > 0.6 * F and uv is not None:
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
            q["group"] = "touching" if touching else "nearest"
            q["separable"] = q["separable"] and p["separable"]
            parts = [x for x in parts if x is not p]
            merged = True
            break
        if not merged:
            break
    parts.sort(key=lambda p: (-pts(p)[:, 1].mean()))      # top (game y) first
    return parts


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
        side = "pair" if p.get("mirrored_pair") else ("centre" if abs(c[0]) < 0.02 else ("her right" if c[0] > 0 else "her left"))
        rec = {"id": f"{name}#{n:02d}", "n": n, "mesh": m["name"], "mesh_index": k,
               "triangles": int(len(S)), "vertices": int(len(vids)),
               "bbox_game_m": {"min": [round(float(x), 4) for x in lo], "max": [round(float(x), 4) for x in hi]},
               "size_cm": [round(float(x) * 100, 1) for x in hi - lo],
               "z_range_m": [round(float(lo[1]), 3), round(float(hi[1]), 3)],
               "side": side, "layer": m["name"], "body_zone": zone, "body_zone_from": zone_from,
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
                                     "frame": "game frame: +Y up, metres, she faces -Z; x > 0 is her right",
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
    names_path = pdir / "names.json"
    if not names_path.is_file():
        write_json(names_path, {"visual": name, "_comment": "Filled by a naming pass; never rewritten by parts.py. "
                                "Each entry is joined to parts.json by id, else by match (mesh, triangles, centroid_cm).",
                                "entries": [{"id": r["id"], "match": r["match"], **NAME_FIELDS} for r in recs]})
    log(f"   parts {name}: {len(recs)} in {time.time() - t0:.0f} s")
    return recs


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
