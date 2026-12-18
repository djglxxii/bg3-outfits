"""Harlequin Outfit 1.0.0.57: the choker leaves the Motley for two Underwear items (the user, 2026-12-11).

- harlequin-motley: art/mesh/HUM_F.glb and TIF_F.glb lose the choker's triangles at every level (close-up and the three
  distance versions). Every other vertex keeps its bytes (position, normal, UV, tangent, weights) and its order; only the
  triangle indices are renumbered. The Motley's maps stay as they are (the choker's texels there are now unused).
- harlequin-choker: art/mesh/HUM_F.glb is the choker as the Motley shipped it (1.0.0.56), its own distance versions
  included (the Motley's levels, cut the same way), and art/textures/{BM,NM,PM,MSK}.png its own small atlas.
- harlequin-choker-glove: art/mesh/HUM_F.glb is the glove (harlequin-glove's GLB, every level) as `_Body` and the choker
  as `_Choker`, ordered Body, Choker, Body_LOD1, Choker_LOD1, ...; the choker draws on the item's second material
  (material.json `layer_suffix: "_Choker"`, maps Choker_BM/NM/PM/MSK.png), the glove on the glove's own maps (copied).

The choker's atlas: its 131 UV islands (in the Motley's 4096 atlas, 3.1-10 texels a mm) are moved whole, by whole texels,
into a new SIZE atlas: each island's box plus a GUTTER of the Motley's own texels round it, packed in shelves. Nothing is
resampled or rotated, so every texel the choker samples is the Motley's byte for byte and the tangent frames hold. The
rest of the atlas is the choker's median gold (BM, PM), a flat normal and Metal_Primary (MSK), with one clear block for the
cut-out shader's check. The choker is found as the Motley's connected parts above y 1.38 within |x| < 0.085 (its band,
bail, rings, link, diamond and clasp plate); the script stops unless the close-up count is 3936 triangles, as measured.

  python -I tools/split_harlequin_choker.py [--size=1024] [--dry]
  python -I tools/split_harlequin_choker.py --body=GNO_F

--body=<body> (gnome plan stage F, 2026-12-17): another body's fit, exported with its choker (tools/export_harlequin.py
--body), is split the same way: art/mesh/<body>.glb of the Motley, the Choker and the Choker and Glove items. Its choker
has Body Type 1's UVs (tools/harlequin_refit/choker_uvs.py), so its atlas is Body Type 1's: the script checks its new UVs
are the shipped choker's, writes no maps and paints no hinges (they are in the maps already).

Reads the Motley's GLBs from git HEAD's working copy only once: it refuses to run on a Motley that no longer holds the
choker. Writes projects/harlequin/review/bt1-1057/split.json.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import lodlib as ll  # noqa: E402

OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
SIZE, GUTTER, SRC = int(OPT.get("size", 1024)), 8, 4096
BODY = OPT.get("body", "HUM_F")
NECK_Y = {"HUM_F": 1.38, "GNO_F": 0.98}[BODY]                          # the choker's parts all lie above this (glTF y up)
CHOKER_TRIS = 3936
MOTLEY, CHOKER, COMBO, GLOVE = (ROOT / "projects" / s for s in ("harlequin-motley", "harlequin-choker",
                                                                "harlequin-choker-glove", "harlequin-glove"))
METAL = np.array((0, 1, .5))                                         # Metal_Primary's cone (texlib.CONES)
report = {}


def choker_tris(P, T):
    comp = ll.components(P, T)
    keep = []
    for c in range(comp.max() + 1):
        v = np.unique(T[comp == c])
        if P[v, 1].min() > NECK_Y and np.abs(P[v, 0]).max() < 0.085:
            keep.append(c)
    return np.isin(comp, keep)


def strip_meshes(g):
    """gltf without its mesh nodes, meshes, accessors and views; returns (gltf, armature node index)."""
    keep = [i for i, n in enumerate(g["nodes"]) if "mesh" not in n]
    index = {old: new for new, old in enumerate(keep)}
    for n in g["nodes"]:
        if "children" in n:
            n["children"] = [index[c] for c in n["children"] if c in index]
    for s in g["scenes"]:
        s["nodes"] = [index[c] for c in s["nodes"] if c in index]
    for s in g["skins"]:
        s["joints"] = [index[c] for c in s["joints"]]
        if "skeleton" in s:
            s["skeleton"] = index[s["skeleton"]]
    g["nodes"] = [g["nodes"][i] for i in keep]
    g["meshes"] = []
    return g, next(i for i, n in enumerate(g["nodes"]) if n.get("name") == "Armature")


def write(path, template, binary, meshes, module, body=BODY):
    """A GLB with template's skeleton and skin, and meshes [(name, arrays, profile)] in that order."""
    g = json.loads(json.dumps(template))
    ibm = ll.accessor(g, binary, g["skins"][0]["inverseBindMatrices"]).copy()
    like = {k: g["accessors"][v] for k, v in g["meshes"][0]["primitives"][0]["attributes"].items()}
    like_idx = g["accessors"][g["meshes"][0]["primitives"][0]["indices"]]
    like_ibm = g["accessors"][g["skins"][0]["inverseBindMatrices"]]
    g, arm = strip_meshes(g)
    g["accessors"], g["bufferViews"] = [], []
    blob = bytearray()

    def put(data, acc, target=None, **extra):
        raw = np.ascontiguousarray(data).tobytes()
        view = {"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw)}
        if target:
            view["target"] = target
        g["bufferViews"].append(view)
        blob.extend(raw + b"\0" * (-len(raw) % 4))
        a = {"bufferView": len(g["bufferViews"]) - 1, "componentType": acc["componentType"], "count": len(data),
             "type": acc["type"], **extra}
        if "normalized" in acc:
            a["normalized"] = acc["normalized"]
        g["accessors"].append(a)
        return len(g["accessors"]) - 1
    for name, arr, profile in meshes:
        attrs = {}
        for k in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT", "JOINTS_0", "WEIGHTS_0"):
            data = arr[k].astype(ll.COMP[like[k]["componentType"]])
            extra = {"min": data.min(0).tolist(), "max": data.max(0).tolist()} if k == "POSITION" else {}
            attrs[k] = put(data, like[k], 34962, **extra)
        if len(arr["POSITION"]) > 65535:
            raise SystemExit(f"{name}: over 65,535 vertices")
        idx = put(arr["T"].reshape(-1).astype(np.uint16), dict(like_idx, type="SCALAR"), 34963)
        g["meshes"].append({"name": name, "primitives": [{"attributes": attrs, "indices": idx}],
                            "extensions": {"EXT_lslib_profile": profile}})
        g["nodes"].append({"mesh": len(g["meshes"]) - 1, "name": name, "skin": 0})
        g["nodes"][arm].setdefault("children", []).append(len(g["nodes"]) - 1)
    g["skins"][0]["inverseBindMatrices"] = put(ibm.astype(np.float32), like_ibm)
    sc = g["scenes"][0]
    sc["name"] = f"Export_{module}"
    sc["extensions"]["EXT_lslib_profile"]["ModelName"] = f"{body}_{module}_Rig"
    g["buffers"] = [{"byteLength": len(blob)}]
    ll.write_glb(path, g, bytes(blob))


def sub(arr, tris):
    """The arrays of the triangles `tris` (a mask or indices), vertices compacted in their old order."""
    T = arr["T"][tris]
    used, flat = np.unique(T, return_inverse=True)
    out = {k: v[used] for k, v in arr.items() if k != "T"}
    out["T"] = flat.reshape(-1, 3)
    return out, used


def profile(src, order, lod, dist):
    return dict(src["extensions"]["EXT_lslib_profile"], ExportOrder=order, LOD=lod, LODDistance=dist)


def load(path):
    g, b = ll.read_glb(path)
    return g, b, [ll.mesh_arrays(g, b, m) for m in g["meshes"]]


def joints(g):
    return [g["nodes"][j]["name"] for j in g["skins"][0]["joints"]]


# --- the Motley's two fits ----------------------------------------------------------------------------------------------
mg, mb, marr = load(MOTLEY / f"art/mesh/{BODY}.glb")
tg, tb, tarr = load(MOTLEY / "art/mesh/TIF_F.glb") if BODY == "HUM_F" else (mg, mb, marr)
sel = [choker_tris(a["POSITION"], a["T"]) for a in marr]
if sel[0].sum() != CHOKER_TRIS:
    raise SystemExit(f"the Motley's close-up mesh holds {sel[0].sum()} choker triangles, not {CHOKER_TRIS}: already split?")
for a, b_, s in zip(marr, tarr, sel):                               # her fit: the same triangles and UVs, moved
    assert np.array_equal(a["T"], b_["T"]) and np.array_equal(a["TEXCOORD_0"], b_["TEXCOORD_0"])
    if not np.array_equal(s, choker_tris(b_["POSITION"], b_["T"])):
        raise SystemExit("the tiefling fit's choker is not the human's")
report["tiefling_choker_move_mm"] = round(float(np.abs(marr[0]["POSITION"][np.unique(marr[0]["T"][sel[0]])]
                                                       - tarr[0]["POSITION"][np.unique(tarr[0]["T"][sel[0]])]).max() * 1000), 3)
mods = [m["name"].split("_ARM_")[1].split("_")[0] for m in mg["meshes"]]
assert set(mods) == {"HarlequinMotley"}, mods
names = [m["name"] for m in mg["meshes"]]
report["motley"] = {n: {"triangles": int(len(a["T"])), "choker_triangles": int(s.sum())} for n, a, s in zip(names, marr, sel)}

# --- the choker's islands and its new atlas -----------------------------------------------------------------------------
ch0, used0 = sub(marr[0], sel[0])
T0, UV0 = ch0["T"], ch0["TEXCOORD_0"]
parent = np.arange(len(UV0))


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for x, y, z in T0:
    r = find(x)
    parent[find(y)] = r
    parent[find(z)] = r
root = np.array([find(i) for i in range(len(UV0))])
islands = np.unique(root, return_inverse=True)[1]
n_isl = islands.max() + 1
px = UV0 * SRC
lo = np.array([px[islands == i].min(0) for i in range(n_isl)])
hi = np.array([px[islands == i].max(0) for i in range(n_isl)])
b0 = np.clip(np.floor(lo).astype(int) - GUTTER, 0, SRC)
b1 = np.clip(np.ceil(hi).astype(int) + GUTTER, 0, SRC)
# islands whose boxes overlap in the Motley's atlas move together, as one box (their union)
group = np.arange(n_isl)
changed = True
while changed:
    changed = False
    for i in range(n_isl):
        for j in range(i + 1, n_isl):
            gi, gj = group[i], group[j]
            if gi == gj:
                continue
            A0, A1 = b0[group == gi].min(0), b1[group == gi].max(0)
            B0, B1 = b0[group == gj].min(0), b1[group == gj].max(0)
            if (A0 < B1).all() and (B0 < A1).all():
                group[group == gj] = gi
                changed = True
groups = np.unique(group, return_inverse=True)[1]
n_box = groups.max() + 1
box0 = np.array([b0[groups == k].min(0) for k in range(n_box)])
box1 = np.array([b1[groups == k].max(0) for k in range(n_box)])
wh = box1 - box0
isl_box = groups                                                     # island -> its box

# skyline packing, tallest first: each box goes where its top ends lowest (then leftmost)
order = np.lexsort((-wh[:, 0], -wh[:, 1]))
place = np.zeros((n_box, 2), int)
sky = np.zeros(SIZE, int)
CLEAR = 64                                                           # px, the clear block for the cut-out shader's check
for i in order:
    w, h = wh[i]
    best = None
    for x in range(0, SIZE - w + 1, 2):
        y = sky[x:x + w].max()
        if best is None or y < best[1]:
            best = (x, y)
    place[i] = best
    sky[best[0]:best[0] + w] = best[1] + h
if sky.max() > SIZE:
    raise SystemExit(f"the choker's islands do not fit a {SIZE} atlas (they reach {sky.max()}); try --size={SIZE * 2}")
used_box = np.zeros((SIZE, SIZE), bool)
for i in range(n_box):
    used_box[place[i][1]:place[i][1] + wh[i][1], place[i][0]:place[i][0] + wh[i][0]] = True
# the clear block: the first free CLEAR x CLEAR square scanning from the bottom right
cb = None
for yy in range(SIZE - CLEAR, -1, -16):
    for xx in range(SIZE - CLEAR, -1, -16):
        if not used_box[yy:yy + CLEAR, xx:xx + CLEAR].any():
            cb = (xx, yy)
            break
    if cb:
        break
if cb is None:
    raise SystemExit("no room for the clear block")
shift = place - box0                                                 # texels, whole


def remap_uv(uv, isl):
    return ((uv * SRC + shift[isl_box[isl]]) / SIZE).astype(np.float32)


maps = {k: np.array(Image.open(MOTLEY / f"art/textures/{k}.png").convert("RGBA")) for k in ("BM", "NM", "PM", "MSK")}
# which way the rows run: the choker's texels must name Metal_Primary in MSK
cen = UV0[T0].mean(1)


def metal_share(rows_from_top):
    r = (cen[:, 1] * SRC).astype(int) if rows_from_top else ((1 - cen[:, 1]) * SRC).astype(int)
    c = (cen[:, 0] * SRC).astype(int)
    m = maps["MSK"][np.clip(r, 0, SRC - 1), np.clip(c, 0, SRC - 1), :3] / 255.0
    return float((np.linalg.norm(m - METAL, axis=1) < 0.15).mean())


share_top, share_bottom = metal_share(True), metal_share(False)
report["msk_metal_share"] = {"rows_from_top": share_top, "rows_from_bottom": share_bottom}
if share_top < 0.98:
    raise SystemExit(f"glTF v does not run down the PNG's rows here: {report['msk_metal_share']}")
gold = {}
r_, c_ = (cen[:, 1] * SRC).astype(int), (cen[:, 0] * SRC).astype(int)
for k, a in maps.items():
    gold[k] = np.median(a[r_, c_], 0).astype(np.uint8)
new = {}
for k, a in maps.items():
    out = np.empty((SIZE, SIZE, 4), np.uint8)
    out[:] = gold[k]
    if k == "NM":
        out[:] = (0, 128, 255, 128)                                  # flat in bg3-ag: x in A, y in G (DirectX), z in B
    if k == "MSK":
        out[:] = (0, 255, 128, 255)
    for i in range(n_box):
        (x0, y0), (w, h), (px_, py_) = box0[i], wh[i], place[i]
        out[py_:py_ + h, px_:px_ + w] = a[y0:y0 + h, x0:x0 + w]
    if k == "BM":
        out[cb[1]:cb[1] + CLEAR, cb[0]:cb[0] + CLEAR, 3] = 0
    new[k] = out
report["atlas"] = {"size": SIZE, "islands": int(n_isl), "boxes": int(n_box), "gutter_px": GUTTER, "clear_block": [int(cb[0]), int(cb[1]), CLEAR],
                   "filled": float(used_box.mean()), "background": {k: [int(v) for v in gold[k]] for k in gold}}


# --- the choker's meshes at every level, each vertex to its close-up twin's island --------------------------------------
key0 = {np.concatenate([p, u]).tobytes(): isl for p, u, isl in zip(ch0["POSITION"], ch0["TEXCOORD_0"], islands)}
chokers = []
for lvl, (a, s) in enumerate(zip(marr, sel)):
    c, _ = sub(a, s)
    isl = np.array([key0[np.concatenate([p, u]).tobytes()] for p, u in zip(c["POSITION"], c["TEXCOORD_0"])])
    c["TEXCOORD_0"] = remap_uv(c["TEXCOORD_0"], isl)
    chokers.append(c)
    report.setdefault("choker", {})[f"LOD{lvl}"] = {"vertices": int(len(c["POSITION"])), "triangles": int(len(c["T"]))}

# check: the new UVs are the old ones moved by whole texels, and every close-up triangle centre's texel (by the old UV's
# texel plus its island's shift) holds the same value in all four maps
isl0 = np.array([key0[np.concatenate([p, u]).tobytes()] for p, u in zip(chokers[0]["POSITION"], ch0["TEXCOORD_0"])])
drift = np.abs(chokers[0]["TEXCOORD_0"] * SIZE - (ch0["TEXCOORD_0"] * SRC + shift[isl_box[isl0]])).max()
assert drift < 2e-3, drift
tri_isl = isl_box[islands[T0[:, 0]]]
for k in ("BM", "NM", "PM", "MSK"):
    a_new = new[k][r_ + shift[tri_isl, 1], c_ + shift[tri_isl, 0]]
    assert np.array_equal(a_new, maps[k][r_, c_]), k
report["uv_drift_texels"] = float(drift)
report["texel_check"] = "every close-up triangle's centre reads the same texel in all four maps"

rest = [sub(a, ~s)[0] for a, s in zip(marr, sel)]
rest_t = [sub(a, ~s)[0] for a, s in zip(tarr, sel)]
for a, s, r in zip(marr, sel, rest):
    _, used = sub(a, ~s)
    for k in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT", "JOINTS_0", "WEIGHTS_0"):
        assert np.array_equal(r[k], a[k][used])
dist = [m["extensions"]["EXT_lslib_profile"]["LODDistance"] for m in mg["meshes"]]
report["lod_distances"] = dist

if BODY != "HUM_F":                                                  # Body Type 1's atlas: the same UVs, no maps written
    shipped = ll.mesh_arrays(*ll.read_glb(CHOKER / "art/mesh/HUM_F.glb")[:2], ll.read_glb(CHOKER / "art/mesh/HUM_F.glb")[0]["meshes"][0])
    a_ = np.unique(np.round(chokers[0]["TEXCOORD_0"] * SIZE, 2), axis=0)
    b_ = np.unique(np.round(shipped["TEXCOORD_0"] * SIZE, 2), axis=0)
    assert a_.shape == b_.shape and np.abs(a_ - b_).max() < 0.02, "her choker's UVs are not the shipped choker's"
    report["same_uvs_as_shipped"] = f"{len(a_)} UV points, max {np.abs(a_ - b_).max():.4f} texels apart"
    new = None

# 1.0.0.58: the side hinges painted on the band (tools/paint_harlequin_choker_hinges.py; the user, 2026-12-11), after the
# texel check above, so the maps written are the 1.0.0.57 split's (its PRE hashes) with the hinges on; MSK unchanged
sys.path.insert(0, str(ROOT / "tools"))
import paint_harlequin_choker_hinges as hinges  # noqa: E402
if new is not None:
    new, report["hinges"] = hinges.paint(new, chokers[0]["POSITION"], chokers[0]["NORMAL"], chokers[0]["TEXCOORD_0"], chokers[0]["T"])

if "dry" in OPT:
    print(json.dumps(report, indent=1))
    sys.exit(0)

# --- write ------------------------------------------------------------------------------------------------------------------
for path, g, b, arrs in (((MOTLEY / "art/mesh/HUM_F.glb", mg, mb, rest), (MOTLEY / "art/mesh/TIF_F.glb", tg, tb, rest_t))
                         if BODY == "HUM_F" else ((MOTLEY / f"art/mesh/{BODY}.glb", mg, mb, rest),)):
    write(path, g, b, [(m["name"], r, profile(m, i + 1, i, dist[i])) for i, (m, r) in enumerate(zip(g["meshes"], arrs))],
          "HarlequinMotley")

for p in (CHOKER, COMBO):
    (p / "art/mesh").mkdir(parents=True, exist_ok=True)
    (p / "art/textures").mkdir(parents=True, exist_ok=True)
lvl_name = lambda base, i: base + (f"_LOD{i}" if i else "")                     # noqa: E731
write(CHOKER / f"art/mesh/{BODY}.glb", mg, mb,
      [(lvl_name(f"{BODY}_ARM_HarlequinChoker_Body", i), c, profile(mg["meshes"][i], i + 1, i, dist[i]))
       for i, c in enumerate(chokers)], "HarlequinChoker")
for k, a in (new or {}).items():
    Image.fromarray(a, "RGBA").save(CHOKER / f"art/textures/{k}.png")
    Image.fromarray(a, "RGBA").save(COMBO / f"art/textures/Choker_{k}.png")

gg, gb, garr = load(GLOVE / f"art/mesh/{BODY}.glb")
assert joints(gg) == joints(mg), "the glove's and the Motley's skins differ"
assert np.allclose(ll.accessor(gg, gb, gg["skins"][0]["inverseBindMatrices"]),
                   ll.accessor(mg, mb, mg["skins"][0]["inverseBindMatrices"]), atol=1e-6)
gdist = [m["extensions"]["EXT_lslib_profile"]["LODDistance"] for m in gg["meshes"]]
assert gdist == dist, (gdist, dist)
combo = []
for i in range(len(garr)):
    combo.append((lvl_name(f"{BODY}_ARM_HarlequinChokerGlove_Body", i), garr[i], profile(gg["meshes"][i], 2 * i + 1, i, dist[i])))
    combo.append((lvl_name(f"{BODY}_ARM_HarlequinChokerGlove_Choker", i), chokers[i], profile(mg["meshes"][i], 2 * i + 2, i, dist[i])))
write(COMBO / f"art/mesh/{BODY}.glb", gg, gb, combo, "HarlequinChokerGlove")
for k in ("BM", "NM", "PM", "MSK") if BODY == "HUM_F" else ():
    shutil.copyfile(GLOVE / f"art/textures/{k}.png", COMBO / f"art/textures/{k}.png")

out = ROOT / ("projects/harlequin/review/bt1-1057" if BODY == "HUM_F" else "projects/harlequin/review/gnome")
out.mkdir(parents=True, exist_ok=True)
(out / ("split.json" if BODY == "HUM_F" else "stageF-split.json")).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
print(json.dumps(report, indent=1))
