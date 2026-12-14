"""Garment catalogue driver: one facts.json, sheet.png and closeups/ per visual, one sheet per outfit, and the
top-level index.json, all under reference/game/catalog/ (ignored by Git).

  python tools/catalog/run.py --mod <extract dir> --lsx <lsx dir> --match <regex> [--force] [--outfit NAME]
      [--no-outfit] [--only-facts]
  python tools/catalog/run.py --vanilla --chunk N --no-outfit      (Larian's garments; see vanilla.py)

--mod     the mod's raw extract (reference/game/mods/<name>): GR2, DDS, meta.lsx, localization, stats
--lsx     the same mod with its LSF converted to LSX (reference/game/mods-lsx/<name>)
--match   regex on the visual resource's Name (e.g. "^HUM_F_ARM_Maid_" or "^HUM_F_Queen_Dress_")
--outfit  name of the outfit sheet (default: the common prefix of the matched names)
Visuals already done (facts.json and sheet.png present) are skipped unless --force.
Body Type 1 only (HUM_F) in this version.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BLENDER_CMD, CATALOG, ROOT, WORK, log, read_json, run, safe_name, write_json  # noqa: E402
import convert  # noqa: E402
import parts as PARTS  # noqa: E402
import names as NAMES  # noqa: E402
import facts as F  # noqa: E402

TILE = (600, 800)
DO_PARTS = True
CULL_BACKFACES = False      # --vanilla: Larian's two-shell cloth is drawn with back faces culled (render_sheet.add_cull)
SHEET_W = 2400
BAND = 34


def font(size):
    for name in ("arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def palette(n):
    return [colorsys.hsv_to_rgb((i * 0.618034) % 1.0, 0.65, 0.95) for i in range(max(n, 1))]


def nm_mode(png):
    """'ag' when X sits in alpha and red is empty (bg3-ag packing), else 'rgb'."""
    im = Image.open(png)
    im.thumbnail((256, 256))
    a = np.asarray(im.convert("RGBA"), dtype=np.float32)
    red, alpha = a[..., 0], a[..., 3]
    return "ag" if red.mean() < 8 and alpha.std() > 2 else "rgb"


def blender(job_path: Path, log_path: Path):
    r = run([BLENDER_CMD, "--background", "--factory-startup", "--python",
             ROOT / "tools" / "catalog" / "render_sheet.py", "--", job_path], timeout=3600)
    log_path.write_text((r.stdout or "") + "\n" + (r.stderr or ""), encoding="utf-8")
    if r.returncode != 0 or "Traceback" in (r.stdout or "") + (r.stderr or ""):
        raise RuntimeError(f"Blender failed, see {log_path}")


# ---------------- per visual ----------------

def item_icon(idx, items, out: Path):
    """The first item's own icon (the template's Icon name in the mod's GUI ItemIcons), as PNG; None if absent."""
    for it in items:
        icon = (idx.templates.get(it["template_uuid"]) or {}).get("attrs", {}).get("Icon")
        for stem in filter(None, (icon, (it["template_name"] or "") + "_Icon")):
            hits = sorted(idx.mod_dir.glob("Mods/*/GUI/**/ItemIcons/*"), key=lambda q: "Tooltips" not in str(q))
            hit = next((q for q in hits if q.stem.lower() == stem.lower()), None)
            if hit:
                png = F.to_png(hit, WORK / "icons")
                Image.open(png).convert("RGBA").save(out)
                return {"file": str(out), "source": str(hit), "item": it["template_name"]}
    return None


RENAME: dict = {}


def do_visual(idx, vid, mod_key, force) -> dict | None:
    t0 = time.time()
    vrec = F.visual_record(idx, vid)
    if vid in RENAME:
        # two visuals of one mod share a Name (Phantom of Ruins: HUM_F_Phan_Body from Body.GR2 and Body_2.GR2);
        # the later ones are filed under their GR2's name
        vrec["bank_name"], vrec["name"] = vrec["name"], RENAME[vid]
    name = vrec["name"]
    vdir = CATALOG / mod_key / safe_name(name)
    if (vdir / "facts.json").is_file() and (vdir / "sheet.png").is_file() and not force:
        log(f"skip {name} (done; --force to redo)")
        f = read_json(vdir / "facts.json")
        return f
    log(f"== {name}")
    vdir.mkdir(parents=True, exist_ok=True)
    work = WORK / mod_key
    gr2, gr2_rec = F.resolve_gr2(idx, vrec["source_file"])
    if gr2 is None:
        write_json(vdir / "facts.json", {"visual": vrec, "error": "GR2 named by SourceFile not found", "gr2": gr2_rec})
        return None
    route = convert.convert_gr2(gr2, work / "dae", force=force)
    bundle = read_json(work / "dae" / f"{gr2.stem}.json")
    npz = str(work / "dae" / f"{gr2.stem}.npz")
    t_conv = time.time() - t0

    objects = {o["object_id"]: o for o in vrec["objects"]}
    mats = {}
    meshes = []
    cols = palette(len(bundle["meshes"]))
    for k, m in enumerate(bundle["meshes"]):
        oid = f"{gr2.stem}.{m['name']}.{m['export_order']}"
        obj = objects.get(oid)
        if obj is None:
            # Collada writes a space in a mesh name as "_" (Witching Hour: bank "Witching Hour_Body", DAE
            # "Witching_Hour_Body"), so match again with spaces folded
            fold = {k.replace(" ", "_"): k for k in objects}
            if oid.replace(" ", "_") in fold:
                oid = fold[oid.replace(" ", "_")]
                obj = objects[oid]
        if obj is None:
            # the bank names the mesh differently from the GR2 (Cursed Apron shoes: bank "...Apron_Shoes.0", GR2
            # "GF_Apron_02_Boots"): fall back to the object with the same export order, and say so
            by_order = [k for k in objects if k.rsplit(".", 1)[-1] == str(m["export_order"])]
            if len(by_order) == 1 and not any(k.split(".")[1] == m["name"] for k in objects if k.count(".") >= 2):
                log(f"   mesh {m['name']} matched to bank object {by_order[0]} by export order (names differ)")
                oid = by_order[0]
                obj = objects[oid]
        mid = obj["material_id"] if obj else None
        if mid and mid not in mats:
            mats[mid] = F.material_record(idx, mid, work / "tex")
        proxy_for = vrec["cloth_proxy_mapping"].get(oid)
        rec = {k2: v for k2, v in m.items()}
        rec.update({"object_id": oid if obj else None,
                    "object_id_why": None if obj else "no Objects entry for this mesh: not drawn by the game "
                    "(e.g. a cloth physics proxy)",
                    "lod": obj["lod"] if obj else None, "material_uuid": mid,
                    "material_name": mats[mid]["name"] if mid else None,
                    "shader": mats[mid]["shader"] if mid else None,
                    "cloth_flag": "Cloth" in m["div_model_types"], "cloth_physics_proxy": "ClothPhysics" in m["div_model_types"],
                    "cloth_proxy_mapping": proxy_for,
                    "cloth_proxy_mapping_why": None if proxy_for else "not a ClothProxyMapping key in the visual",
                    "cloth_params": next((c for c in vrec["cloth_params"] if c.get("UUID") == oid), None)})
        meshes.append(rec)
    items = F.items_for_visual(idx, vid)
    dye_item = items[0] if items else None
    dyes = F.template_dyes(idx, dye_item["template_uuid"]) if dye_item else {}
    # textures and tint per material
    for mid, mrec in mats.items():
        shader = (mrec.get("shader") or "").lower()
        mrec["skin_piece"] = "skin" in shader or "skin" in Path(shader).name
        if mrec.get("in_mod"):
            mrec["dye_item"] = dye_item["template_name"] if dye_item else None
            mrec["dye_item_why"] = None if dye_item else "no item lists this visual: material values used"
            mrec["tint"] = F.tinted_base(mrec, work / "tex" / f"{safe_name(mrec['name'])}_tinted.png", dyes)
            nm = next((t for t in mrec["textures"] if t.get("parameter") == "normalmap" and t.get("png")), None)
            mrec["nm_mode"] = nm_mode(nm["png"]) if nm else None
    codes, unknown = F.hide_codes(vrec["vertex_mask_slots"])
    entries = []
    for k, m in enumerate(meshes):
        mrec = mats.get(m["material_uuid"]) or {}
        nm = next((t for t in mrec.get("textures", []) if t.get("parameter") == "normalmap" and t.get("png")), None)
        base = (mrec.get("tint") or {}).get("tinted")
        skin_like = bool(mrec.get("skin_piece"))
        m["skin_piece"] = skin_like
        entries.append({"npz": npz, "index": k, "label": f"{k}:{m['name']}", "rendered": m["object_id"] is not None or not objects,
                        "colour": cols[k], "base_png": base, "nm_png": nm["png"] if nm else None,
                        "nm_mode": mrec.get("nm_mode"),
                        "alpha_test": "alphatest" in (mrec.get("shader") or "").lower(),
                        "flat": (0.78, 0.6, 0.5) if (skin_like or not mrec.get("in_mod")) else (0.6, 0.6, 0.6),
                        "subject": not skin_like and not m["cloth_physics_proxy"],
                        "cull_backfaces": CULL_BACKFACES})
    slot = vrec["slot"]
    item_slot = next((i["slot"] for i in items if i.get("slot")), None)
    job = {"mode": "visual", "body_npz": str(convert.body_bundle()), "hide_codes": codes, "meshes": entries,
           "out_dir": str(work / "tiles" / safe_name(name)), "closeup_dir": str(vdir / "closeups"),
           "result": str(work / "tiles" / safe_name(name) / "result.json"), "tile": TILE, "slot": item_slot or slot}
    pblock = PARTS.prepare(name, meshes, npz, mod_key) if DO_PARTS else None
    if pblock:
        job.update(pblock)
    if (vdir / "closeups").is_dir():
        for f in (vdir / "closeups").glob("*"):
            f.unlink()
    jp = work / "jobs" / f"{safe_name(name)}.json"
    write_json(jp, job)
    t1 = time.time()
    blender(jp, work / "jobs" / f"{safe_name(name)}.log")
    t_blender = time.time() - t1
    res = read_json(Path(job["result"]))
    res["closeups"] = pair_closeups(res["closeups"], vdir / "closeups", name)
    for m in meshes:
        meas = res["measures"].get(f"{meshes.index(m)}:{m['name']}", {})
        m["off_skin_mm"] = meas.get("off_skin_mm")
        m["thickness"] = meas.get("thickness") if m["object_id"] or not objects else None
        if m["thickness"] is None:
            m["thickness_why"] = "not drawn by the game (no Objects entry): left out of the garment's thickness"
        m["faces_wound_against_normals_share"] = meas.get("faces_wound_against_normals_share")
    body = read_json(convert.WORK / "body_HUM_F.json")
    facts = {
        "mod": {"key": mod_key, **idx.meta},
        "visual": {"name": name, "uuid": vid, "slot": slot, "source_file": vrec["source_file"], "gr2": gr2_rec,
                   "supports_vertex_color_mask": vrec["supports_vertex_color_mask"],
                   "vertex_mask_slots": vrec["vertex_mask_slots"],
                   "vertex_mask_hidden_body_codes": codes, "vertex_mask_slots_not_body_regions": unknown,
                   "lod_entries": sorted({o["lod"] for o in vrec["objects"] if o["lod"] is not None}),
                   "lod_distances": vrec["lod_distances"], "lod_distances_why": vrec["lod_distances_why"],
                   "lsx": vrec["lsx"]},
        "items": items,
        "items_why": None if items else "no root template in the mod lists this visual for HUM_F",
        "conversion": route,
        "meshes": meshes,
        "materials": list(mats.values()),
        "totals": {"triangles_drawn": sum(m["triangles"] for m in meshes if m["object_id"] or not objects),
                   "triangles_all_meshes": sum(m["triangles"] for m in meshes)},
        "conventions": {
            "frame": "game frame from the DAE, x mirrored at read (convert.py notes): +Y up, metres, x > 0 is her right, she faces -Z (measured on the HUM_F body: " + body["front"] + ")",
            "bounding_box": "min/max per axis in that game frame",
            "vertices": "position entries in Divine's DAE (one per GR2 vertex as exported); triangles do not depend on splits",
            "off_skin_mm": "signed distance from each vertex to the nearest point on the full HUM_F body (LOD0, rest pose), "
                           "positive outside (by the nearest body face's normal); median, p10, p90 over the mesh's vertices",
            "thickness": "for each vertex, a ray from 0.1 mm inside along minus its own (game) normal, up to 6 mm, against all "
                         "drawn meshes of this visual; share_any = it hits any surface; share_facing_back = the hit face's "
                         "normal points against the vertex normal (a turned-over or closed shell rather than a parallel lining); "
                         "band_z_1.30_1.60 = the same over vertices between 1.30 and 1.60 m up (the earlier study's region)",
            "colour": "COLOR_0 from the DAE (RGB only)",
            "hidden_body": "VertexMask slots mapped to the body's COLOR_0 green codes (docs/outfit-art-workflow.md); "
                           "decolletage_01 or _02 hides both 110 and 130 (which is which is not recorded)",
            "tint": "textured panels: BM x dye defaults weighted by MSK cones (docs/outfit-art-workflow.md, Dye masks), "
                    "multiplied in linear; meshes with a material outside the mod are drawn flat (skin-like tone)",
        },
        "renders": {"sheet": str(vdir / "sheet.png"), "closeups": res["closeups"],
                    "closeups_strip": str(vdir / "closeups" / "strip.png"),
                    "closeups_tried": res["closeups_tried"], "closeups_rejected": res["closeups_rejected"],
                    "closeup_gate": "rejected when the subject mesh covers under 35% of the frame (160 px mask pass)",
                    "tiles_timing": res["timings"]},
    }
    for m in meshes:
        P = np.load(npz)[f"m{meshes.index(m)}_positions"]
        m["bounding_box"] = {"min": [round(float(x), 4) for x in P.min(0)], "max": [round(float(x), 4) for x in P.max(0)]}
    facts["icon"] = item_icon(idx, items, vdir / "icon.png")
    if facts["icon"] is None:
        facts["icon_why"] = "no ItemIcons file named by the item's Icon (the mod may use only an icon atlas)"
    compose_visual(facts, res, vdir / "sheet.png", npz)
    facts["timing_s"] = {"convert": round(t_conv, 1), "blender": round(t_blender, 1), "total": round(time.time() - t0, 1)}
    write_json(vdir / "facts.json", facts)
    if DO_PARTS:
        tp = time.time()
        recs = PARTS.do_parts(vdir, facts, mod_key, pblock)
        facts["parts"] = {"count": len(recs), "file": str(vdir / "parts" / "parts.json"),
                          "sheet": str(vdir / "parts" / "sheet.png")}
        facts["timing_s"]["parts"] = round(time.time() - tp, 1)
        facts["timing_s"]["total"] = round(time.time() - t0, 1)
        write_json(vdir / "facts.json", facts)
    r = run([sys.executable, ROOT / "outfit.py", "strip-metadata", vdir, WORK / mod_key / "tiles" / safe_name(name)])
    if r.returncode:
        log(f"   strip-metadata failed: {r.stdout[-300:]} {r.stderr[-300:]}")
    log(f"   {name}: {facts['timing_s']}")
    return facts


def pair_closeups(cl, cdir, name):
    """Each close-up as clay | clay + NM side by side with a caption; then all of them in strip.png."""
    out, pairs = [], []
    f, f2 = font(22), font(19)
    for k, c in enumerate(cl, 1):
        a, b = Image.open(c["files"]["clay"]).convert("RGB"), Image.open(c["files"]["claynm"]).convert("RGB")
        W, H = a.size
        im = Image.new("RGB", (2 * W + 10, H + 70), "white")
        im.paste(a, (0, 70))
        im.paste(b, (W + 10, 70))
        d = ImageDraw.Draw(im)
        d.text((8, 6), f"{k}. {c['kind']}  -  {c['mesh']}", fill=(0, 0, 0), font=f)
        gate = "" if c.get("gate") == "passed" else f"  [coverage {c['coverage']:.0%}: {c.get('gate')}]"
        d.text((8, 38), f"{c['where']}; frame {c['frame_cm']:.0f} cm; left: clay, raking light; right: clay + NM{gate}",
               fill=(60, 60, 60), font=f2)
        path = cdir / f"closeup_{k:02d}.png"
        im.save(path)
        for p in c["files"].values():
            Path(p).unlink()
        c = {**c, "file": str(path)}
        c.pop("files")
        out.append(c)
        pairs.append(im)
    if pairs:
        W, H = pairs[0].size
        cols = 2
        rows = (len(pairs) + cols - 1) // cols
        strip = Image.new("RGB", (cols * W + 20, 60 + rows * (H + 20)), "white")
        ImageDraw.Draw(strip).text((10, 12), f"{name}: close-ups", fill=(0, 0, 0), font=font(30))
        for i, im in enumerate(pairs):
            strip.paste(im, ((i % cols) * (W + 20), 60 + (i // cols) * (H + 20)))
        strip.thumbnail((2400, 99999))
        strip.save(cdir / "strip.png")
    return out


# ---------------- sheets ----------------

def paste_tile(sheet, d, path, label, x, y, size=TILE):
    im = Image.open(path).convert("RGB")
    if im.size != size:
        im = im.resize(size)
    sheet.paste(im, (x, y))
    d.rectangle([x, y + size[1], x + size[0], y + size[1] + BAND], fill="white")
    d.text((x + 6, y + size[1] + 7), label, fill=(0, 0, 0), font=font(17))


def uv_panel(npz, mesh_ids, size=600):
    im = Image.new("RGB", (size, size), (250, 250, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, size - 1, size - 1], outline=(160, 160, 160))
    data = np.load(npz)
    cols = palette(max(mesh_ids) + 1 if mesh_ids else 1)
    for k in mesh_ids:
        key = f"m{k}_corner_uv0"
        if key not in data:
            continue
        uv = data[key].reshape(-1, 3, 2)
        c = tuple(int(255 * x * 0.7) for x in cols[k])
        for t in uv:
            pts = [(float(u) * size, (1.0 - float(v)) * size) for u, v in t]   # V is bottom-up in the DAE
            d.line(pts + [pts[0]], fill=c, width=1)
    return im


def thumb(png, size=600, nm=False):
    if not png:
        im = Image.new("RGB", (size, size), (235, 235, 235))
        ImageDraw.Draw(im).text((20, size // 2), "not readable", fill=(0, 0, 0), font=font(20))
        return im
    im = Image.open(png)
    if nm and im.mode == "RGBA":
        a = np.asarray(im)
        if a[..., 0].mean() < 8 and a[..., 3].std() > 2:      # bg3-ag normal map: show X (alpha) as red
            a = a.copy()
            a[..., 0] = a[..., 3]
            a[..., 2] = 255
            im = Image.fromarray(a)
    return im.convert("RGB").resize((size, size))


def compose_visual(facts, res, out, npz):
    tiles = res["tiles"]
    mats = facts["materials"]
    n_uv = len(mats)
    th = TILE[1] + BAND
    head = 110
    leg_h = 60 + 28 * len(facts["meshes"])
    H = head + 3 * th + leg_h + n_uv * (600 + BAND) + 10
    sheet = Image.new("RGB", (SHEET_W, H), "white")
    d = ImageDraw.Draw(sheet)
    v = facts["visual"]
    d.text((14, 10), f"{v['name']}  ({facts['mod'].get('name')}, by {facts['mod'].get('author') or 'author not stated'})",
           fill=(0, 0, 0), font=font(30))
    items = ", ".join(f"{i['display_name'] or i['template_name']} [{i['slot'] or '?'}]" for i in facts["items"]) or "no HUM_F item lists it"
    d.text((14, 50), f"Items: {items}", fill=(40, 40, 40), font=font(18))
    d.text((14, 76), f"Triangles drawn {facts['totals']['triangles_drawn']:,}; hidden body regions: "
           f"{', '.join(v['vertex_mask_slots']) or 'none'}" + ("" if v["vertex_mask_hidden_body_codes"] else
           " (none of them are body regions: full body shown)"), fill=(40, 40, 40), font=font(18))
    if facts.get("icon"):
        ic = Image.open(facts["icon"]["file"]).convert("RGBA")
        ic.thumbnail((104, 104))
        sheet.paste(ic, (SHEET_W - 110, 3), ic)
        d.text((SHEET_W - 330, 80), "item icon (the modder's) ->", fill=(90, 90, 90), font=font(15))
    order = [t for t in tiles if t[0].startswith("clay,")] + [t for t in tiles if t[0].startswith("one colour")] + \
            [t for t in tiles if t[0].startswith("garment alone")] + [t for t in tiles if t[0].startswith("textured")] + \
            [t for t in tiles if t[0].startswith("clay + normal")]
    for i, (lab, p) in enumerate(order):
        r, c = divmod(i, 4)
        paste_tile(sheet, d, p, lab, c * TILE[0], head + r * th)
    # legend in the last two cells of row 3
    lx, ly = 14, head + 3 * th + 10
    d.text((lx, ly), "Meshes (colour panel): triangles | material | flags | off the skin, median (p10 to p90) mm | "
           "thickness share (any surface within 6 mm behind)", fill=(0, 0, 0), font=font(19))
    cols = palette(len(facts["meshes"]))
    for k, m in enumerate(facts["meshes"]):
        y = ly + 34 + k * 28
        d.rectangle([lx, y, lx + 22, y + 22], fill=tuple(int(255 * x) for x in cols[k]))
        flags = []
        if m["cloth_flag"]:
            flags.append("cloth")
        if m["cloth_physics_proxy"]:
            flags.append("physics proxy")
        if m["object_id"] is None:
            flags.append("NOT DRAWN")
        if m.get("skin_piece"):
            flags.append("skin piece")
        th_ = m.get("thickness") or {}
        os_ = m.get("off_skin_mm") or {}
        mat = m["material_name"] or "-"
        mat = mat if len(mat) <= 48 else mat[:22] + "..." + mat[-22:]
        share = th_.get("share_any_surface_within_6mm_behind")
        cells = [f"{m['name']}", f"{m['triangles']:,} tris", mat, ", ".join(flags) or "-",
                 f"{os_.get('median', '-')} ({os_.get('p10', '-')} to {os_.get('p90', '-')}) mm",
                 "-" if share is None else f"{share:.0%}"]
        for x, cell in zip((lx + 30, 520, 700, 1280, 1560, 2050), cells):
            d.text((x, y), cell, fill=(0, 0, 0), font=font(16))
    y0 = head + 3 * th + leg_h
    for j, mrec in enumerate(mats):
        y = y0 + j * (600 + BAND)
        ids = [k for k, m in enumerate(facts["meshes"]) if m["material_uuid"] == mrec["uuid"]]
        bm = next((t for t in mrec.get("textures", []) if t.get("parameter") == "basecolor"), {})
        nm = next((t for t in mrec.get("textures", []) if t.get("parameter") == "normalmap"), {})
        sheet.paste(uv_panel(npz, ids), (0, y))
        if mrec.get("skin_piece") and not mrec.get("in_mod"):
            d.rectangle([600, y, 1799, y + 599], fill=(244, 236, 230))
            d.text((630, y + 260), f"Skin piece: vanilla skin material {mrec.get('name')}", fill=(0, 0, 0), font=font(24))
            d.text((630, y + 300), f"{Path(mrec.get('shader') or '').name} - the body's own maps, not shipped by the mod",
                   fill=(60, 60, 60), font=font(18))
        else:
            sheet.paste(thumb((mrec.get("tint") or {}).get("tinted") or bm.get("png")), (600, y))
            sheet.paste(thumb(nm.get("png"), nm=True), (1200, y))
        lab = f"UV0 of {', '.join(facts['meshes'][k]['name'] for k in ids)}"
        d.text((6, y + 600 + 7), lab[:60], fill=(0, 0, 0), font=font(17))
        if not (mrec.get("skin_piece") and not mrec.get("in_mod")):
          d.text((606, y + 600 + 7), f"BM {bm.get('width')}x{bm.get('height')} {bm.get('format')}" +
               (" x dye defaults" if (mrec.get("tint") or {}).get("dyed") else " (grey, undyed)"), fill=(0, 0, 0), font=font(17))
        if not (mrec.get("skin_piece") and not mrec.get("in_mod")):
          d.text((1206, y + 600 + 7), f"NM {nm.get('width')}x{nm.get('height')} {nm.get('format')} ({mrec.get('nm_mode')})",
               fill=(0, 0, 0), font=font(17))
        tx, ty = 1820, y + 10
        info = [f"Material: {mrec['name']}", f"Shader: {Path(mrec.get('shader') or '-').name}", ""]
        for t in mrec.get("textures", []):
            info.append(f"{t.get('parameter') or '(unnamed)'}: {Path(t.get('file') or '').name or t.get('why')}"[:64])
            if t.get("width"):
                info.append(f"    {t['width']}x{t['height']} {t['format']}")
        if not mrec.get("in_mod"):
            info.append(mrec.get("why", ""))
        if mrec.get("tint", {}).get("dyes_used"):
            info.append("")
            info.append("Dyes (from " + (mrec.get("dye_item") or "material") + "):")
            for pk, pv in mrec["tint"]["dyes_used"].items():
                if pk in mrec["tint"].get("msk_share_per_parameter", {}):
                    info.append(f"  {pk}: {' '.join(f'{x:.2f}' for x in pv['value'][:3])}")
        for i, line in enumerate(info[:30]):
            d.text((tx, ty + i * 19), line[:64], fill=(0, 0, 0), font=font(15))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


# ---------------- outfit ----------------

def do_outfit(idx, mod_key, name, vids, force, facts_by_vid, only_items=None):
    out_dir = CATALOG / mod_key / f"_outfit_{safe_name(name)}"
    if (out_dir / "sheet.png").is_file() and not force:
        log(f"skip outfit {name}")
        return read_json(out_dir / "outfit.json")
    # items that list any matched visual for HUM_F; one per slot: the one that lists the most matched visuals
    items = {}
    for vid in vids:
        for it in F.items_for_visual(idx, vid):
            items[it["template_uuid"]] = it
    if only_items:
        items = {k: it for k, it in items.items() if it["template_name"] in only_items}
        missing = set(only_items) - {it["template_name"] for it in items.values()}
        if missing:
            raise RuntimeError(f"--items not found among items listing the matched visuals: {sorted(missing)}")
    by_slot = {}
    for it in items.values():
        n = sum(1 for x in it["hum_f_visuals"] if x["uuid"] in vids)
        s = it["slot"] or "?"
        if s not in by_slot or n > by_slot[s][0]:
            by_slot[s] = (n, it)
    chosen = [it for _, it in by_slot.values()]
    wear = []
    for it in chosen:
        for x in it["hum_f_visuals"]:
            if x["uuid"] in vids and x["uuid"] not in wear:
                wear.append(x["uuid"])
    entries, codes = [], set()
    k = 0
    for vid in wear:
        f = facts_by_vid.get(vid)
        if not f:
            continue
        codes.update(f["visual"]["vertex_mask_hidden_body_codes"])
        npz = str(WORK / mod_key / "dae" / (Path(f["visual"]["gr2"]["used"]).stem + ".npz"))
        mats = {m["uuid"]: m for m in f["materials"]}
        for i, m in enumerate(f["meshes"]):
            mrec = mats.get(m["material_uuid"]) or {}
            nm = next((t for t in mrec.get("textures", []) if t.get("parameter") == "normalmap" and t.get("png")), None)
            entries.append({"npz": npz, "index": i, "label": f"{k}:{f['visual']['name']}:{m['name']}",
                            "rendered": m["object_id"] is not None, "colour": palette(60)[k % 60],
                            "base_png": (mrec.get("tint") or {}).get("tinted"), "nm_png": nm["png"] if nm else None,
                            "nm_mode": mrec.get("nm_mode"), "alpha_test": "alphatest" in (mrec.get("shader") or "").lower(),
                            "flat": (0.78, 0.6, 0.5) if not mrec.get("in_mod") else (0.6, 0.6, 0.6)})
            k += 1
    work = WORK / mod_key
    job = {"mode": "outfit", "body_npz": str(convert.body_bundle()), "hide_codes": sorted(codes), "meshes": entries,
           "out_dir": str(work / "tiles" / f"_outfit_{safe_name(name)}"),
           "result": str(work / "tiles" / f"_outfit_{safe_name(name)}" / "result.json"), "tile": TILE}
    jp = work / "jobs" / f"_outfit_{safe_name(name)}.json"
    write_json(jp, job)
    blender(jp, work / "jobs" / f"_outfit_{safe_name(name)}.log")
    res = read_json(Path(job["result"]))
    th = TILE[1] + BAND
    sheet = Image.new("RGB", (SHEET_W, 90 + 2 * th), "white")
    d = ImageDraw.Draw(sheet)
    d.text((14, 10), f"Outfit: {name}  ({idx.meta.get('name')}, by {idx.meta.get('author') or 'author not stated'}) - HUM_F",
           fill=(0, 0, 0), font=font(30))
    d.text((14, 52), "Worn: " + "; ".join(f"{it['display_name'] or it['template_name']} [{it['slot']}]" for it in chosen)[:230],
           fill=(40, 40, 40), font=font(17))
    for i, (lab, p) in enumerate(res["tiles"]):
        r, c = divmod(i, 4)
        paste_tile(sheet, d, p, lab, c * TILE[0], 90 + r * th)
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet.save(out_dir / "sheet.png")
    rec = {"name": name, "mod": mod_key, "items_worn": [{k2: it[k2] for k2 in ("template_name", "display_name", "slot", "template_uuid")}
                                                         for it in chosen],
           "visuals_worn": [facts_by_vid[v]["visual"]["name"] for v in wear if v in facts_by_vid],
           "items_considered": [it["template_name"] for it in items.values()],
           "rule": ("--items: " + ", ".join(only_items)) if only_items else
                   "one item per Slot: the item listing the most matched visuals for HUM_F", "sheet": str(out_dir / "sheet.png"),
           "timing_s": res["timings"]}
    write_json(out_dir / "outfit.json", rec)
    return rec


# ---------------- index ----------------

def update_parts_index(mod_key, done):
    """parts_index.json and _unmatched.json, rebuilt from every visual on disk with names.json joined (names.py)."""
    NAMES.rebuild()


def update_index(entries, outfits):
    path = CATALOG / "index.json"
    data = read_json(path, {"visuals": [], "outfits": []})
    keep = {(e["mod"], e["visual"]) for e in entries}
    data["visuals"] = [e for e in data["visuals"] if (e["mod"], e["visual"]) not in keep] + entries
    okeep = {(o["mod"], o["name"]) for o in outfits}
    data["outfits"] = [o for o in data["outfits"] if (o["mod"], o["name"]) not in okeep] + outfits
    data["updated"] = time.strftime("%Y-%m-%d %H:%M")
    write_json(path, data)


def index_entry(mod_key, f):
    return {"mod": mod_key, "mod_name": f["mod"].get("name"), "author": f["mod"].get("author"), "visual": f["visual"]["name"],
            "uuid": f["visual"]["uuid"], "items": [i["display_name"] or i["template_name"] for i in f["items"]],
            "slots": sorted({i["slot"] for i in f["items"] if i["slot"]}),
            "meshes": len(f["meshes"]), "triangles_drawn": f["totals"]["triangles_drawn"],
            "cloth_meshes": sum(1 for m in f["meshes"] if m["cloth_flag"]),
            "vertex_mask_slots": f["visual"]["vertex_mask_slots"], "conversion": f["conversion"]["geometry_from"],
            "facts": str(CATALOG / mod_key / safe_name(f["visual"]["name"]) / "facts.json"),
            "sheet": f["renders"]["sheet"], "closeups": str(Path(f["renders"]["sheet"]).parent / "closeups"),
            "seconds": f.get("timing_s", {}).get("total"),
            "icon": (f.get("icon") or {}).get("file"),
            "parts": [{k: r[k] for k in ("id", "body_zone", "side", "triangles", "size_cm", "fused", "image")}
                      for r in (read_json(Path(f["parts"]["file"])) or {"parts": []})["parts"]] if f.get("parts") else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mod")
    ap.add_argument("--lsx")
    ap.add_argument("--match", default=".")
    ap.add_argument("--vanilla", action="store_true", help="Larian's garments listed by FTCC (vanilla.py); key 'vanilla'")
    ap.add_argument("--chunk", type=int, help="with --vanilla: chunk N of reference/game/catalog/vanilla/_chunks.json")
    ap.add_argument("--list", help="with --vanilla: file of visual names, one per line")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--outfit")
    ap.add_argument("--no-outfit", action="store_true")
    ap.add_argument("--items", help="comma-separated root template names the outfit sheet wears "
                                    "(default: one item per slot, the one listing the most matched visuals)")
    ap.add_argument("--no-parts", action="store_true", help="skip the parts stage (on by default)")
    a = ap.parse_args()
    global DO_PARTS
    DO_PARTS = not a.no_parts
    rx = re.compile(a.match)
    if a.vanilla:
        import vanilla as VAN
        VAN.install_hooks()
        global CULL_BACKFACES
        CULL_BACKFACES = True
        idx, mod_key = VAN.VanillaIndex(), "vanilla"
        pick = set(VAN.chunk_ids(a.chunk)) if a.chunk else None
        # one name per line: some of Larian's visual names hold a space ("HUM_F_CLT_Humans_ Underwear_A")
        names_ok = ({ln.strip() for ln in Path(a.list).read_text(encoding="utf-8").splitlines() if ln.strip()}
                    if a.list else None)
        vids = [vid for vid, v in idx.visuals.items() if rx.search(v["attrs"].get("Name") or "")
                and (pick is None or vid in pick) and (names_ok is None or v["attrs"].get("Name") in names_ok)]
        VAN.prefetch(idx, vids)
    else:
        if not (a.mod and a.lsx):
            ap.error("--mod and --lsx are required without --vanilla")
        mod_dir, lsx_dir = Path(a.mod).resolve(), Path(a.lsx).resolve()
        mod_key = safe_name(mod_dir.name)
        idx = F.ModIndex(mod_dir, lsx_dir)
        vids = [vid for vid, v in idx.visuals.items() if rx.search(v["attrs"].get("Name") or "")]
    vids.sort(key=lambda v: idx.visuals[v]["attrs"].get("Name"))
    log(f"{len(vids)} visuals match {a.match!r}")
    from collections import Counter
    names = Counter(idx.visuals[v]["attrs"].get("Name") for v in vids)
    for vid in vids:
        nm = idx.visuals[vid]["attrs"].get("Name")
        stem = Path(idx.visuals[vid]["attrs"].get("SourceFile") or "").stem
        if names[nm] > 1 and stem and stem != nm and stem not in names:
            RENAME[vid] = stem
            log(f"visual name {nm} is used {names[nm]} times: filing the one from {stem}.GR2 as {stem}")
    t0 = time.time()
    done, entries, failed = {}, [], []
    for vid in vids:
        try:
            f = do_visual(idx, vid, mod_key, a.force)
        except Exception as e:  # keep going; report at the end
            import traceback
            traceback.print_exc()
            failed.append((idx.visuals[vid]["attrs"].get("Name"), str(e)))
            continue
        if f:
            done[vid] = f
            entries.append(index_entry(mod_key, f))
    outfits = []
    if not a.no_outfit and done:
        names = [idx.visuals[v]["attrs"].get("Name") for v in done]
        name = a.outfit or os.path.commonprefix(names).rstrip("_") or "outfit"
        try:
            outfits.append(do_outfit(idx, mod_key, name, list(done), a.force, done,
                                     a.items.split(",") if a.items else None))
        except Exception as e:
            import traceback
            traceback.print_exc()
            failed.append((f"outfit {name}", str(e)))
    update_index(entries, [{"mod": o["mod"], "name": o["name"], "sheet": o["sheet"], "visuals": o["visuals_worn"]} for o in outfits])
    if DO_PARTS:
        update_parts_index(mod_key, done)
    r = run([sys.executable, ROOT / "outfit.py", "strip-metadata", CATALOG / mod_key, WORK / mod_key])
    log(r.stdout.strip()[-300:])
    log(f"done {len(done)} visuals in {time.time() - t0:.0f} s; failed: {failed or 'none'}")


if __name__ == "__main__":
    main()
