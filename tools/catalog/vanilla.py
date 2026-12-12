"""Vanilla mode for the garment catalogue: Larian's own HUM_F garments, listed by FearTaylor's Camp Clothes (FTCC).

FTCC ships 717 root templates and no meshes; each lists Larian's visuals per race. VanillaIndex looks like a
facts.ModIndex to run.py: its visuals, materials and textures are the FTCC-listed HUM_F resources picked out of the
local vanilla banks (cached as one small LSX in _work/vanilla/banks), its templates, localization and stats are
FTCC's, and its mod_dir is the extraction cache reference/game/vanilla/catalog-src/, where GR2 and DDS files are
pulled from the game's paks with their internal paths (prefetch()).

  python tools/catalog/vanilla.py --chunks      write reference/game/catalog/vanilla/_chunks.json
  python tools/catalog/run.py --vanilla --chunk N --no-outfit
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CATALOG, REFERENCE, ROOT, WORK, attrs, children, log, read_json, write_json  # noqa: E402
import facts as F  # noqa: E402

CACHE = REFERENCE / "vanilla" / "catalog-src"
FTCC_MOD, FTCC_LSX = REFERENCE / "mods" / "ftcc", REFERENCE / "mods-lsx" / "ftcc"
BANK_DIR = WORK / "vanilla" / "banks"
CHUNKS = CATALOG / "vanilla" / "_chunks.json"
CHUNK = 50
META = {"name": "Larian Studios (vanilla BG3)", "author": "Larian Studios", "author_why": None,
        "permission": "Larian's own mesh: may be cut from inside a BG3 mod",
        "source": "vanilla (listed by FearTaylor's Camp Clothes)"}
ITEM_EXTRA = {"author": META["author"], "permission": META["permission"], "source": META["source"]}
# later files override earlier ones (hotfix banks last)
BANK_GLOBS = ["Visuals.lsx", "Materials.lsx", "Textures.lsx", "CHAR_BASE.lsx", "HumanArmor.lsx", "banks/*.lsx",
              "vanilla/banks/Shared/**/*.lsx", "vanilla/banks/Gustav/**/*.lsx", "vanilla/banks/GustavX/**/*.lsx",
              "vanilla/banks/Patch8_HotFix9/**/*.lsx", "vanilla/banks/Patch8_HotFix10/**/*.lsx"]
# pak listings, highest priority first
LISTINGS = ["VirtualTextures", "Patch8_HotFix10", "Patch8_HotFix9", "GustavX", "Gustav", "Shared", "Models", "Textures",
            "Gustav_Textures", "Materials", "Game"]
ID_RX = re.compile(rb'id="ID" type="[A-Za-z]+" value="([0-9a-fA-F-]{36})"')


def _bank_files():
    seen, out = set(), []
    for g in BANK_GLOBS:
        for p in sorted(REFERENCE.glob(g)):
            if p not in seen:
                seen.add(p)
                out.append(p)
    return out


def _scan(files, want: set, banks: set, found: dict):
    """Copies of Resource nodes whose ID is in want, from regions in banks; later files win."""
    for p in files:
        data = p.read_bytes()
        if not want & {m.group(1).decode() for m in ID_RX.finditer(data)}:
            continue
        region = None
        for ev, el in ET.iterparse(p, events=("start", "end")):
            if ev == "start" and el.tag == "region":
                region = el.get("id")
            elif ev == "end" and el.tag == "node" and el.get("id") == "Resource":
                if region in banks:
                    rid = attrs(el).get("ID")
                    if rid in want:
                        found[rid] = (region, copy.deepcopy(el), str(p.relative_to(REFERENCE)))
                el.clear()


def build_banks(ftcc_index) -> Path:
    out = BANK_DIR / "vanilla_banks.lsx"
    if out.is_file():
        return out
    vids = {v for t in ftcc_index.templates.values() for v in ftcc_index.hum_f_visuals(t)}
    files = _bank_files()
    log(f"vanilla banks: {len(vids)} FTCC HUM_F visual ids; scanning {len(files)} bank files")
    found = {}
    _scan(files, vids, {"VisualBank"}, found)
    mids = {attrs(o).get("MaterialID") for _, n, _ in found.values() for o in children(n, "Objects")} - {None}
    _scan(files, mids, {"MaterialBank"}, found)
    tids = {attrs(c).get("ID") for r, n, _ in found.values() if r == "MaterialBank"
            for c in children(n, "Texture2DParameters")} - {None}
    _scan(files, tids, {"TextureBank"}, found)
    vtids = {attrs(c).get("ID") for r, n, _ in found.values() if r == "MaterialBank"
             for c in children(n, "VirtualTextureParameters")} - {None}
    _scan(files, vtids, {"VirtualTextureBank"}, found)
    root = ET.Element("save")
    src = {}
    for bank in ("VisualBank", "MaterialBank", "TextureBank", "VirtualTextureBank"):
        reg = ET.SubElement(root, "region", id=bank)
        top = ET.SubElement(reg, "node", id=bank)
        ch = ET.SubElement(top, "children")
        for rid, (r, n, f) in found.items():
            if r == bank:
                ch.append(n)
                src[rid] = f
    BANK_DIR.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    write_json(BANK_DIR / "sources.json", {"bank_file_per_resource": src,
                                          "unresolved_visual_ids": sorted(vids - set(found))})
    return out


class VanillaIndex(F.ModIndex):
    def __init__(self):
        ft = F.ModIndex(FTCC_MOD, FTCC_LSX)
        build_banks(ft)
        CACHE.mkdir(parents=True, exist_ok=True)
        super().__init__(CACHE, BANK_DIR)
        self.templates, self.loca, self.stats, self.presets = ft.templates, ft.loca, ft.stats, ft.presets
        self.meta = dict(META)
        self.ftcc_meta = ft.meta
        self.sources = read_json(BANK_DIR / "sources.json", {})
        self.vtextures = {}
        for region in ET.parse(BANK_DIR / "vanilla_banks.lsx").getroot().findall("region"):
            if region.get("id") == "VirtualTextureBank":
                for res in children(region.find("node"), "Resource"):
                    a = attrs(res)
                    self.vtextures[a.get("ID")] = a


# ---------------- paks ----------------

_PAKMAP = {}


def pak_of(internal: str):
    if not _PAKMAP:
        for name in reversed(LISTINGS):      # highest priority written last
            lst = REFERENCE / f"{name}.listing.txt"
            if lst.is_file():
                for line in lst.read_text(encoding="utf-8", errors="replace").splitlines():
                    path = line.split("\t", 1)[0].strip()
                    if path:
                        _PAKMAP[path.lower()] = name
    return _PAKMAP.get(internal.replace("\\", "/").lower())


def game_data() -> Path:
    return Path(json.loads((ROOT / "dirs.json").read_text(encoding="utf-8"))["game_dir"]) / "Data"


def needed_files(idx, vid) -> list[str]:
    v = idx.visuals[vid]
    out = [v["attrs"].get("SourceFile") or ""]
    for o in children(v["node"], "Objects"):
        m = idx.materials.get(attrs(o).get("MaterialID"))
        if not m:
            continue
        for c in children(m["node"], "Texture2DParameters"):
            t = idx.textures.get(attrs(c).get("ID"))
            if t and t["attrs"].get("SourceFile"):
                out.append(t["attrs"]["SourceFile"])
        for c in children(m["node"], "VirtualTextureParameters"):
            g = (getattr(idx, "vtextures", {}).get(attrs(c).get("ID")) or {}).get("GTexFileName")
            if g:
                out += [f"{VT_PAK_DIR}/Albedo_Normal_Physical_{g[0]}.gts",
                        f"{VT_PAK_DIR}/Albedo_Normal_Physical_{g[0]}_{g}.gtp"]
    return [p for p in dict.fromkeys(out) if p]


def prefetch(idx, vids):
    """Extract every GR2 and DDS the visuals need into CACHE (internal paths kept), one Divine call per pak."""
    sys.path.insert(0, str(ROOT))
    from bg3outfits.tools import divine
    by_pak, missing = defaultdict(list), []
    for vid in vids:
        for p in needed_files(idx, vid):
            if F.find_case_insensitive(CACHE, p):
                continue
            pak = pak_of(p)
            (by_pak[pak].append(p) if pak else missing.append(p))
    for pak, paths in by_pak.items():
        log(f"extract {len(paths)} files from {pak}.pak")
        rx = "^(" + "|".join(re.escape(p) for p in paths) + ")$"
        divine("-a", "extract-package", "-s", (game_data() / f"{pak}.pak").resolve(), "-d", CACHE.resolve(),
               "-x", rx, "--use-regex")
    for p in missing:
        log(f"   not in any listed pak: {p}")
    return missing


# ---------------- virtual textures ----------------

VT_PAK_DIR = "Generated/Public/VirtualTextures"
VT_LAYERS = [("basecolor", "BM"), ("normalmap", "NM"), ("physicalmap", "PM")]


def vt_maps(gtex: str, tex_dir: Path) -> tuple[list, str | None]:
    """Layers 0-2 of one virtual texture as texture records (PNG via texconv), or ([], why)."""
    from common import EXTERNAL, run
    vtdir = CACHE / VT_PAK_DIR
    gts = vtdir / f"Albedo_Normal_Physical_{gtex[0]}.gts"
    gtp = vtdir / f"Albedo_Normal_Physical_{gtex[0]}_{gtex}.gtp"
    if not (gts.is_file() and gtp.is_file()):
        return [], f"tile set or page file not extracted ({gts.name}, {gtp.name})"
    outdir = CACHE / "vt"
    outdir.mkdir(parents=True, exist_ok=True)
    stem = outdir / gtex
    if not all(Path(f"{stem}_{i}.dds").is_file() for i in range(3)):
        jobs = WORK / "vanilla" / f"vt_job_{gtex}.json"
        write_json(jobs, [{"gts": str(gts), "dir": str(vtdir), "hash": gtex, "out": str(stem)}])
        for attempt in range(2):
            r = run(["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                     Path(__file__).with_name("read_vt.ps1"), "-Jobs", jobs,
                     "-LslibDll", EXTERNAL / "lslib" / "Packed" / "Tools" / "LSLib.dll"], timeout=900)
            pages = re.findall(r"^PAGE (\S+)", r.stdout, re.M)
            if not pages:
                break
            # the normal and physical layers can sit in other page files than the one named after the hash
            sys.path.insert(0, str(ROOT))
            from bg3outfits.tools import divine
            rx = "^(" + "|".join(re.escape(f"{VT_PAK_DIR}/{p}") for p in pages) + ")$"
            log(f"   extract {len(pages)} more page files for {gtex}")
            divine("-a", "extract-package", "-s", (game_data() / "VirtualTextures.pak").resolve(), "-d",
                   CACHE.resolve(), "-x", rx, "--use-regex")
        if r.returncode or "NOMETA" in r.stdout or "FAIL" in r.stdout:
            log(f"   read_vt {gtex}: {r.stdout[-300:]} {r.stderr[-300:]}")
    recs = []
    for i, (param, suf) in enumerate(VT_LAYERS):
        dds = Path(f"{stem}_{i}.dds")
        if not dds.is_file():
            continue
        # name the PNG after the map so the shared code's suffix logic and nm_mode read it as usual
        lf = Path(f"{stem}_{i}.level")
        lvl = lf.read_text().strip() if lf.is_file() else "0"
        named = outdir / f"{gtex}_{suf}.dds"
        if not named.is_file():
            named.write_bytes(dds.read_bytes())
        t = {"parameter": param, "kind": "VirtualTextureParameters", "file": str(named), "suffix": suf,
             "from": f"virtual texture {gtex}, layer {i}, level {lvl}, read from {gts.name} + {gtp.name} "
                     "(VirtualTextures.pak) by tools/catalog/read_vt.ps1 (LSLib VirtualTileSet)"}
        t.update(F.dds_info(named))
        t["png"] = str(F.to_png(named, tex_dir))
        recs.append(t)
    return recs, None if recs else "LSLib exported no layer (see the run log)"


# ---------------- run.py hooks ----------------

def install_hooks():
    """Vanilla-only additions without touching shared behaviour: author/permission on every item, and a colour
    note on materials whose base colour is a virtual texture only."""
    items0, mat0 = F.items_for_visual, F.material_record

    def items(idx, vid):
        return [{**it, **ITEM_EXTRA} for it in items0(idx, vid)]

    def material(idx, mid, tex_dir):
        rec = mat0(idx, mid, tex_dir)
        tex = rec.get("textures", [])
        m = idx.materials.get(mid)
        for c in children(m["node"], "VirtualTextureParameters") if m else []:
            vt = getattr(idx, "vtextures", {}).get(attrs(c).get("ID")) or {}
            g = vt.get("GTexFileName")
            old = next((t for t in tex if t.get("kind") == "VirtualTextureParameters" and t.get("uuid") == attrs(c).get("ID")), None)
            if old:
                old.update(gtex=g, vt_name=vt.get("Name"))
            if not g:
                continue
            recs, why = vt_maps(g, tex_dir)
            if old and why:
                old["why"] = why
            have = {t.get("parameter") for t in tex if t.get("png")}
            for t in recs:
                if t["parameter"] not in have:
                    tex.append({**t, "uuid": attrs(c).get("ID"), "vt_name": vt.get("Name")})
            if old and recs:
                old["why"] = "read: its layers are listed as basecolor / normalmap / physicalmap"

        has_bm = any(t.get("parameter") == "basecolor" and t.get("png") for t in tex)
        if not has_bm and any(t.get("kind") == "VirtualTextureParameters" for t in tex):
            rec["colour"] = "virtual texture, not extracted"
        elif not has_bm:
            rec["colour"] = "no base colour texture readable"
        return rec

    vis0 = F.visual_record

    def visual(idx, vid):
        # Larian's visuals list their LOD meshes in Objects too; draw and split LOD0 only (LOD1+ would sit on top of
        # it), and keep the others on record
        rec = vis0(idx, vid)
        # the cloth physics proxy (a ClothProxyMapping key, or a *_Cloth_Mesh) is simulated, not drawn
        proxies = [o for o in rec["objects"] if o["object_id"] in rec["cloth_proxy_mapping"]
                   or (o["object_id"] or "").rsplit(".", 1)[0].endswith("_Cloth_Mesh")]
        if proxies:
            rec["objects"] = [o for o in rec["objects"] if o not in proxies]
            rec["cloth_physics_proxy_objects_not_drawn"] = proxies
        lods = [o for o in rec["objects"] if (o["lod"] or 0) > 0]
        if lods and any((o["lod"] or 0) == 0 for o in rec["objects"]):
            rec["objects"] = [o for o in rec["objects"] if (o["lod"] or 0) == 0]
            rec["objects_lod_above_0_not_drawn_here"] = lods
        return rec

    F.items_for_visual, F.material_record, F.visual_record = items, material, visual


# ---------------- chunk list ----------------

BODY_KINDS = ["jacket", "coat", "shirt", "dress", "robe", "pants", "skirt"]
CLOTH_ARM = re.compile(r"robe|cloth|padded|mage|wizard|warlock|sorcerer|cleric|monk|druid|bard|cultist|priest", re.I)
LEATHER = re.compile(r"leather|studded|hide|rogue|ranger", re.I)
METAL = re.compile(r"plate|chain|scale|splint|metal|breast|ring|mail|knight|paladin|fighter|guard", re.I)


def family(name: str, slot: str):
    n, s = name.lower(), (slot or "").lower()
    if "underwear" in s or "underwear" in n:
        return 90, "underwear"
    if "cloak" in s or "cape" in n or "cloak" in n:
        return 50, "cloaks"
    if "helmet" in s or "head" in s or re.search(r"hat|hood|helm|circlet|crown|mask", n):
        return 60, "hats, hoods, helmets"
    if "glove" in s or "glove" in n or "gauntlet" in n:
        return 70, "gloves"
    if "boot" in s or "foot" in s or re.search(r"boot|shoe|sandal|feet", n):
        return 80, "boots"
    if "_clt_" in n:
        for i, k in enumerate(BODY_KINDS):
            if k in n or (k == "pants" and "trouser" in n):
                return 10 + i, f"CLT {k}"
        return 19, "CLT other"
    if CLOTH_ARM.search(n):
        return 20, "ARM robes and cloth"
    if LEATHER.search(n):
        return 30, "ARM leather"
    if METAL.search(n):
        return 40, "ARM metal"
    return 45, "ARM other"


def write_chunks(idx):
    from collections import Counter
    ft_items = defaultdict(list)
    for key, t in idx.templates.items():
        nm = idx.loca.get(t["attrs"].get("DisplayName")) or t["attrs"].get("Name")
        for v in idx.hum_f_visuals(t):
            ft_items[v].append(nm)
    groups = {}
    for vid, v in idx.visuals.items():
        a = v["attrs"]
        objs = tuple(sorted(attrs(o).get("ObjectID") or "" for o in children(v["node"], "Objects")))
        key = ((a.get("SourceFile") or "").lower(), objs)
        g = groups.setdefault(key, {"ids": [], "names": [], "gr2": a.get("SourceFile"), "slot": a.get("Slot"),
                                    "items": []})
        g["ids"].append(vid)
        g["names"].append(a.get("Name"))
        g["items"] += [i for i in ft_items[vid] if i not in g["items"]]
    entries, missing = [], []
    for g in groups.values():
        rank, fam = family(g["names"][0], g["slot"])
        found = bool(F.find_case_insensitive(CACHE, g["gr2"] or "")) or bool(pak_of(g["gr2"] or ""))
        e = {"name": g["names"][0], "names": g["names"], "ids": g["ids"], "family": fam, "gr2": g["gr2"],
             "pak": pak_of(g["gr2"] or ""), "slot": g["slot"], "ftcc_items": sorted(g["items"]),
             "triangles": None, "triangles_why": "not known before conversion (read from facts.json once catalogued)",
             "_rank": rank}
        if not found:
            missing.append({"name": e["name"], "gr2": e["gr2"]})
            continue
        entries.append(e)
    entries.sort(key=lambda e: (e["_rank"], e["name"].lower()))
    for e in entries:
        e.pop("_rank")
    chunks = [{"chunk": i // CHUNK + 1, "families": dict(Counter(e["family"] for e in entries[i:i + CHUNK])),
               "visuals": entries[i:i + CHUNK]} for i in range(0, len(entries), CHUNK)]
    src = read_json(BANK_DIR / "sources.json", {})
    data = {"source": META["source"], "chunk_size": CHUNK, "visuals_deduplicated": len(entries),
            "resource_ids_resolved": len(idx.visuals), "unresolved_ids_count": len(src.get("unresolved_visual_ids", [])),
            "unresolved_ids_note": "FTCC HUM_F visual ids not found in the local vanilla banks",
            "gr2_not_in_paks": missing, "chunks": chunks}
    write_json(CHUNKS, data)
    log(f"{len(entries)} visuals in {len(chunks)} chunks; {data['unresolved_ids_count']} unresolved ids; "
        f"{len(missing)} GR2 not in the listed paks")
    return data


def chunk_ids(n: int) -> list[str]:
    data = read_json(CHUNKS)
    if data is None:
        raise SystemExit(f"{CHUNKS} missing: run python tools/catalog/vanilla.py --chunks")
    ch = next((c for c in data["chunks"] if c["chunk"] == n), None)
    if ch is None:
        raise SystemExit(f"no chunk {n}")
    return [e["ids"][0] for e in ch["visuals"]]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunks", action="store_true")
    a = ap.parse_args()
    if a.chunks:
        write_chunks(VanillaIndex())
