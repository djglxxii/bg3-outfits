"""Writes catalog/index.html: one static page (no server, no external files) over parts_index.json, with a search box
and filters (zone, type, mod, separable, rigid/skinned/cloth). Each part is a card with its image (lazy-loaded,
relative path), name, type, facts and links to its visual's sheet, parts sheet and outfit sheet.

  python tools/catalog/build_html.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CATALOG, read_json  # noqa: E402
import names as NAMES  # noqa: E402

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Garment catalogue</title>
<style>
body{font:14px system-ui,sans-serif;margin:0;background:#f4f4f2;color:#222}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #ccc;padding:8px 12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;z-index:2}
input[type=search]{width:260px;padding:4px}
select{padding:3px}
#count{color:#666;margin-left:auto}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(460px,1fr));gap:10px;padding:10px}
.card{background:#fff;border:1px solid #ddd;border-radius:4px;overflow:hidden}
.card img{width:100%;display:block;aspect-ratio:1500/592;background:#ccc}
.card .t{padding:6px 8px}
.card .id{font-weight:600;font-size:13px;word-break:break-all}
.card .f{color:#555;font-size:12px;margin-top:3px}
.card a{font-size:12px;margin-right:8px}
.null{color:#aaa}
</style></head><body>
<header>
<input id="q" type="search" placeholder="search: name, type, synonym, zone, mod, item...">
<select id="zone"><option value="">any zone</option></select>
<select id="family"><option value="">any family</option></select>
<select id="type"><option value="">any type</option></select>
<select id="mod"><option value="">any mod</option></select>
<select id="kind"><option value="">rigid / skinned / cloth</option><option>rigid</option><option>skinned</option><option>cloth</option></select>
<label><input id="sep" type="checkbox"> separable only</label>
<label><input id="seen" type="checkbox"> hide names from measurements</label>
<label><input id="all" type="checkbox"> show duplicates</label>
<span id="count"></span>
</header>
<main id="grid"></main>
<script>
const PARTS = __DATA__;
const VOCAB = __VOCAB__;
const syn = {};
for (const t of VOCAB) { for (const w of [t.term, ...(t.synonyms||[])]) { (syn[w.toLowerCase()] ||= new Set()).add(t.term.toLowerCase()); } }
const $ = id => document.getElementById(id);
function fill(sel, vals){ for (const v of [...new Set(vals)].filter(Boolean).sort()) { const o=document.createElement('option'); o.textContent=v; sel.appendChild(o);} }
fill($('zone'), PARTS.map(p=>p.zone)); fill($('family'), PARTS.map(p=>p.family)); fill($('type'), PARTS.map(p=>p.type));
$('family').addEventListener('input', ()=>{ const f=$('family').value, s=$('type'); s.length=1; fill(s, PARTS.filter(p=>!f||p.family===f).map(p=>p.type)); }); fill($('mod'), PARTS.map(p=>p.mod));
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function card(p){
  const links = [`<a href="${p.visual_sheet}">visual sheet</a>`, `<a href="${p.parts_sheet}">parts sheet</a>`]
    .concat(p.outfit_sheets.map((o,i)=>`<a href="${o}">outfit sheet${p.outfit_sheets.length>1?' '+(i+1):''}</a>`)).join('');
  return `<div class="card"><a href="${p.image}"><img loading="lazy" src="${p.image}" alt=""></a><div class="t">
  <div class="id">${esc(p.id)}</div>
  <div>${p.name?esc(p.name):'<span class="null">unnamed</span>'} &middot; ${p.type?esc(p.type):'<span class="null">no type</span>'}${p.seen?'':' &middot; <span class="null">named from measurements</span>'}</div>
  <div class="f">${esc(p.zone)} &middot; ${esc(p.side)} &middot; layer ${esc(p.layer)} &middot; ${p.tris.toLocaleString()} tris &middot; ${esc(p.size)} cm &middot; ${esc(p.kind)} &middot; ${p.separable?'separable':'not separable'}${p.group?' &middot; group of '+p.members:''}</div>
  <div class="f">${esc(p.author||p.mod)} &middot; ${esc(p.visual)} &middot; ${esc(p.items)}</div>
  ${p.also_in.length?`<div class="f">also in: ${esc(p.also_in.join(', '))}</div>`:''}
  <div>${links}</div></div></div>`;
}
function matches(p, words){
  if (!words.length) return true;
  return words.every(w => new RegExp('(^|[^a-z0-9])'+w+'(e?s)?([^a-z0-9]|$)').test(p.hay) || [...(syn[w]||[])].some(t => p.terms.includes(t)));
}
function rank(p, words){
  let s = 0; const nm=(p.name||'').toLowerCase();
  for (const w of words) s += p.type===w ? 8 : p.terms.includes(w) ? 5 : nm.includes(w) ? 3 : 1;
  return p.seen ? s : s/2;
}
function render(){
  const words = $('q').value.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
  const z=$('zone').value, fam=$('family').value, t=$('type').value, m=$('mod').value, k=$('kind').value, s=$('sep').checked;
  const hits = PARTS.filter(p => (!z||p.zone===z)&&(!fam||p.family===fam)&&(!t||p.type===t)&&(!m||p.mod===m)&&(!k||p.kind===k)&&(!s||p.separable)&&(!$('seen').checked||p.seen)&&($('all').checked||p.primary)&&matches(p, words));
  if (words.length) hits.sort((a,b)=>rank(b,words)-rank(a,words));
  $('grid').innerHTML = hits.map(card).join('');
  $('count').textContent = `${hits.length} of ${PARTS.length} parts`;
}
for (const id of ['q','zone','family','type','mod','kind','sep','seen','all']) $(id).addEventListener('input', render);
render();
</script></body></html>
"""


def rel(p):
    if not p:
        return ""
    return os.path.relpath(p, CATALOG).replace("\\", "/")


def main():
    parts = read_json(CATALOG / "parts_index.json", {"parts": []})["parts"]
    FAMILY = {x: fam for fam, ts in read_json(Path(__file__).with_name("types.json"), {"families": {}})["families"].items() for x in ts}
    vocab = read_json(Path(__file__).with_name("vocabulary.json"), {"terms": []}).get("terms", [])
    rows = []
    for p in parts:
        n = p.get("names") or {}
        kind = "cloth" if p.get("cloth") else ("rigid" if p.get("rigid") else ("skinned" if p.get("rigid") is False else "?"))
        terms = [x.lower() for x in [n.get("type")] + list(n.get("also") or []) +
                 [f.get("type") for f in n.get("features") or [] if isinstance(f, dict)] if x]
        hay = " ".join(str(x) for x in (p["id"], n.get("name"), n.get("notes"), " ".join(terms), FAMILY.get(n.get("type")), p.get("body_zone"),
                                        p.get("side"), p.get("layer"), p["mod"], p.get("mod_name"), p.get("author"),
                                        p.get("visual"), " ".join(p.get("items") or []), kind)).lower()
        rows.append({"id": p["id"], "name": n.get("name"), "type": n.get("type"), "family": FAMILY.get(n.get("type")), "zone": p.get("body_zone"),
                     "side": p.get("side"), "layer": p.get("layer"), "tris": p["triangles"],
                     "size": " x ".join(f"{v:.0f}" for v in p["size_cm"]), "kind": kind,
                     "separable": bool(p.get("separable")), "group": p.get("group"),
                     "members": len(p.get("members") or []), "mod": p["mod"], "author": p.get("author"),
                     "visual": p["visual"], "items": ", ".join(p.get("items") or []),
                     "image": rel(p.get("image")), "visual_sheet": rel(p.get("visual_sheet")),
                     "parts_sheet": rel(p.get("parts_sheet")), "outfit_sheets": [rel(o) for o in p.get("outfit_sheets") or []],
                     "primary": bool(p.get("primary", True)), "also_in": p.get("also_in") or [],
                     "facing": p.get("facing"), "seen": NAMES.seen(n), "terms": terms, "hay": hay})
    html = PAGE.replace("__DATA__", json.dumps(rows).replace("</", "<\\/")).replace("__VOCAB__", json.dumps(vocab))
    out = CATALOG / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"{len(rows)} parts -> {out}")


if __name__ == "__main__":
    main()
