"""A labelled sheet of render tiles, from a JSON that lists them (e.g. tools/pop_princess_skirt_blockout.py's).

  python tools/tile_sheet.py <list.json> <out.png> [--cols=4] [--title="..."] [--keep]

The JSON holds "tiles": [[label, path], ...] (paths relative to the repo). The tiles are deleted afterwards, and
their folder if it is left empty, unless --keep. The sheet's metadata is stripped (AGENTS.md).
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
data = json.loads(Path(args[0]).read_text(encoding="utf-8"))
out = Path(args[1])
cols = int(opt.get("cols", 4))
tiles = [(lab, ROOT / p) for lab, p in data["tiles"]]
ims = [(lab, Image.open(p).convert("RGB")) for lab, p in tiles]
W, H = ims[0][1].size
head, band = (44 if "title" in opt else 0), 30
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (W * cols, head + (H + band) * rows), "white")
d = ImageDraw.Draw(sheet)
font, big = ImageFont.truetype("arial.ttf", 17), ImageFont.truetype("arial.ttf", 24)
if "title" in opt:
    d.text((12, 10), opt["title"], fill=(0, 0, 0), font=big)
for i, (lab, im) in enumerate(ims):
    x, y = (i % cols) * W, head + (i // cols) * (H + band)
    sheet.paste(im, (x, y + band))
    d.text((x + 8, y + 6), lab, fill=(0, 0, 0), font=font)
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out)
subprocess.run([sys.executable, str(ROOT / "outfit.py"), "strip-metadata", str(out)], check=True, cwd=ROOT)
if "--keep" not in sys.argv:
    for _, p in tiles:
        p.unlink(missing_ok=True)
    for folder in {p.parent for _, p in tiles}:
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
print(f"OUT {out}: {len(ims)} tiles, {sheet.width} x {sheet.height}")
