"""Facts read from an extracted mod by script, no judgement: visual, items that list it for HUM_F, meshes, materials,
textures. Geometry facts come from the converted bundle (convert.py) and the measures from Blender (render_sheet.py);
run.py merges them into facts.json.

Every field that could not be read is null with a sibling "<field>_why" string.
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (HUM_F_RACE, HIDE_CODES, DYE_CONES, REFERENCE, TEXCONV, WORK, attrs, children, dds_info,  # noqa: E402
                    find_case_insensitive, log, lsx_regions, read_json, run, write_json)


class ModIndex:
    """Every visual, material, texture and root template in one mod's LSX extract, plus its meta, stats and
    English localization from the raw extract."""

    def __init__(self, mod_dir: Path, lsx_dir: Path):
        self.mod_dir, self.lsx_dir = Path(mod_dir), Path(lsx_dir)
        self.visuals, self.materials, self.textures, self.templates, self.presets = {}, {}, {}, {}, {}
        for p in sorted(self.lsx_dir.rglob("*.lsx")):
            for region in lsx_regions(p):
                rid = region.get("id")
                top = region.find("node")
                if top is None:
                    continue
                if rid == "MaterialPresetBank":
                    self.presets.update(parse_presets(p))
                if rid in ("VisualBank", "MaterialBank", "TextureBank"):
                    for res in children(top, "Resource"):
                        a = attrs(res)
                        rec = {"node": res, "attrs": a, "file": str(p)}
                        {"VisualBank": self.visuals, "MaterialBank": self.materials,
                         "TextureBank": self.textures}[rid][a.get("ID")] = rec
                elif rid == "Templates":
                    for go in children(top, "GameObjects"):
                        a = attrs(go)
                        self.templates[a.get("MapKey")] = {"node": go, "attrs": a, "file": str(p)}
        self.meta = self._meta()
        self.loca = self._loca()
        self.stats = self._stats(self.mod_dir.rglob("Stats/Generated/Data/*.txt"))
        log(f"index {self.mod_dir.name}: {len(self.visuals)} visuals, {len(self.materials)} materials, "
            f"{len(self.textures)} textures, {len(self.templates)} templates")

    def _meta(self):
        for p in self.mod_dir.glob("Mods/*/meta.lsx"):
            for region in lsx_regions(p):
                for n in region.iter("node"):
                    if n.get("id") == "ModuleInfo":
                        a = attrs(n)
                        return {"name": a.get("Name"), "author": a.get("Author") or None,
                                "author_why": None if a.get("Author") else "meta.lsx Author is empty",
                                "uuid": a.get("UUID"), "folder": a.get("Folder"), "version64": a.get("Version64"),
                                "description": a.get("Description"), "file": str(p)}
        return {"name": None, "author": None, "author_why": "no meta.lsx found"}

    def _loca(self):
        out = {}
        for p in self.mod_dir.glob("Mods/*/Localization/English/*.xml"):
            try:
                for c in ET.parse(p).getroot().iter("content"):
                    out[c.get("contentuid")] = c.text
            except ET.ParseError:
                pass
        return out

    @staticmethod
    def _stats(paths):
        entries, cur = {}, None
        for p in paths:
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                m = re.match(r'\s*new entry "([^"]+)"', line)
                if m:
                    cur = entries.setdefault(m.group(1), {"data": {}, "using": None})
                    continue
                if cur is None:
                    continue
                m = re.match(r'\s*using "([^"]+)"', line)
                if m:
                    cur["using"] = m.group(1)
                m = re.match(r'\s*data "([^"]+)" "([^"]*)"', line)
                if m:
                    cur["data"][m.group(1)] = m.group(2)
        return entries

    def stat_field(self, name, field, _vanilla=[None]):
        if _vanilla[0] is None:
            _vanilla[0] = self._stats([REFERENCE / "Armor.txt"]) if (REFERENCE / "Armor.txt").is_file() else {}
        seen = set()
        while name and name not in seen:
            seen.add(name)
            e = self.stats.get(name) or _vanilla[0].get(name)
            if e is None:
                return None
            if field in e["data"]:
                return e["data"][field]
            name = e["using"]
        return None

    def hum_f_visuals(self, template):
        """Visual UUIDs a template lists for HUM_F under Equipment > Visuals."""
        out = []
        for eq in template["node"].iter("node"):
            if eq.get("id") != "Visuals":
                continue
            for obj in children(eq, "Object"):
                if attrs(obj).get("MapKey") != HUM_F_RACE:
                    continue
                for sub in obj.iter("attribute"):
                    if sub.get("id") == "Object" and sub.get("value"):
                        out.append(sub.get("value"))
        return out


_VANILLA_NAMES = {}


def vanilla_template_name(uuid):
    """Name of a vanilla root template, read from reference/game/RootTemplates.lsx (cached in _work)."""
    if not _VANILLA_NAMES:
        cache = WORK / "vanilla_template_names.json"
        data = read_json(cache)
        if data is None:
            data = {}
            for f in ("RootTemplates.lsx", "RootTemplatesDev.lsx"):
                p = REFERENCE / f
                if not p.is_file():
                    continue
                text = p.read_text(encoding="utf-8", errors="replace")
                for blk in re.finditer(r'<node id="GameObjects"[^>]*>(.*?)(?=<node id="GameObjects"|\Z)', text, re.S):
                    b = blk.group(1)[:4000]
                    k = re.search(r'id="MapKey"[^>]*value="([^"]+)"', b)
                    n = re.search(r'id="Name"[^>]*value="([^"]+)"', b)
                    if k and n:
                        data.setdefault(k.group(1), n.group(1))
            write_json(cache, data)
        _VANILLA_NAMES.update(data)
    return _VANILLA_NAMES.get(uuid)


_VANILLA_MATS = {}


VANILLA_MATERIAL_BANKS = ["Materials.lsx", "CHAR_BASE.lsx", "HumanArmor.lsx", "banks/*.lsx"]


def vanilla_material(uuid):
    """Name and shader of a vanilla material, from the local vanilla banks (cached in _work)."""
    if not _VANILLA_MATS:
        cache = WORK / "vanilla_materials.json"
        data = read_json(cache)
        if data is None:
            data = {}
            pat = re.compile(r'<node id="Resource">(.{0,1500}?)<children>', re.S)
            for g in VANILLA_MATERIAL_BANKS:
                for f in sorted(REFERENCE.glob(g)):
                    text = f.read_text(encoding="utf-8", errors="replace")
                    for m in pat.finditer(text):
                        b = m.group(1)
                        i = re.search(r'id="ID"[^>]*value="([^"]+)"', b)
                        n = re.search(r'id="Name"[^>]*value="([^"]+)"', b)
                        sf = re.search(r'id="SourceFile"[^>]*value="([^"]+)"', b)
                        if i and sf and "/Materials/" in sf.group(1):
                            data.setdefault(i.group(1), {"name": n.group(1) if n else None, "shader": sf.group(1),
                                                         "bank": str(f.relative_to(REFERENCE))})
            write_json(cache, data)
        _VANILLA_MATS.update(data)
        _VANILLA_MATS.setdefault("_loaded", True)
    return _VANILLA_MATS.get(uuid)


_PRESETS = {}


def vanilla_presets():
    """Vanilla MaterialPresetBank resources: id -> {name, params {Parameter: [r,g,b]}} (cached in _work)."""
    if not _PRESETS:
        cache = WORK / "vanilla_presets.json"
        data = read_json(cache)
        if data is None:
            data = {}
            for f in sorted(REFERENCE.glob("vanilla/banks/**/*Presets*/_merged.lsx")):
                data.update(parse_presets(f))
            write_json(cache, data)
        _PRESETS.update(data)
    return _PRESETS


def parse_presets(f):
    out = {}
    for region in lsx_regions(Path(f)):
        if region.get("id") != "MaterialPresetBank":
            continue
        top = region.find("node")
        for res in children(top, "Resource") if top is not None else []:
            a = attrs(res)
            params = {}
            for v in res.iter("node"):
                if v.get("id") == "Vector3Parameters":
                    va = attrs(v)
                    if va.get("Enabled", "True") == "True" and va.get("Parameter"):
                        params[va["Parameter"]] = [float(x) for x in va.get("Value", "").split()]
            out[a.get("ID")] = {"name": a.get("Name"), "params": params, "file": str(f)}
    return out


def template_dyes(idx, template_uuid):
    """Dye colours an item applies: its MaterialOverrides preset ("02 Colour", from the mod's or vanilla's preset
    bank), then its own per-parameter overrides. Follows in-mod parent templates when the item sets none.
    Returns {param: {"value": [...], "from": "..."}} and a note."""
    seen = set()
    t = template_uuid
    while t in idx.templates and t not in seen:
        seen.add(t)
        node = idx.templates[t]["node"]
        out = {}
        for mo in node.iter("node"):
            if mo.get("id") != "MaterialOverrides":
                continue
            for ps in mo.iter("node"):
                if ps.get("id") == "Object" and attrs(ps).get("MaterialPresetResource"):
                    pid = attrs(ps)["MaterialPresetResource"]
                    pre = idx.presets.get(pid) or vanilla_presets().get(pid)
                    if pre:
                        where = "mod preset bank" if pid in idx.presets else "vanilla preset bank"
                        for k, v in pre["params"].items():
                            out[k] = {"value": v, "from": f"{where}: {pre['name']} ({pid}) via template "
                                                          f"{idx.templates[t]['attrs'].get('Name')}"}
                    else:
                        out.setdefault("_missing_preset", {"value": None, "from": f"preset {pid} not found locally"})
            for v in mo.iter("node"):
                if v.get("id") == "Vector3Parameters":
                    va = attrs(v)
                    if va.get("Parameter") and va.get("Value"):
                        out[va["Parameter"]] = {"value": [float(x) for x in va["Value"].split()],
                                                "from": f"template override in {idx.templates[t]['attrs'].get('Name')}"}
        if out:
            return out
        t = idx.templates[t]["attrs"].get("ParentTemplateId")
    return {}


def visual_record(idx: ModIndex, vid: str) -> dict:
    v = idx.visuals[vid]
    a, node = v["attrs"], v["node"]
    objects, masks, lods, proxies, cloth_params = [], [], [], {}, []
    for ch in children(node):
        cid = ch.get("id")
        ca = attrs(ch)
        if cid == "VertexColorMaskSlots":
            masks.append(ca.get("Object"))
        elif cid == "Objects":
            objects.append({"object_id": ca.get("ObjectID"), "material_id": ca.get("MaterialID"),
                            "lod": int(ca["LOD"]) if ca.get("LOD") is not None else None})
        elif cid == "LODDistances":
            lods.append(ca)
        elif cid == "ClothProxyMapping":
            for obj in children(ch, "Object"):
                key = attrs(obj).get("MapKey")
                driven = []
                for o in obj.iter("node"):
                    if o.get("id") == "Object" and o is not obj:
                        oa = attrs(o)
                        if oa.get("Name"):
                            driven.append({"object": oa.get("Name"), "closest_vertices": oa.get("NbClosestVertices")})
                proxies[key] = driven
        elif cid == "ClothParams":
            cloth_params.append(ca)
    return {"uuid": vid, "name": a.get("Name"), "source_file": a.get("SourceFile"), "slot": a.get("Slot"),
            "supports_vertex_color_mask": a.get("SupportsVertexColorMask"), "template": a.get("Template"),
            "vertex_mask_slots": masks, "objects": objects, "lod_distances": lods or None,
            "lod_distances_why": None if lods else "no LODDistances node in the visual resource",
            "cloth_proxy_mapping": proxies, "cloth_params": cloth_params, "lsx": v["file"]}


def resolve_gr2(idx: ModIndex, source_file: str):
    """The GR2 the visual's SourceFile points at, in the raw extract; also says whether a twin exists under the
    other root (Public vs Generated/Public)."""
    hit = find_case_insensitive(idx.mod_dir, source_file)
    alt = source_file[len("Generated/"):] if source_file.startswith("Generated/") else "Generated/" + source_file
    twin = find_case_insensitive(idx.mod_dir, alt)
    same = None
    if hit and twin:
        same = hit.stat().st_size == twin.stat().st_size and hit.read_bytes() == twin.read_bytes()
    return hit, {"used": str(hit) if hit else None, "twin": str(twin) if twin else None, "twin_identical": same}


def items_for_visual(idx: ModIndex, vid: str) -> list[dict]:
    out = []
    for key, t in idx.templates.items():
        lst = idx.hum_f_visuals(t)
        if vid not in lst:
            continue
        a = t["attrs"]
        stats, stats_from = a.get("Stats"), "template Stats"
        if not stats:
            stats = next((n for n, e in idx.stats.items() if e["data"].get("RootTemplate") == key), None)
            stats_from = "mod stats entry whose RootTemplate is this template"
        p, seen = a.get("ParentTemplateId"), set()
        while not stats and p in idx.templates and p not in seen:
            seen.add(p)
            stats = idx.templates[p]["attrs"].get("Stats") or next(
                (n for n, e in idx.stats.items() if e["data"].get("RootTemplate") == p), None)
            stats_from = f"inherited from parent template {idx.templates[p]['attrs'].get('Name')}"
            p = idx.templates[p]["attrs"].get("ParentTemplateId")
        if not stats:
            stats_from = None
        parent = a.get("ParentTemplateId") or a.get("TemplateName")
        pname = idx.templates[parent]["attrs"].get("Name") if parent in idx.templates else vanilla_template_name(parent)
        handle = a.get("DisplayName")
        out.append({"template_uuid": key, "template_name": a.get("Name"), "stats": stats, "stats_from": stats_from,
                    "stats_why": None if stats else "no Stats on the template, its in-mod parents, or a RootTemplate link",
                    "display_name": idx.loca.get(handle), "display_name_handle": handle,
                    "display_name_why": None if idx.loca.get(handle) else "handle not in the mod's English localization",
                    "slot": idx.stat_field(stats, "Slot") if stats else None,
                    "slot_why": None if stats and idx.stat_field(stats, "Slot") else "no Slot in the stats entry or its using chain",
                    "parent_template": parent, "parent_template_name": pname,
                    "parent_template_name_why": None if pname else "not in the mod or reference/game/RootTemplates*.lsx",
                    "hum_f_visuals": [{"uuid": x, "name": idx.visuals[x]["attrs"].get("Name") if x in idx.visuals else None,
                                       "in_mod": x in idx.visuals} for x in lst],
                    "other_hum_f_visuals": [x for x in lst if x != vid]})
    return out


def material_record(idx: ModIndex, mid: str, tex_dir: Path) -> dict:
    if mid not in idx.materials:
        van = vanilla_material(mid)
        return {"uuid": mid, "name": van["name"] if van else None, "shader": van["shader"] if van else None,
                "in_mod": False, "textures": [], "dye_defaults": {},
                "why": "material not in the mod" + ("; name and shader from reference/game/Materials.lsx" if van else
                                                    " nor in reference/game/Materials.lsx")}
    m = idx.materials[mid]
    a = m["attrs"]
    rec = {"uuid": mid, "name": a.get("Name"), "shader": a.get("SourceFile"), "in_mod": True,
           "material_type": a.get("MaterialType"), "textures": [], "dye_defaults": {}, "scalars": {}}
    for ch in children(m["node"]):
        ca = attrs(ch)
        cid = ch.get("id")
        if cid == "Vector3Parameters":
            rec["dye_defaults"][ca.get("ParameterName")] = [float(x) for x in ca.get("Value", "").split()]
            if ca.get("Enabled") == "True":
                rec.setdefault("dye_enabled_in_material", []).append(ca.get("ParameterName"))
        elif cid == "ScalarParameters":
            try:
                rec["scalars"][ca.get("ParameterName")] = float(ca.get("Value"))
            except (TypeError, ValueError):
                pass
        elif cid in ("Texture2DParameters", "VirtualTextureParameters"):
            tid = ca.get("ID")
            rec["textures"].append(texture_record(idx, tid, ca.get("ParameterName"), cid, tex_dir))
    return rec


def texture_record(idx, tid, param, kind, tex_dir):
    t = {"parameter": param, "kind": kind, "uuid": tid}
    if kind == "VirtualTextureParameters":
        t.update(file=None, why="virtual texture: not read by this pilot")
        return t
    if tid not in idx.textures:
        t.update(file=None, why="texture resource not in the mod (vanilla or another mod)")
        return t
    ta = idx.textures[tid]["attrs"]
    t["name"], t["source_file"] = ta.get("Name"), ta.get("SourceFile")
    p = find_case_insensitive(idx.mod_dir, ta.get("SourceFile") or "")
    if p is None:
        t.update(file=None, why="SourceFile not found in the extract")
        return t
    t["file"] = str(p)
    t.update(dds_info(p))
    m = re.search(r"_(BM|NM|PM|MSK|HMVY|CLEA|GM|BMA|MSKcloth|MSKskin)[^_]*$", p.stem, re.I)
    t["suffix"] = m.group(1).upper() if m else None
    t["png"] = str(to_png(p, tex_dir))
    return t


def to_png(dds: Path, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    png = out_dir / (dds.stem + ".png")
    if png.is_file():
        return png
    # Keep the stored bytes: an *_SRGB source decoded to plain UNORM is converted to linear by texconv, which moves
    # MSK's 0.5 channels to 0.23 (59/255) and lands them in the wrong dye cone. Decode sRGB to sRGB, UNORM to UNORM.
    fmt = "R8G8B8A8_UNORM_SRGB" if str(dds_info(dds).get("format") or "").endswith("SRGB") else "R8G8B8A8_UNORM"
    r = run([TEXCONV, "-nologo", "-y", "-ft", "png", "-f", fmt, "-o", out_dir.resolve(), dds.resolve()])
    if not png.is_file():
        # texconv keeps the stem but may change the case of the extension
        hit = next((q for q in out_dir.iterdir() if q.stem.lower() == dds.stem.lower() and q.suffix.lower() == ".png"), None)
        if hit is None:
            raise RuntimeError(f"texconv failed on {dds}: {r.stdout[-400:]}")
        png = hit
    return png


def tinted_base(material: dict, out: Path, dyes: dict | None = None) -> dict:
    """BM x (dye defaults weighted by the MSK cones), as the CHAR shaders do (docs/outfit-art-workflow.md, Dye masks).
    Returns what was done; leaves BM grey when there is no MSK or no dye values."""
    from PIL import Image
    bm = next((t for t in material["textures"] if t.get("parameter") == "basecolor" and t.get("png")), None)
    msk = next((t for t in material["textures"] if t.get("parameter") == "MSKColor" and t.get("png")), None)
    if bm is None:
        return {"tinted": None, "why": "no basecolor texture readable"}
    dyes = {k: v for k, v in (dyes or {}).items() if v.get("value")}
    if not dyes:     # no item preset: fall back to the material's own values, said so
        dyes = {k: {"value": v, "from": "material Vector3Parameters" + (
                    "" if k in material.get("dye_enabled_in_material", []) else " (Enabled=False: the Toolkit's default, "
                    "normally replaced by the template)")} for k, v in material.get("dye_defaults", {}).items()}
    if msk is None or not dyes:
        return {"tinted": bm["png"], "dyed": False,
                "why": "no MSKColor texture" if msk is None else "no dye defaults in the material"}
    used = {k: dyes[k] for k in DYE_CONES if k in dyes}
    rgba = np.asarray(Image.open(bm["png"]).convert("RGBA"), dtype=np.float32) / 255
    b, alpha = rgba[..., :3], rgba[..., 3:]
    k = Image.open(msk["png"]).convert("RGB")
    if k.size != (b.shape[1], b.shape[0]):
        k = k.resize((b.shape[1], b.shape[0]), Image.BILINEAR)
    k = np.asarray(k, dtype=np.float32) / 255
    acc = np.zeros_like(b)
    wsum = np.zeros(b.shape[:2], np.float32)
    share = {}
    for name, ref in DYE_CONES.items():
        w = np.maximum(0, 1 - 4 * np.linalg.norm(k - np.array(ref, np.float32), axis=2) / np.sqrt(3))
        wsum += w
        share[name] = round(float((w > 0.5).mean()), 4)
        col = dyes.get(name, {}).get("value")
        if col is None:
            continue
        acc += w[..., None] * np.array(col[:3], np.float32)
    # between cones (summed weight under 0.5) or a cone with no colour given: leave the texel grey
    grey = (wsum < 0.5) | (np.linalg.norm(acc, axis=2) == 0)
    acc[grey] = 1.0
    # dye values are linear; BM is sRGB-encoded. Multiply in linear, store sRGB.
    lin = np.where(b <= 0.04045, b / 12.92, ((b + 0.055) / 1.055) ** 2.4) * acc
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.clip(lin, 0, None) ** (1 / 2.4) - 0.055)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(np.concatenate([srgb, alpha], axis=2), 0, 1) * 255).astype(np.uint8), "RGBA").save(out)
    return {"tinted": str(out), "dyed": True, "dyes_used": used,
            "msk_share_per_parameter": {k: v for k, v in share.items() if v > 0},
            "msk_share_between_cones_left_grey": round(float(grey.mean()), 4),
            "msk_decode": "texconv to the source's own colour space (bytes as stored)"}


def hide_codes(masks):
    codes, unknown = set(), []
    for m in masks:
        c = HIDE_CODES.get((m or "").lower())
        if c:
            codes.update(c)
        else:
            unknown.append(m)
    return sorted(codes), unknown
