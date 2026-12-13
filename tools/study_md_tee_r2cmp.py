"""STUDY round 2: a quick side-by-side of round-2 drapes (front, under each arm, V), for checking. args: out.png tags..."""
import sys
from pathlib import Path
from PIL import Image
R2 = Path(__file__).resolve().parents[1] / "reference/game/tangerine-tide/md/tee-study/round2"
F = ("alone_front.png", "sidealone_side_under_the_arm__her_left__front_3_4.png",
     "sidealone_side_under_the_arm__her_right__front_3_4.png", "close_V_neck.png")
tags = sys.argv[2:]
ims = [Image.open(R2 / t / f"render-{t}" / f) for t in tags for f in F]
w, h = ims[0].size
s = 0.5
c = Image.new("RGB", (int(4 * w * s), int(len(tags) * h * s)), "white")
for k, im in enumerate(ims):
    c.paste(im.convert("RGB").resize((int(w * s), int(h * s))), (int((k % 4) * w * s), int((k // 4) * h * s)))
c.save(R2 / sys.argv[1])
