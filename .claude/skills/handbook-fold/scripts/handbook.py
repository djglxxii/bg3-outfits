"""Read and mark the developer handbook's entries. Plain Python, no dependencies.

  python .claude/skills/handbook-fold/scripts/handbook.py list [--all] [--handbook docs/developer-handbook.md]
      Prints the entries whose Status isn't "folded into ..." or "nothing to fold: ...", grouped by area,
      with line numbers.
      --all prints every entry with its status.

  python .claude/skills/handbook-fold/scripts/handbook.py mark <statuses.json> [--handbook ...] [--dry-run]
      Sets the Status of the named entries. The JSON maps a piece of each entry's title to its new status
      text, without the "- Status: " prefix: {"A round collider can't follow": "folded into ... (2026-11-20)"}.
      A status may hold "\n  " continuation lines. Each key must match exactly one entry's title. Only the
      status block (the "- Status:" line and its indented continuation lines) changes; every other byte,
      including the file's line endings, is kept.

The file is read and written in one step, but another session may be appending entries at the same time:
run `list` again after `mark` and check the newest entries are still there.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT = ROOT / "docs" / "developer-handbook.md"
HEADING = re.compile(r"^### (\d{4}-\d{2}-\d{2}) · ([^·]+?) · (.+)$")
STATUS = re.compile(r"(?m)^- Status: .*(?:\n  .*)*")


def load(path: Path) -> tuple[str, str]:
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n"), nl


def entries(text: str) -> list[dict]:
    """Entries under '## Entries', in file order: date, area, title, status, line."""
    start = text.find("\n## Entries")
    out = []
    for m in re.finditer(r"(?m)^### .*$", text):
        if m.start() < start:
            continue
        h = HEADING.match(m.group(0))
        if not h:
            continue
        nxt = text.find("\n### ", m.end())
        body = text[m.end(): nxt if nxt >= 0 else len(text)]
        s = STATUS.search(body)
        status = re.sub(r"\s*\n\s+", " ", s.group(0)[len("- Status: "):]) if s else "(no status)"
        out.append({"date": h.group(1), "area": h.group(2).strip(), "title": h.group(3).strip(),
                     "status": status, "line": text.count("\n", 0, m.start()) + 1})
    return out


def is_folded(status: str) -> bool:
    """Done: folded somewhere, or closed as "nothing to fold: <why>" (a record with no general rule)."""
    return (status.startswith(("folded into", "nothing to fold"))
            or ("folded into" in status and "confirmed" in status))


def cmd_list(args) -> int:
    text, _ = load(args.handbook)
    rows = entries(text)
    shown = rows if args.all else [e for e in rows if not is_folded(e["status"])]
    areas: dict[str, list[dict]] = {}
    for e in shown:
        areas.setdefault(e["area"], []).append(e)
    for area in sorted(areas):
        print(f"## {area} ({len(areas[area])})")
        for e in areas[area]:
            print(f"  L{e['line']:<5} {e['date']}  {e['title']}")
            print(f"         status: {e['status']}")
    print(f"{len(shown)} shown of {len(rows)} entries; {sum(is_folded(e['status']) for e in rows)} folded")
    return 0


def cmd_mark(args) -> int:
    statuses = json.loads(Path(args.statuses).read_text(encoding="utf-8"))
    text, nl = load(args.handbook)
    blocks = re.split(r"(?m)^(?=### )", text)
    hits = {k: 0 for k in statuses}
    for i, b in enumerate(blocks):
        if not b.startswith("### "):
            continue
        title = b.split("\n", 1)[0]
        keys = [k for k in statuses if k in title]
        if len(keys) > 1:
            sys.exit(f"title matches several keys: {title!r} <- {keys}")
        if not keys:
            continue
        k = keys[0]
        new, n = STATUS.subn(lambda _m: "- Status: " + statuses[k], b, count=1)
        if n != 1:
            sys.exit(f"no Status line in entry {title!r}")
        blocks[i] = new
        hits[k] += 1
    bad = {k: n for k, n in hits.items() if n != 1}
    if bad:
        sys.exit(f"each key must match exactly one entry title; counts: {bad}")
    out = "".join(blocks)
    if args.dry_run:
        print(f"would update {len(hits)} entries")
        return 0
    args.handbook.write_bytes(out.replace("\n", nl).encode("utf-8"))
    print(f"updated {len(hits)} entries (line endings {nl!r} kept)")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")       # the handbook holds § and arrows; Windows consoles default to cp1252
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--handbook", type=Path, default=DEFAULT)
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("list")
    pl.add_argument("--all", action="store_true")
    pm = sub.add_parser("mark")
    pm.add_argument("statuses")
    pm.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    return cmd_list(args) if args.cmd == "list" else cmd_mark(args)


if __name__ == "__main__":
    sys.exit(main())
