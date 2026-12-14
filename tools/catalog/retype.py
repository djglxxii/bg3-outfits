"""Bring every names.json 'type' onto the fixed list in types.json.

  python tools/catalog/retype.py            show what would change
  python tools/catalog/retype.py --apply    change it, then run names.py and build_html.py

An alias becomes its listed type. A type in 'from_name' (a body area or another word that is not a kind of part)
is replaced by the last listed type named in the head of the part's name. The old word is kept in 'also'.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = HERE.parents[1] / "reference" / "game" / "catalog"
T = json.loads((HERE / "types.json").read_text(encoding="utf-8"))
FAMILY = {t: fam for fam, ts in T["families"].items() for t in ts}
ALIASES = T["aliases"]
FROM_NAME = set(T["from_name"])
WORDS = {**{t: t for t in FAMILY}, **ALIASES}
PAT = re.compile(r"(?<![\w-])(" + "|".join(sorted((re.escape(w) for w in WORDS), key=len, reverse=True)) + r")(?:e?s)?(?![\w-])", re.I)
CUT = re.compile(r",|\b(with|on|at|round|over|under|down|across|from|in|of|behind|inside|along|through|holding|hanging)\b")


def family(t):
    return FAMILY.get(t)


def from_name(name):
    head = CUT.split(name or "", 1)[0]
    for text in (head, name or ""):
        hits = [m.group(1) for m in PAT.finditer(text)]
        if hits:
            w = hits[-1] if text is head else hits[0]
            return WORDS.get(w) or WORDS.get(w.lower()) or WORDS[next(k for k in WORDS if k.lower() == w.lower())]
    return "piece"


def new_type(e):
    t = e.get("type")
    if t in FAMILY:
        return t
    if t in FROM_NAME or t is None:
        return from_name(e.get("name"))
    if t in ALIASES:
        return ALIASES[t]
    if isinstance(t, str) and t.endswith("s") and t[:-1] in FAMILY:
        return t[:-1]
    return None


def entries(o):
    if isinstance(o, dict):
        if "type" in o and o.get("name"):
            yield o
        for v in o.values():
            yield from entries(v)
    elif isinstance(o, list):
        for v in o:
            yield from entries(v)


def main(apply):
    moves, unknown, changed = Counter(), Counter(), 0
    for nf in sorted(CATALOG.glob("*/*/parts/names.json")):
        raw = nf.read_bytes().decode("utf-8")
        d = json.loads(raw)
        hit = False
        for e in entries(d):
            old, new = e.get("type"), new_type(e)
            if new is None:
                unknown[old] += 1
            elif new != old:
                moves[(old, new)] += 1
                e["type"] = new
                if old and old not in FROM_NAME and old.lower() != new.lower() and old not in (e.get("also") or []):
                    e["also"] = list(e.get("also") or []) + [old]
                hit = True
        if hit:
            changed += 1
            if apply:
                out = json.dumps(d, indent=1, ensure_ascii=False) + "\n"
                nf.write_bytes((out.replace("\n", "\r\n") if "\r\n" in raw else out).encode("utf-8"))
    for (old, new), n in sorted(moves.items(), key=lambda x: (str(x[0][0]), x[0][1])):
        print(f"{n:5d}  {old} -> {new}")
    print(f"{sum(moves.values())} entries in {changed} files {'changed' if apply else 'would change'}")
    if unknown:
        print("NOT IN THE LIST:", dict(unknown))
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))
