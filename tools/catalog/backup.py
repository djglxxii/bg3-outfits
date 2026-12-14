"""Keep the catalogue's hand-written text in the repository.

  python tools/catalog/backup.py            copy every names.json and construction.md into tools/catalog/data/
  python tools/catalog/backup.py --check    exit 1 when the copy is behind the catalogue
  python tools/catalog/backup.py --restore  copy them back into reference/game/catalog/ (only where missing or older
                                            text differs; never touches pictures, meshes or facts)

The catalogue itself (pictures, facts, the game's and mods' files) lives in the ignored reference/game/catalog and can
be rendered again by run.py. The part names and construction notes cannot: they were written by reading the pictures.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = HERE.parents[1] / "reference" / "game" / "catalog"
DATA = HERE / "data"
FILES = ("parts/names.json", "construction.md")


def pairs():
    for vdir in sorted(p for p in CATALOG.glob("*/*") if p.is_dir() and not p.parent.name.startswith("_")):
        for rel in FILES:
            src = vdir / rel
            if src.is_file():
                yield src, DATA / vdir.parent.name / vdir.name / Path(rel).name


def text(p):
    return p.read_bytes().replace(b"\r\n", b"\n") if p.is_file() else None


def main():
    check, restore = "--check" in sys.argv, "--restore" in sys.argv
    if restore:
        n = 0
        for copy in sorted(DATA.glob("*/*/*")):
            rel = "parts/names.json" if copy.name == "names.json" else copy.name
            dst = CATALOG / copy.parent.parent.name / copy.parent.name / rel
            if text(dst) != text(copy):
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(copy.read_bytes())
                n += 1
        print(f"{n} files restored into {CATALOG}")
        return 0
    behind = [(s, d) for s, d in pairs() if text(s) != text(d)]
    if check:
        print(f"{len(behind)} catalogue text files are not in tools/catalog/data" + (" (run tools/catalog/backup.py)" if behind else ""))
        return 1 if behind else 0
    for s, d in behind:
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_bytes(text(s))
    total = sum(1 for _ in pairs())
    print(f"{len(behind)} files copied; {total} in tools/catalog/data")
    return 0


if __name__ == "__main__":
    sys.exit(main())
