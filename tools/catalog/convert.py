"""GR2 -> DAE with the repo's Divine, then DAE -> a plain mesh bundle (npz + json) that facts.py and the Blender
renderer read. Also the HUM_F body glTF -> the same kind of bundle.

Route: Divine's glTF export is tried first and its result recorded, but geometry is always read from the DAE. Why:
Divine refuses glTF for vertex formats it has no builder for (the Maid meshes carry 3 UV sets and a colour map:
"Unsupported vertex format for glTF export: UVs 3, Color maps 1"), and the DAE keeps every UV set, the colour map,
the skin and LSLib's own extras (ExportOrder, DivModelType) for all of them. One reader for every mesh keeps counts
comparable across mods.

Handedness: Divine writes the GR2's coordinates unchanged to both DAE and glTF, and they are mirrored for a
right-handed viewer: Knee_L sits at x = +0.099 while she faces -Z (DAE and the HUM_F glTF agree, checked
2026-12-11), so read as-is her left leg showed as her right. Every reader here negates x (positions and normals)
and reverses the triangle winding (corner data reordered with it), so the bundles are a true right-handed game
frame: +Y up, she faces -Z, x > 0 is her right (Knee_R at +0.099).

  python tools/catalog/convert.py <file.GR2> <out dir>     (writes <stem>.dae, <stem>.npz, <stem>.json)
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DIVINE, BODY_GLTF, WORK, log, run, write_json, read_json  # noqa: E402

NS = "{http://www.collada.org/2005/11/COLLADASchema}"
MIRROR_X = np.array([-1.0, 1.0, 1.0])     # see the module notes on handedness
WIND = [0, 2, 1]


def divine_convert(src: Path, dst: Path) -> tuple[bool, str]:
    src, dst = Path(src).resolve(), Path(dst).resolve()     # Divine refuses relative paths
    dst.parent.mkdir(parents=True, exist_ok=True)
    r = run([DIVINE, "-g", "bg3", "-a", "convert-model", "-s", src, "-d", dst])
    text = (r.stdout or "") + (r.stderr or "")
    fatal = next((ln.strip() for ln in text.splitlines() if "[FATAL]" in ln or "[ERROR]" in ln), "")
    ok = r.returncode == 0 and not fatal and dst.is_file()
    return ok, ("ok" if ok else (fatal or f"exit {r.returncode}"))


def convert_gr2(gr2: Path, out_dir: Path, force=False) -> dict:
    """Converts one GR2; returns the route record."""
    stem = gr2.stem
    dae, npz, meta = out_dir / f"{stem}.dae", out_dir / f"{stem}.npz", out_dir / f"{stem}.json"
    if meta.is_file() and npz.is_file() and not force:
        return read_json(meta)["route"]
    route = {}
    glb = out_dir / f"{stem}.glb"
    ok, msg = divine_convert(gr2, glb)
    route["glb"] = msg
    if glb.is_file():
        glb.unlink()            # not used: geometry comes from the DAE (see the module notes)
    ok, msg = divine_convert(gr2, dae)
    route["dae"] = msg
    if not ok:
        raise RuntimeError(f"Divine could not convert {gr2} to DAE: {msg}")
    meshes = parse_dae(dae)
    arrays, info = {}, []
    for i, m in enumerate(meshes):
        for k in ("positions", "tris", "corner_normals", "corner_uv0", "corner_red", "infl", "dom_bone"):
            if m.get(k) is not None:
                arrays[f"m{i}_{k}"] = m.pop(k)
        info.append(m)
    np.savez_compressed(npz, **arrays)
    route["geometry_from"] = "dae"
    write_json(meta, {"route": route, "meshes": info})
    return route


def _floats(el):
    return np.array((el.text or "").split(), dtype=np.float64)


def _matrix(el):
    return _floats(el).reshape(4, 4) if el is not None else np.eye(4)


def parse_dae(path: Path, full=False) -> list[dict]:
    """full=True adds what pull.py needs to rebuild a mesh: every UV set, the colour map and all skin weights."""
    root = ET.parse(path).getroot()
    geoms = {g.get("id"): g for g in root.iter(NS + "geometry")}
    ctrls = {c.get("id"): c for c in root.iter(NS + "controller")}
    parent = {}
    for n in root.iter(NS + "node"):
        for c in n.findall(NS + "node"):
            parent[c] = n
    meshes = []
    for node in root.iter(NS + "node"):
        ic, ig = node.find(NS + "instance_controller"), node.find(NS + "instance_geometry")
        if ic is None and ig is None:
            continue
        world = np.eye(4)
        p = node
        while p is not None:
            world = _matrix(p.find(NS + "matrix")) @ world
            p = parent.get(p)
        skin = None
        if ic is not None:
            ctrl = ctrls[ic.get("url").lstrip("#")]
            skin = ctrl.find(NS + "skin")
            geom = geoms[skin.get("source").lstrip("#")]
        else:
            geom = geoms[ig.get("url").lstrip("#")]
        meshes.append(_mesh(geom, skin, world, node.get("name"), full))
    return meshes


def _mesh(geom, skin, world, node_name, full=False) -> dict:
    mesh = geom.find(NS + "mesh")
    sources = {s.get("id"): s for s in mesh.findall(NS + "source")}

    def src_array(sid):
        s = sources[sid.lstrip("#")]
        stride = int(s.find(".//" + NS + "accessor").get("stride") or 1)
        return _floats(s.find(NS + "float_array")).reshape(-1, stride)

    verts_el = mesh.find(NS + "vertices")
    pos_src = next(i.get("source") for i in verts_el.findall(NS + "input") if i.get("semantic") == "POSITION")
    positions = src_array(pos_src)[:, :3]
    extras = {}
    for tq in geom.iter(NS + "technique"):
        for e in tq:
            extras.setdefault(e.tag, []).append(e.text)
    tri_parts, nrm_parts, uv_parts, col_parts = [], [], [], []
    uv_all = {}
    skin_full = None
    uv_sets, colour_sets = 0, 0
    colours = None
    for tri in mesh.findall(NS + "triangles") + mesh.findall(NS + "polylist"):
        inputs = tri.findall(NS + "input")
        stride = max(int(i.get("offset")) for i in inputs) + 1
        idx = np.array(tri.find(NS + "p").text.split(), dtype=np.int64).reshape(-1, stride)
        if tri.tag.endswith("polylist"):
            vc = np.array(tri.find(NS + "vcount").text.split(), dtype=np.int64)
            if (vc != 3).any():
                raise RuntimeError("non-triangle polylist")
        tex = [i for i in inputs if i.get("semantic") == "TEXCOORD"]
        cols = [i for i in inputs if i.get("semantic") == "COLOR"]
        uv_sets, colour_sets = max(uv_sets, len(tex)), max(colour_sets, len(cols))
        for i in inputs:
            off, sem = int(i.get("offset")), i.get("semantic")
            if sem == "VERTEX":
                tri_parts.append(idx[:, off].reshape(-1, 3))
            elif sem == "NORMAL":
                nrm_parts.append(src_array(i.get("source"))[idx[:, off], :3])
        for n_, tx in enumerate(tex):
            uv_all.setdefault(n_, []).append(src_array(tx.get("source"))[idx[:, int(tx.get("offset"))], :2])
        if tex:
            uv_parts.append(src_array(tex[0].get("source"))[idx[:, int(tex[0].get("offset"))], :2])
        if cols:
            colours = src_array(cols[0].get("source"))
            col_parts.append(colours[idx[:, int(cols[0].get("offset"))]])
    tris = np.concatenate(tri_parts)
    bind = np.eye(4)
    infl = None
    dom_bone, joint_names = None, None
    bones_used, max_infl, infl_hist = None, None, None
    if skin is not None:
        bsm = skin.find(NS + "bind_shape_matrix")
        bind = _matrix(bsm)
        ssrc = {s.get("id"): s for s in skin.findall(NS + "source")}
        joints_input = next(i for i in skin.find(NS + "joints").findall(NS + "input") if i.get("semantic") == "JOINT")
        names = ssrc[joints_input.get("source").lstrip("#")].find(NS + "Name_array").text.split()
        vw = skin.find(NS + "vertex_weights")
        vin = {i.get("semantic"): i for i in vw.findall(NS + "input")}
        weights = _floats(ssrc[vin["WEIGHT"].get("source").lstrip("#")].find(NS + "float_array"))
        vstride = max(int(i.get("offset")) for i in vin.values()) + 1
        vcount = np.array(vw.find(NS + "vcount").text.split(), dtype=np.int64)
        v = np.array(vw.find(NS + "v").text.split(), dtype=np.int64).reshape(-1, vstride)
        joff, woff = int(vin["JOINT"].get("offset")), int(vin["WEIGHT"].get("offset"))
        w = weights[v[:, woff]]
        j = v[:, joff]
        owner = np.repeat(np.arange(len(vcount)), vcount)
        nz = w > 1e-6
        infl = np.bincount(owner[nz], minlength=len(vcount)).astype(np.int8)
        used = sorted({names[k] for k in np.unique(j[nz])})
        bones_used, max_infl = used, int(infl.max()) if len(infl) else 0
        order = np.lexsort((-w, owner))
        first = np.r_[0, np.cumsum(vcount)[:-1]]
        dom_bone = np.full(len(vcount), -1, np.int32)
        has = vcount > 0
        dom_bone[has] = j[order][first[has]]
        joint_names = names
        skin_full = (owner[nz].astype(np.int32), j[nz].astype(np.int32), w[nz].astype(np.float32))
        infl_hist = {str(k): int((infl == k).sum()) for k in range(0, int(infl.max()) + 1)} if len(infl) else {}
    M = world @ bind
    P = np.c_[positions, np.ones(len(positions))] @ M.T
    positions = P[:, :3] * MIRROR_X
    corner_normals = np.concatenate(nrm_parts) @ M[:3, :3].T * MIRROR_X if nrm_parts else None
    if corner_normals is not None:
        corner_normals /= np.maximum(np.linalg.norm(corner_normals, axis=1, keepdims=True), 1e-12)
    corner_uv0 = np.concatenate(uv_parts) if uv_parts else None
    corner_col = np.concatenate(col_parts) if col_parts else None
    # mirrored in x (module notes): reverse the winding so faces stay outward, corner data in the same new order
    tris = tris[:, WIND]
    corner_normals, corner_uv0, corner_col = (None if a is None else a.reshape(len(tris), 3, -1)[:, WIND].reshape(len(a), -1)
                                              for a in (corner_normals, corner_uv0, corner_col))
    colour = colour_summary(corner_col)
    more = {}
    if full:
        sets = [np.concatenate(uv_all[n_]) for n_ in sorted(uv_all)]
        more = {"corner_uvs": [s.reshape(len(tris), 3, -1)[:, WIND].reshape(len(s), -1).astype(np.float32) for s in sets
                               if len(s) == len(tris) * 3],
                "corner_rgb": None if corner_col is None else corner_col.astype(np.float32),
                "skin": skin_full}
    return {
        **more,
        "name": geom.get("name") or node_name,
        "node": node_name,
        "export_order": int(extras["ExportOrder"][0]) if "ExportOrder" in extras else None,
        "div_model_types": extras.get("DivModelType", []),
        "triangles": int(len(tris)),
        "vertices": int(len(positions)),
        "uv_channels": int(uv_sets),
        "colour_channels": int(colour_sets),
        "colour": colour,
        "bones_used": bones_used,
        "max_influences": max_infl,
        "influence_histogram": infl_hist,
        "skinned": skin is not None,
        "positions": positions.astype(np.float32),
        "tris": tris.astype(np.int32),
        "corner_normals": None if corner_normals is None else corner_normals.astype(np.float32),
        "corner_uv0": None if corner_uv0 is None else corner_uv0.astype(np.float32),
        "corner_red": None if corner_col is None else corner_col[:, 0].astype(np.float32),
        "infl": infl,
        "dom_bone": dom_bone,
        "joint_names": joint_names,
    }


def colour_summary(c):
    if c is None:
        return {"state": "absent"}
    rgb = np.round(c[:, :3] * 255).astype(int)
    out = {"channels_in_dae": int(c.shape[1]), "note": "the DAE carries RGB only; alpha is not read"}
    if (rgb == 255).all():
        out["state"] = "all white"
    elif (rgb == 0).all():
        out["state"] = "all black"
    else:
        out["state"] = "graded"
    out["distinct_red"] = int(len(np.unique(rgb[:, 0])))
    out["distinct_green"] = int(len(np.unique(rgb[:, 1])))
    out["distinct_blue"] = int(len(np.unique(rgb[:, 2])))
    vals, counts = np.unique(rgb, axis=0, return_counts=True)
    order = np.argsort(-counts)[:8]
    out["top_colours_rgb255"] = [[*map(int, vals[k]), int(counts[k])] for k in order]
    return out


# ---------- body ----------

KINDS = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def body_bundle(force=False) -> Path:
    """The HUM_F body (LOD0) as positions, triangles, normals and the hide code per vertex (COLOR_0 green x 255),
    in the same game frame (Y up, metres, x mirrored to right-handed) as the garments' DAE."""
    out = WORK / "body_HUM_F.npz"
    if out.is_file() and not force:
        return out
    import json
    j = json.loads(BODY_GLTF.read_text(encoding="utf-8"))
    blob = (BODY_GLTF.parent / j["buffers"][0]["uri"]).read_bytes()

    def acc(k):
        a = j["accessors"][k]
        bv = j["bufferViews"][a["bufferView"]]
        dt = np.dtype(KINDS[a["componentType"]])
        w = WIDTHS[a["type"]]
        stride = bv.get("byteStride", dt.itemsize * w)
        start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        rows = np.ndarray((a["count"], w), dtype=dt, buffer=blob, offset=start, strides=(stride, dt.itemsize))
        arr = np.array(rows)
        if a.get("normalized"):
            arr = arr.astype(np.float64) / np.iinfo(dt).max
        return arr

    mesh = next(m for m in j["meshes"] if not m["name"].endswith("LOD1"))
    prim = mesh["primitives"][0]
    P = acc(prim["attributes"]["POSITION"]).astype(np.float64)
    N = acc(prim["attributes"]["NORMAL"]).astype(np.float64)
    C = acc(prim["attributes"]["COLOR_0"]).astype(np.float64)
    T = acc(prim["indices"]).reshape(-1, 3).astype(np.int64)[:, WIND]
    P, N = P * MIRROR_X, N * MIRROR_X          # the same x mirror as the garments (module notes)
    code = np.round(C[:, 1] * 255).astype(np.int32)
    # Which way does she face? The feet (code 150) reach further forward than the shins (36) above them.
    feet, shins = P[code == 150], P[code == 36]
    dz = feet[:, 2].mean() - shins[:, 2].mean()
    dx = feet[:, 0].mean() - shins[:, 0].mean()
    front = ("+Z" if dz > 0 else "-Z") if abs(dz) > abs(dx) else ("+X" if dx > 0 else "-X")
    np.savez_compressed(out, positions=P.astype(np.float32), normals=N.astype(np.float32), tris=T.astype(np.int32),
                        code=code)
    write_json(out.with_suffix(".json"), {"source": str(BODY_GLTF), "front": front, "vertices": int(len(P)),
                                          "triangles": int(len(T)), "frame": "game frame, +Y up, metres, x negated from Divine's glTF: x > 0 is her right"})
    log(f"body bundle: {len(P)} vertices, {len(T)} triangles, she faces {front}")
    return out


if __name__ == "__main__":
    print(convert_gr2(Path(sys.argv[1]), Path(sys.argv[2]), force=True))
