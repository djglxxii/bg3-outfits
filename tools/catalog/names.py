"""Names live apart from measured facts. Each visual has parts/parts.json (measured, rewritten on every run) and
parts/names.json (written once with nulls by parts.py, then filled by a naming pass and never rewritten).

rebuild() scans every catalog/<mod>/<visual>/ on disk and writes:
  catalog/parts_index.json  every part's measured facts plus its visual's mod, author, items, sheet paths, and the
                            joined name fields ("names": {...}, "names_matched_by": "id+match" | "match" | "id" | null)
  catalog/_unmatched.json   names entries that no part matches, and parts with no names entry or with every
                            naming field still null

Join order per part: a names entry with the same id and the same match signature; else an entry with the same
signature (mesh, triangles, centroid_cm within 1 cm per axis) when ids shifted after a re-split; else the same id
(flagged "id", since the part may have changed).

  python tools/catalog/names.py          rebuild the two files and print a summary
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CATALOG, ROOT, read_json, write_json  # noqa: E402

NAME_KEYS = ("name", "type", "also", "features", "construction", "notes", "reference_value", "named_from")


def seen(names):
    """False when the part was named from its measurements, not from a picture of it."""
    return not str((names or {}).get("named_from") or "").lower().startswith("measurements")
VOCAB = ROOT / "tools" / "catalog" / "vocabulary.json"


def same_match(a, b):
    if not a or not b:
        return False
    return a.get("mesh") == b.get("mesh") and a.get("triangles") == b.get("triangles") and \
        all(abs(x - y) <= 1 for x, y in zip(a.get("centroid_cm", []), b.get("centroid_cm", [])))


def is_blank(entry):
    def blank(v):
        if v is None:
            return True
        if isinstance(v, dict):
            return all(blank(x) for x in v.values())
        if isinstance(v, list):
            return len(v) == 0
        return False
    return all(blank(entry.get(k)) for k in NAME_KEYS)


def shape_key(r):
    """Geometry only, independent of visual and part number: triangle count | bounding-box sides sorted, to 1 mm |
    centroid in the game frame, to 1 cm. Two different objects would need the same triangle count AND the same box to
    the millimetre AND the same place on the body to the centimetre to collide; a mirrored pair and its single side,
    or a left and a right piece, differ in centroid; identical medallions at different places differ in centroid."""
    size = sorted(round(float(x) * 10) for x in r["size_cm"])
    return f"{r['triangles']}|{size[0]}x{size[1]}x{size[2]}mm|{','.join(str(int(c)) for c in r['match']['centroid_cm'])}cm"


def visual_dirs():
    for facts in sorted(CATALOG.glob("*/*/facts.json")):
        if facts.parent.parent.name.startswith("_"):
            continue
        yield facts.parent


def outfit_sheets():
    out = {}
    idx = read_json(CATALOG / "index.json", {"outfits": []})
    for o in idx.get("outfits", []):
        for v in o.get("visuals", []):
            out.setdefault((o["mod"], v if isinstance(v, str) else v.get("visual")), []).append(o["sheet"])
    return out


def rebuild(quiet=False):
    parts_out, unmatched_names, unnamed = [], [], []
    osheets = outfit_sheets()
    for vdir in visual_dirs():
        f = read_json(vdir / "facts.json")
        pj = read_json(vdir / "parts" / "parts.json")
        if not f or not pj or "visual" not in f:
            continue
        mod = vdir.parent.name
        nj = read_json(vdir / "parts" / "names.json", {"entries": []})
        entries = nj.get("entries", [])
        used = set()
        items = [i.get("display_name") or i.get("template_name") for i in f.get("items", [])]
        for r in pj.get("parts", []):
            hit, how = None, None
            for i, e in enumerate(entries):
                if i not in used and e.get("id") == r["id"] and same_match(e.get("match"), r.get("match")):
                    hit, how = i, "id+match"
                    break
            if hit is None:
                for i, e in enumerate(entries):
                    if i not in used and same_match(e.get("match"), r.get("match")):
                        hit, how = i, "match"
                        break
            if hit is None:
                for i, e in enumerate(entries):
                    if i not in used and e.get("id") == r["id"]:
                        hit, how = i, "id"
                        break
            names = {k: None for k in NAME_KEYS}
            review = {}
            if hit is not None:
                used.add(hit)
                names.update({k: entries[hit].get(k) for k in NAME_KEYS})
                if entries[hit].get("needs_review"):
                    review = {"needs_review": True, "inherited_from": entries[hit].get("inherited_from")}
            rec = {"worn": bool(f.get("items")), "mod": mod, "mod_name": f["mod"].get("name"), "author": f["mod"].get("author"),
                   "visual": f["visual"]["name"], "items": items, "slot": f["visual"].get("slot"),
                   "visual_sheet": str(vdir / "sheet.png"), "parts_sheet": str(vdir / "parts" / "sheet.png"),
                   "outfit_sheets": osheets.get((mod, f["visual"]["name"]), []),
                   **r, "shape_key": shape_key(r), "names": names, "names_matched_by": how, **review}
            parts_out.append(rec)
        for i, e in enumerate(entries):
            if i not in used:
                unmatched_names.append({"mod": mod, "visual": f["visual"]["name"], **e})
    # shape groups: same mod + same shape_key. One primary (a visual an item wears first, then the lowest id); the
    # group's name applies to members whose own entry is blank (a member's own filled entry wins)
    groups = {}
    for rec in parts_out:
        groups.setdefault((rec["mod"], rec["shape_key"]), []).append(rec)
    for (mod, key), g in groups.items():
        g.sort(key=lambda r: (not r["worn"], r["id"]))
        named = next((r for r in g if not is_blank(r["names"])), None)
        for r in g:
            r["shape_group"] = f"{mod}|{key}"
            r["primary"] = r is g[0]
            r["same_as"] = [x["id"] for x in g if x is not r]
            r["also_in"] = sorted({x["visual"] for x in g if x["visual"] != r["visual"]})
            if is_blank(r["names"]) and named is not None:
                r["names"] = dict(named["names"])
                r["names_from"] = named["id"]
            if is_blank(r["names"]):
                unnamed.append({"id": r["id"], "mod": mod, "shape_group": r["shape_group"],
                                "reason": "no names entry" if r["names_matched_by"] is None else "fields all null"})
            elif r.get("needs_review"):
                unnamed.append({"id": r["id"], "mod": mod, "shape_group": r["shape_group"],
                                "reason": "name inherited after regrouping, review it", "inherited_from": r["inherited_from"]})
    write_json(CATALOG / "parts_index.json", {"updated": time.strftime("%Y-%m-%d %H:%M"), "parts": parts_out})
    write_json(CATALOG / "_unmatched.json", {"updated": time.strftime("%Y-%m-%d %H:%M"),
                                             "names_without_a_part": unmatched_names, "parts_without_a_name": unnamed})
    listed = {t for ts in read_json(VOCAB.with_name("types.json"), {"families": {}})["families"].values() for t in ts}
    stray = sorted({str((p.get("names") or {}).get("type")) for p in parts_out
                    if (p.get("names") or {}).get("name") and (p.get("names") or {}).get("type") not in listed})
    if not quiet:
        print(f"{len(parts_out)} parts in {len(groups)} shape groups; {len(unmatched_names)} names entries match no part; "
              f"{len(unnamed)} parts unnamed; {len(stray)} types not in types.json"
              + (": " + ", ".join(stray) + " (run tools/catalog/retype.py)" if stray else ""))
    return parts_out


def vocabulary():
    v = read_json(VOCAB, {"terms": []})
    return v.get("terms", [])


if __name__ == "__main__":
    rebuild()
    import backup  # noqa: E402
    behind = [1 for s, d in backup.pairs() if backup.text(s) != backup.text(d)]
    if behind:
        print(f"{len(behind)} names or notes files are not backed up in tools/catalog/data: run tools/catalog/backup.py")
