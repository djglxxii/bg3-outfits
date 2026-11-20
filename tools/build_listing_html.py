"""Write a mod.io listing's full description as HTML for mod.io's description field.

Reads the "## Full description" section of a listing written in Markdown (for example
projects/dorothy/publishing/modio-listing.md) and writes modio-description.html beside it.
The listing is the source; rerun after any change to it. --check fails if the HTML is stale.
Modelled on More Hirelings 2's tools/Build-ListingHtml.py, with links added.

    python tools/build_listing_html.py projects/dorothy/publishing/modio-listing.md [--check]
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

SECTION = "## Full description"
OUTPUT = "modio-description.html"


def inline(text: str) -> str:
    """Escape, then bold, italics and [text](https://...) links."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\((https://[^)\s\"]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)


def to_html(markdown: str) -> str:
    """The listing's subset of Markdown: ### headings, paragraphs, - lists, bold, italics, links."""
    out, paragraph, items = [], [], []

    def flush():
        if paragraph:
            out.append(f"<p>{inline(' '.join(paragraph))}</p>")
            paragraph.clear()
        if items:
            out.append("<ul>")
            out.extend(f"  <li>{inline(item)}</li>" for item in items)
            out.append("</ul>")
            items.clear()

    for line in markdown.splitlines():
        stripped = line.strip()
        if not stripped:
            flush()
        elif stripped.startswith("### "):
            flush()
            out.append(f"<h2>{inline(stripped[4:])}</h2>")
        elif stripped.startswith("- "):
            if paragraph:
                flush()
            items.append(stripped[2:])
        elif items and line.startswith("  "):
            items[-1] += " " + stripped
        else:
            if items:
                flush()
            paragraph.append(stripped)
    flush()
    return "\n".join(out) + "\n"


def description(listing: str) -> str:
    """The text between "## Full description" and the next "## " heading."""
    lines = listing.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == SECTION) + 1
    except StopIteration:
        raise ValueError(f'The listing has no "{SECTION}" section') from None
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    body = "\n".join(lines[start:end]).strip()
    if not body:
        raise ValueError(f'The "{SECTION}" section is empty')
    return body


def render(source: Path) -> str:
    header = (f"<!--\n  mod.io full description, as HTML for the description field.\n"
              f"  Generated from {source.name} by tools/build_listing_html.py; that file is the source.\n"
              f"  Paste everything below this comment.\n-->\n")
    return header + to_html(description(source.read_text(encoding="utf-8")))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("listing", type=Path)
    parser.add_argument("--check", action="store_true", help="fail if the HTML is missing or stale")
    args = parser.parse_args()
    target = args.listing.with_name(OUTPUT)
    text = render(args.listing)
    if args.check:
        if not target.is_file() or target.read_text(encoding="utf-8") != text:
            print(f"{target} is stale; rerun without --check", file=sys.stderr)
            return 1
        print(f"{target} is current")
        return 0
    target.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
