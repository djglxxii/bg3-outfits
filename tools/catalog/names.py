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

NAME_KEYS = ("name", "type", "also", "features", "construction", "notes", "reference_value")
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
            if hit is not None:
                used.add(hit)
                names.update({k: entries[hit].get(k) for k in NAME_KEYS})
            rec = {"mod": mod, "mod_name": f["mod"].get("name"), "author": f["mod"].get("author"),
                   "visual": f["visual"]["name"], "items": items, "slot": f["visual"].get("slot"),
                   "visual_sheet": str(vdir / "sheet.png"), "parts_sheet": str(vdir / "parts" / "sheet.png"),
                   "outfit_sheets": osheets.get((mod, f["visual"]["name"]), []),
                   **r, "names": names, "names_matched_by": how}
            parts_out.append(rec)
            if hit is None or is_blank(names):
                unnamed.append({"id": r["id"], "mod": mod, "reason": "no names entry" if hit is None else "fields all null"})
        for i, e in enumerate(entries):
            if i not in used:
                unmatched_names.append({"mod": mod, "visual": f["visual"]["name"], **e})
    write_json(CATALOG / "parts_index.json", {"updated": time.strftime("%Y-%m-%d %H:%M"), "parts": parts_out})
    write_json(CATALOG / "_unmatched.json", {"updated": time.strftime("%Y-%m-%d %H:%M"),
                                             "names_without_a_part": unmatched_names, "parts_without_a_name": unnamed})
    if not quiet:
        print(f"{len(parts_out)} parts; {len(unmatched_names)} names entries match no part; "
              f"{len(unnamed)} parts unnamed")
    return parts_out


def vocabulary():
    v = read_json(VOCAB, {"terms": []})
    return v.get("terms", [])


if __name__ == "__main__":
    rebuild()
