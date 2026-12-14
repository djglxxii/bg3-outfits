"""Pull catalogue parts into a .blend: the part's own triangles with every UV set, the colour map, the stored normals
and all skin weights, on the HUM_F body and rig, ready to append into an outfit's workbench.

  python tools/catalog/pull.py "HUM_F_ARM_Padded_A_0_Body#25"
  python tools/catalog/pull.py "HUM_F_Spartan_Boots#3" "HUM_F_Spartan_Boots#7" --name spartan-greave
  python tools/catalog/pull.py "HUM_F_ARM_Padded_A_0_Body" --whole          (every drawn mesh of the garment, unsplit)

A part id is what find.py and the index page show: <visual>#<n>. --mod <key> picks the mod when two mods share a
visual name. Several ids go into one .blend, one object each, so a garment can be put together from parts.

Writes, under the ignored reference/game/catalog/_pulled/ (a pulled mesh is Larian's or a mod author's, so it never
goes in Git):
  <name>.blend   objects PULL_<visual>_<n>, vertex groups named by bone, an Armature modifier on the HUM_F rig, a
                 preview material from the garment's own colour and normal maps; the body is HUM_F_NKD_Body_A_Mesh
  <name>.png     front and back clay check
  <name>.json    where each part came from, its name and type, its counts, the checks, and whether it may be reused
                 (Larian's own mesh: may be cut from; a mod's: study only unless the author's permission is recorded)

Frame: the .blend is in the workbench's frame, the one Blender's glTF importer gives Divine's files (z up, she faces
+y, Knee_L at x > 0), so a pulled object appends into reference/game/workbench/<outfit>.blend without moving. The
catalogue's own frame (convert.py notes) is undone here: x negated again and the winding turned back.

Geometry is read again from Divine's DAE (convert.parse_dae(full=True)), because the catalogue's bundle keeps only the
first UV set and each vertex's strongest bone. The triangles of a part are the ones parts.py saved at render time
(_work/<mod>/tiles/<visual>/parts_tris.npz); if the garment was rendered again since, the ids still agree because
parts.json is written from the same file.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BLENDER_CMD, BODY_GLTF, CATALOG, ROOT, WORK, log, read_json, run, safe_name, write_json  # noqa: E402
import convert  # noqa: E402
import names as NAMES  # noqa: E402

PULLED = CATALOG / "_pulled"
WIND = [0, 2, 1]


def find_visual(visual: str, mod: str | None) -> Path:
    hits = [d for d in CATALOG.glob(f"*/{safe_name(visual)}") if (d / "facts.json").is_file()
            and not d.parent.name.startswith("_") and (mod is None or d.parent.name == mod)]
    if not hits:
        sys.exit(f"no catalogued garment named {visual}" + (f" in {mod}" if mod else ""))
    if len(hits) > 1:
        sys.exit(f"{visual} is in several mods: {', '.join(h.parent.name for h in hits)}; add --mod <key>")
    return hits[0]


def reuse(mod: dict) -> str:
    if mod.get("permission"):
        return mod["permission"]
    return (f"study only: {mod.get('name') or mod['key']} by {mod.get('author') or 'an unnamed author'}; no permission "
            "recorded, so its mesh must not ship in a mod of ours")


class Garment:
    """One catalogued visual: its facts, the full DAE meshes (catalogue frame) and the part triangle lists."""

    def __init__(self, vdir: Path):
        self.dir = vdir
        self.facts = read_json(vdir / "facts.json")
        self.mod = self.facts["mod"]
        self.name = self.facts["visual"]["name"]
        gr2 = Path(self.facts["visual"]["gr2"]["used"])
        work = WORK / self.mod["key"]
        dae = work / "dae" / f"{gr2.stem}.dae"
        if not dae.is_file():
            if not gr2.is_file():
                sys.exit(f"{self.name}: neither the DAE ({dae}) nor the GR2 ({gr2}) is on disk; extract the mod again")
            ok, msg = convert.divine_convert(gr2, dae)
            if not ok:
                sys.exit(f"{self.name}: Divine could not convert {gr2}: {msg}")
        self.gr2 = gr2
        self.meshes = convert.parse_dae(dae, full=True)
        self.parts = {p["n"]: p for p in read_json(vdir / "parts" / "parts.json", {}).get("parts", [])}
        tris = work / "tiles" / safe_name(self.name) / "parts_tris.npz"
        self.tris = np.load(tris) if tris.is_file() else None
        self.names = {}
        nf = read_json(vdir / "parts" / "names.json")
        if nf:
            for e in nf.get("entries", []):
                m = re.search(r"#(\d+)$", str(e.get("id", "")))
                if m:
                    self.names[int(m.group(1))] = e
        self.materials = {m["uuid"]: m for m in self.facts.get("materials", [])}

    def drawn(self):
        return [k for k, m in enumerate(self.facts["meshes"])
                if m["object_id"] is not None and not m.get("skin_piece") and not m.get("cloth_physics_proxy")]

    def piece(self, k: int, sel: np.ndarray | None, label: str) -> dict:
        """Mesh k cut down to the triangles in sel (all when None), in the workbench frame."""
        m = self.meshes[k]
        T = m["tris"] if sel is None else m["tris"][sel]
        corners = (np.arange(len(m["tris"]) * 3).reshape(-1, 3) if sel is None
                   else np.arange(len(m["tris"]) * 3).reshape(-1, 3)[sel])
        used, inv = np.unique(T, return_inverse=True)
        tri = inv.reshape(-1, 3)[:, WIND]                       # the stored winding back
        corners = corners[:, WIND].ravel()
        P = m["positions"][used].astype(np.float64)
        out = {"label": label, "positions": np.c_[-P[:, 0], -P[:, 2], P[:, 1]].astype(np.float32),
               "tris": tri.astype(np.int32)}
        if m["corner_normals"] is not None:
            N = m["corner_normals"][corners].astype(np.float64)
            out["normals"] = np.c_[-N[:, 0], -N[:, 2], N[:, 1]].astype(np.float32)
        for n_, uv in enumerate(m.get("corner_uvs") or []):
            out[f"uv{n_}"] = uv[corners]
        if m.get("corner_rgb") is not None:
            out["rgb"] = m["corner_rgb"][corners]
        groups = []
        if m.get("skin") is not None:
            owner, j, w = m["skin"]
            new = np.full(len(m["positions"]), -1, np.int64)
            new[used] = np.arange(len(used))
            keep = new[owner] >= 0
            out["w_vert"], out["w_bone"], out["w"] = new[owner][keep].astype(np.int32), j[keep], w[keep]
            groups = m["joint_names"]
        f = self.facts["meshes"][k]
        mat = self.materials.get(f.get("material_uuid")) or {}
        tex = {t["suffix"]: t["png"] for t in mat.get("textures", [])
               if t.get("suffix") in ("BM", "NM", "MSK", "PM") and t.get("png") and Path(t["png"]).is_file()}
        dds = {t["suffix"]: t["file"] for t in mat.get("textures", []) if t.get("suffix") and t.get("file")}
        return {"arrays": out, "joint_names": groups, "mesh": m["name"], "mesh_index": k,
                "cloth": bool(f.get("cloth_flag")), "material": mat.get("name"), "preview_textures": tex,
                "source_textures": dds, "triangles": int(len(tri)), "vertices": int(len(used))}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ids", nargs="+", help='part ids, "<visual>#<n>"; or a visual name with --whole')
    ap.add_argument("--mod", help="the mod's catalogue folder, when a visual name is in more than one")
    ap.add_argument("--whole", action="store_true", help="every drawn mesh of the garment, not split into parts")
    ap.add_argument("--name", help="file name for the .blend (default: from the first id)")
    ap.add_argument("--out", help=f"folder to write to (default {PULLED.relative_to(ROOT)}/<mod>)")
    ap.add_argument("--no-body", action="store_true", help="leave the body and rig out; vertex groups only")
    a = ap.parse_args()

    garments, pieces = {}, []
    for raw in a.ids:
        m = re.fullmatch(r"(.+?)(?:#(\d+))?", raw.strip())
        visual, n = m.group(1), (int(m.group(2)) if m.group(2) else None)
        if n is None and not a.whole:
            sys.exit(f"{raw}: give a part number (<visual>#<n>) or add --whole")
        vdir = find_visual(visual, a.mod)
        g = garments.setdefault(vdir, Garment(vdir))
        if n is None:
            for k in g.drawn():
                pc = g.piece(k, None, f"PULL_{g.name}_mesh{k}")
                pc.update({"id": f"{g.name} (mesh {k})", "garment": g, "part": None, "names": None})
                pieces.append(pc)
            continue
        if n not in g.parts:
            sys.exit(f"{raw}: {g.name} has parts 1 to {max(g.parts) if g.parts else 0}")
        if g.tris is None or f"p{n}" not in g.tris:
            sys.exit(f"{raw}: the part's triangle list is gone from _work; render the garment again with "
                     f"run.py --force, then pull")
        p = g.parts[n]
        sel = np.asarray(g.tris[f"p{n}"])
        pc = g.piece(p["mesh_index"], sel, f"PULL_{g.name}_{n:02d}")
        if pc["triangles"] != p["triangles"]:
            sys.exit(f"{raw}: the saved triangle list has {pc['triangles']} triangles, parts.json says "
                     f"{p['triangles']}: the garment was split again since; rerun run.py --force for it")
        pc.update({"id": p["id"], "garment": g, "part": p, "names": g.names.get(n)})
        pieces.append(pc)

    first = pieces[0]
    stem = a.name or (safe_name(first["garment"].name) + "-whole" if first["part"] is None
                      else safe_name(first["id"].replace("#", "-")))
    if not a.name and first["names"] and first["names"].get("type"):
        stem += "-" + safe_name(first["names"]["type"].replace(" ", "-"))
    if not a.name and len(pieces) > 1:
        stem += f"-and-{len(pieces) - 1}-more"
    out = Path(a.out).resolve() if a.out else PULLED / first["garment"].mod["key"]
    try:
        out.relative_to(ROOT / "reference" / "game")
    except ValueError:
        tracked = run(["git", "-C", str(ROOT), "check-ignore", "-q", str(out / "x.blend")]).returncode != 0
        inside = ROOT in out.parents or out == ROOT
        if inside and tracked:
            sys.exit(f"{out} is a tracked folder; a pulled mesh is Larian's or a mod author's and stays out of Git")
    out.mkdir(parents=True, exist_ok=True)

    arrays, job_pieces, record = {}, [], []
    for i, pc in enumerate(pieces):
        for k, v in pc["arrays"].items():
            if k != "label":
                arrays[f"o{i}_{k}"] = v
        nm, p, g = pc["names"] or {}, pc["part"] or {}, pc["garment"]
        job_pieces.append({"i": i, "object": pc["arrays"]["label"], "joint_names": pc["joint_names"],
                           "uv_sets": sum(1 for k in pc["arrays"] if re.fullmatch(r"uv\d+", k)),
                           "textures": pc["preview_textures"]})
        record.append({
            "id": pc["id"], "object": pc["arrays"]["label"], "name": nm.get("name"), "type": nm.get("type"),
            "name_from_measurements": (not NAMES.seen(nm)) if nm else None,
            "mod": g.mod["key"], "mod_name": g.mod.get("name"), "author": g.mod.get("author"),
            "reuse": reuse(g.mod), "visual": g.name, "gr2": str(g.gr2), "mesh": pc["mesh"],
            "triangles": pc["triangles"], "vertices": pc["vertices"], "cloth_in_game": pc["cloth"],
            "mirrored_pair": p.get("mirrored_pair"), "count": p.get("count"), "separable": p.get("separable"),
            "touches": p.get("touches"), "material": pc["material"], "source_textures": pc["source_textures"],
            "construction": nm.get("construction"), "notes": nm.get("notes")})
    npz = out / f"{stem}.npz"
    np.savez_compressed(npz, **arrays)
    job = {"npz": str(npz), "pieces": job_pieces, "blend": str(out / f"{stem}.blend"), "png": str(out / f"{stem}.png"),
           "body": None if a.no_body else str(BODY_GLTF), "result": str(out / f"{stem}.result.json")}
    job_path = out / f"{stem}.job.json"
    write_json(job_path, job)
    r = run([BLENDER_CMD, "--background", "--factory-startup", "--python-exit-code", "1",
             "--python", Path(__file__).with_name("pull_blender.py"), "--", job_path], timeout=900)
    res = read_json(Path(job["result"]))
    for f in (npz, job_path, Path(job["result"])):
        f.unlink(missing_ok=True)
    if r.returncode != 0 or res is None:
        sys.stderr.write((r.stdout or "")[-3000:] + (r.stderr or "")[-3000:])
        sys.exit("Blender failed; nothing was pulled")
    from PIL import Image
    shots = [Path(job["png"].replace(".png", f"_{t}.png")) for t in ("front", "back")]
    ims = [Image.open(s).convert("RGB") for s in shots if s.is_file()]
    if ims:
        sheet = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)))
        x = 0
        for i in ims:
            sheet.paste(i, (x, 0))
            x += i.width
        sheet.save(job["png"])
    for s in shots:
        s.unlink(missing_ok=True)
    for rec, chk in zip(record, res["pieces"]):
        rec["check"] = chk
    write_json(out / f"{stem}.json", {"blend": job["blend"], "frame": "workbench frame: z up, metres, she faces +y, "
                                      "Knee_L at x > 0 (as Blender's glTF importer reads Divine's files)",
                                      "body": res.get("body"), "parts": record})
    bad = 0
    for rec in record:
        c = rec["check"]
        warn = []
        if c["missing_bones"]:
            warn.append(f"{len(c['missing_bones'])} bones not on the HUM_F rig ({', '.join(c['missing_bones'][:4])}...)")
        if c["unweighted_vertices"]:
            warn.append(f"{c['unweighted_vertices']} vertices without weights")
        if c["triangles"] != rec["triangles"]:
            warn.append(f"Blender holds {c['triangles']} triangles, expected {rec['triangles']}")
            bad += 1
        log(f"{rec['id']}: {rec['name'] or '(unnamed)'} [{rec['type']}] {rec['triangles']} triangles, "
            f"{c['vertex_groups']} bones, {c['uv_layers']} UV sets" + ("; " + "; ".join(warn) if warn else ""))
        log(f"   {rec['reuse']}")
    log(f"wrote {job['blend']}")
    log(f"      {job['png']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
