"""Look up garment parts in the catalogue.

  python tools/catalog/find.py "<words>" [--zone neck] [--mod <key>] [--separable] [--rigid|--skinned|--cloth] [--top 24]
  python tools/catalog/find.py --zone waist          everything in that zone
  python tools/catalog/find.py --terms               the vocabulary with how many parts use each term

Reads catalog/parts_index.json (run.py rebuilds it; `python tools/catalog/names.py` rebuilds it by hand after a
naming pass) with names.json joined. A query word scores, per part: 8 when it is the part's type, 5 when it is in
"also" or a feature's type, 3 when it is a vocabulary synonym of the part's type/also/features, 1 when it appears
in the name, notes, visual or item names, body zone, layer or mesh name (free text). Parts with no score are left
out; ties go to the higher reference_value, then fewer triangles. While names are still null only the free-text and
zone matches can hit.

Prints a table, writes a contact sheet of the hits' part images to catalog/_find/<slug>.png and prints its path last.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CATALOG, ROOT, read_json  # noqa: E402
import names as NAMES  # noqa: E402


def font(n):
    try:
        return ImageFont.truetype("arial.ttf", n)
    except OSError:
        return ImageFont.load_default()


def words_of(s):
    return [w for w in re.split(r"[^a-z0-9]+", (s or "").lower()) if w]


def kind(p):
    if p.get("cloth"):
        return "cloth"
    if p.get("rigid"):
        return "rigid"
    return "skinned" if p.get("rigid") is False else "?"


def synonyms_map():
    m = {}
    for t in NAMES.vocabulary():
        term = (t.get("term") or "").lower()
        if not term:
            continue
        for w in [term] + [s.lower() for s in t.get("synonyms") or []]:
            m.setdefault(w, set()).add(term)
    return m


def score(p, query, syn):
    if not query:
        return 1.0
    n = p.get("names") or {}
    typ = (n.get("type") or "").lower()
    also = {a.lower() for a in n.get("also") or []}
    feats = {(f.get("type") or "").lower() for f in n.get("features") or [] if isinstance(f, dict)}
    terms = {typ} | also | feats
    free = " ".join(str(x) for x in (n.get("name"), n.get("notes"), p.get("visual"), " ".join(p.get("items") or []),
                                     p.get("body_zone"), p.get("layer"), p.get("mesh"))).lower()
    total = 0.0
    phrase = " ".join(query)
    for w in [phrase] + (query if len(query) > 1 else []):
        if w == typ and typ:
            total += 8
        elif w in also or w in feats:
            total += 5
        elif terms & syn.get(w, set()):
            total += 3
        elif re.search(r"\b" + re.escape(w), free):
            total += 1
    return total


def contact_sheet(hits, out, title):
    W, H = 750, 345
    cols = 3
    rows = max(1, (len(hits) + cols - 1) // cols)
    sheet = Image.new("RGB", (cols * W, 50 + rows * (H + 10)), "white")
    d = ImageDraw.Draw(sheet)
    d.text((10, 10), title, fill=(0, 0, 0), font=font(26))
    for i, (s, p) in enumerate(hits):
        x, y = (i % cols) * W, 50 + (i // cols) * (H + 10)
        try:
            im = Image.open(p["image"]).convert("RGB")
            im = im.crop((0, 92, 1500, 592)).resize((W, 250))   # all three panels: context | clay+NM | textured
            sheet.paste(im, (x, y + 45))
        except (OSError, KeyError):
            d.text((x + 10, y + 120), "image missing", fill=(150, 0, 0), font=font(18))
        n = p.get("names") or {}
        d.text((x + 6, y + 2), f"{p['id']}", fill=(0, 0, 0), font=font(15))
        d.text((x + 6, y + 22), f"{n.get('name') or '-'} | {p.get('body_zone')} | {p.get('author') or p['mod']} | "
               f"{p['triangles']:,} tris | {kind(p)}" + (f" | also in {len(p['also_in'])} more" if p.get("also_in") else ""),
               fill=(70, 70, 70), font=font(14))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="?", default="")
    ap.add_argument("--zone")
    ap.add_argument("--mod")
    ap.add_argument("--separable", action="store_true")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--rigid", action="store_true")
    g.add_argument("--skinned", action="store_true")
    g.add_argument("--cloth", action="store_true")
    ap.add_argument("--top", type=int, default=24)
    ap.add_argument("--terms", action="store_true")
    ap.add_argument("--all", action="store_true", help="every row, not one per shape group")
    a = ap.parse_args()
    parts = read_json(CATALOG / "parts_index.json", {"parts": []})["parts"]
    if a.terms:
        counts = {}
        for p in parts:
            n = p.get("names") or {}
            for t in {n.get("type")} | set(n.get("also") or []) | {f.get("type") for f in n.get("features") or [] if isinstance(f, dict)}:
                if t:
                    counts[t.lower()] = counts.get(t.lower(), 0) + 1
        terms = NAMES.vocabulary()
        if not terms:
            print("vocabulary is empty (tools/catalog/vocabulary.json); naming pass not run yet")
        for t in sorted(terms, key=lambda t: t.get("term", "")):
            print(f"{t.get('term'):24} {counts.get(t.get('term', '').lower(), 0):4} parts  zone {t.get('zone')}  "
                  f"{t.get('category')}  synonyms: {', '.join(t.get('synonyms') or [])}")
        stray = sorted(set(counts) - {t.get("term", "").lower() for t in terms})
        if stray:
            print("used but not in the vocabulary:", ", ".join(stray))
        return
    query = words_of(a.words)
    if not query and not a.zone:
        ap.error("give words, --zone, or --terms")
    syn = synonyms_map()
    hits = []
    for p in parts:
        if a.zone and (p.get("body_zone") or "").lower() != a.zone.lower():
            continue
        if not a.all and not p.get("primary", True):
            continue
        if a.mod and p["mod"] != a.mod:
            continue
        if a.separable and not p.get("separable"):
            continue
        if (a.rigid and kind(p) != "rigid") or (a.skinned and kind(p) != "skinned") or (a.cloth and kind(p) != "cloth"):
            continue
        s = score(p, query, syn)
        if s > 0:
            hits.append((s, p))
    hits.sort(key=lambda sp: (-sp[0], -((sp[1].get("names") or {}).get("reference_value") or 0), sp[1]["triangles"]))
    hits = hits[: a.top]
    print(f"{'id':52} {'name':18} {'type':12} {'mod':16} {'author':10} {'items':22} {'tris':>7} {'size cm':16} "
          f"{'kind':7} {'sep':4} image")
    for s, p in hits:
        n = p.get("names") or {}
        print(f"{p['id'][:52]:52} {(n.get('name') or '-')[:18]:18} {(n.get('type') or '-')[:12]:12} {p['mod'][:16]:16} "
              f"{(p.get('author') or '-')[:10]:10} {', '.join(p.get('items') or [])[:22]:22} {p['triangles']:7,} "
              f"{'x'.join(f'{v:.0f}' for v in p['size_cm']):16} {kind(p):7} {'yes' if p.get('separable') else 'no':4} "
              f"{p.get('image')}" + (f"  also in: {', '.join(p['also_in'])}" if p.get("also_in") and not a.all else ""))
    slug = re.sub(r"[^a-z0-9]+", "-", " ".join(query + ([f"zone {a.zone}"] if a.zone else []) + (["all"] if a.all else []) +
                                                 ([a.mod] if a.mod else [])).lower()).strip("-") or "all"
    out = CATALOG / "_find" / f"{slug}.png"
    title = f"find: {a.words or ''} {('zone ' + a.zone) if a.zone else ''}  ({len(hits)} hits)"
    contact_sheet(hits, out, title)
    from subprocess import run
    run([sys.executable, str(ROOT / "outfit.py"), "strip-metadata", str(out)], capture_output=True)
    print(f"{len(hits)} hits")
    print(out)


if __name__ == "__main__":
    main()
