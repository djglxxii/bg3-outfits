"""Draw the Crosswind atlases laid out by tools/uv_crosswind.py (system Python): one picture per item and one sheet.

  python tools/uv_crosswind_draw.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvdraw  # noqa: E402

COL = dict(main=(70, 110, 180), art=(230, 190, 60), trim=(110, 160, 210), metal=(200, 170, 110), threads=(190, 200, 215), inner=(110, 110, 120), badge=(230, 190, 60))
items = sys.argv[1:] or ["crosswind-clothes"]
out = ROOT / "projects/crosswind-clothes/review"
tiles = []
for it in items:
    png = out / f"stage5-uv-{it}.png"
    uvdraw.draw(ROOT / f"reference/game/workbench/build-crosswind-uv-{it}-layout.json", png, COL, n=2048)
    tiles.append((it, Image.open(png).resize((1024, 1024), Image.LANCZOS)))
f = ImageFont.truetype("arial.ttf", 30)
sheet = Image.new("RGB", (1024 * len(tiles) + 12 * (len(tiles) - 1), 1070), "white")
names = {"crosswind-clothes": "Crosswind Jacket and Suit Top (suit and collar)"}
for i, (it, im) in enumerate(tiles):
    sheet.paste(im, (i * 1036, 46))
    ImageDraw.Draw(sheet).text((i * 1036 + 10, 6), names[it], fill="black", font=f)
sheet.save(out / "stage5-uv-sheet.png")
print("OUT", out / "stage5-uv-sheet.png")
