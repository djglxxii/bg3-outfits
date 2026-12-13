"""STUDY round 3 (2026-12-12): the round's contact sheet. Copies the final drape's renders (tools/study_md_tee_r3render.py)
and each trial's under-arm view to projects/tangerine-tide/pattern/md-tee-round3/ and draws
projects/tangerine-tide/pattern/md-tee-round3.png: the six views on top, the close-ups, then each trial's under-arm view
with its numbers. Plain Python (PIL).  args: final=T5 tags=T0,T1,...  (strip the metadata afterwards)"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
R3 = ROOT / "reference/game/tangerine-tide/md/tee-study/round3"
OUT = ROOT / "projects/tangerine-tide/pattern/md-tee-round3"
SHEET = ROOT / "projects/tangerine-tide/pattern/md-tee-round3.png"
SIX = ["worn_front", "worn_three_quarter_front", "worn_her_left", "worn_back", "alone_front", "worn_front__painted_guides"]
SIX_L = ["worn, front", "worn, three-quarter front", "worn, her left", "worn, back", "alone, front",
         "worn, front: painted guides in blue (the band piece; stripes and hem band level by height)"]
CLOSE = ["close_side_under_the_arm__her_left__front_3_4", "close_side_under_the_arm__her_right__front_3_4", "close_V_neck",
         "close_underarm__her_left__from_below_front", "close_back_neck"]
CLOSE_L = ["side under her left arm (front 3-4)", "side under her right arm (front 3-4)", "V neck",
           "underarm point from below (her left)", "back neck"]


def main(o):
    final, tags = o.get("final", "T5"), o.get("tags", "T0,T1,T2,T3,T4,T5").split(",")
    notes = json.loads(o["notes"]) if "notes" in o else {}
    OUT.mkdir(parents=True, exist_ok=True)
    for n in SIX + CLOSE:
        shutil.copy2(R3 / final / "r3render" / f"{n}.png", OUT / f"{final}_{n}.png")
    for t in tags:
        shutil.copy2(R3 / t / "r3render" / f"{CLOSE[0]}.png", OUT / f"{t}_{CLOSE[0]}.png")
    rows = {r["tag"]: r for r in json.loads((R3 / "table.json").read_text())}
    T = 420
    try:
        f = ImageFont.truetype("arial.ttf", 17)
        fb = ImageFont.truetype("arialbd.ttf", 24)
        fs = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        f = fb = fs = ImageFont.load_default()
    W = T * 6 + 70
    H = 130 + (T + 60) * 2 + (T + 150) + 20
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.text((20, 14), f"Tangerine Tide tee, Marvelous Designer study round 3: final drape {final} (R3 + hem at 116.9 + a sewn "
                     "neckband at 95 %), HUM_F rest pose, true body, the outfit's skirt for context", fill=(0, 0, 0), font=fb)
    d.text((20, 50), "OUTER LAYER ONLY: no thickness, no turned edges (the band's free edge is its fold). Workbench clay; views "
                     "in the game's handedness (her left on the right of a front view). Skirt blue-grey, skin brown.",
           fill=(60, 60, 60), font=f)
    d.text((20, 74), "Study, not production: nothing in the outfit's files was changed.", fill=(60, 60, 60), font=f)

    def tile(path, x, y, lab, size=T):
        im.paste(Image.open(path).convert("RGB").resize((size, size)), (x, y))
        d.text((x, y + size + 4), lab, fill=(0, 0, 0), font=fs)
    y = 110
    for k, (n, lab) in enumerate(zip(SIX, SIX_L)):
        tile(OUT / f"{final}_{n}.png", 10 + k * (T + 10), y, lab if k < 5 else "worn, front: painted guides in blue")
    d.text((10 + 5 * (T + 10), y + T + 24), "(band piece; stripes and hem band level by height)", fill=(0, 0, 0), font=fs)
    y += T + 60
    for k, (n, lab) in enumerate(zip(CLOSE, CLOSE_L)):
        tile(OUT / f"{final}_{n}.png", 10 + k * (T + 10), y, lab)
    y += T + 60
    S2 = T
    for k, t in enumerate(tags):
        r = rows[t]
        x = 10 + k * (S2 + 10)
        tile(OUT / f"{t}_{CLOSE[0]}.png", x, y, f"{t}: {notes.get(t, '')}", S2)
        lines = [f"under the arm L/R max (p95): {r['underarm_L_max/p95'].replace('/', ' (')}) / {r['underarm_R_max/p95'].replace('/', ' (')})",
                 f"REF band L / R max/p95: {r['REF_band_L/R_max/p95'].replace(' ', ' / ')}",
                 f"bust stretch across F/B: {r['bust_stretch_across_F/B']} %; back fold max {r['back_fold_max']}",
                 f"self-crossings {r.get('selfx', r['crossings_self/true/avatar'].split('/')[0])}; L-R p95 {r['LR_p95/max'].split('/')[0]}"]
        for j, s in enumerate(lines):
            d.text((x, y + S2 + 24 + 19 * j), s, fill=(40, 40, 40), font=fs)
    im.save(SHEET)
    print("OUT", SHEET, im.size)


if __name__ == "__main__":
    main(dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a))
