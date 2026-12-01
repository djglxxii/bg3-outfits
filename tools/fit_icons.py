"""Fit and check icon pictures for any outfit (first used for projects/mosh-pit/icon-brief.md): ones that come with real alpha, or painted on flat green.

  python tools/fit_icons.py <in.png> <out.png> [--fill=0.92]

A picture with real alpha keeps it. Otherwise the green (#00FF00) becomes alpha: a pixel's cover is how far its green stands above its red and blue, and green
spill is taken out of the edge pixels' colour. The subject is then cropped to the pixels the build keeps (alpha 16 and
up; HAZE in bg3outfits/icons.py), scaled so its longer side fills `fill` of a 1024 square [mine: the middle of the
brief's 90-95%], centred, and saved as RGBA with every corner at alpha 0. Prints the checks. Strip its metadata afterwards
(python outfit.py strip-metadata), as for every image.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
src, dst, FILL, SIZE = Path(args[0]), Path(args[1]), float(opt.get("fill", 0.92)), 1024
im = Image.open(src)
own = np.asarray(im.convert("RGBA"), np.float32)[..., 3] / 255
a = np.asarray(im.convert("RGB"), np.float32) / 255
r, g, b = a[..., 0], a[..., 1], a[..., 2]
if (own < 0.06).mean() > 0.02:                                   # it came with real alpha (the API's background=transparent)
    alpha, rgb = own.copy(), a
else:                                                            # painted on flat green: key it out
    key = g - np.maximum(r, b)                                   # 1 on the pure green, about 0 on the subject
    alpha = 1 - np.clip((key - 0.12) / 0.45, 0, 1)
    g2 = np.where(alpha < 1, np.minimum(g, np.maximum(r, b) + 0.02), g)      # spill out of the soft edge
    rgb = np.stack([r, g2, b], 2)
alpha[alpha < 0.03] = 0
rgba = np.concatenate([rgb, alpha[..., None]], 2)
ys, xs = np.nonzero(alpha * 255 >= 16)
x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
crop = Image.fromarray((rgba[y0:y1, x0:x1] * 255 + 0.5).astype(np.uint8), "RGBA")
scale = FILL * SIZE / max(crop.size)
crop = crop.resize((max(1, round(crop.width * scale)), max(1, round(crop.height * scale))), Image.LANCZOS)
out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out.paste(crop, ((SIZE - crop.width) // 2, (SIZE - crop.height) // 2))
dst.parent.mkdir(parents=True, exist_ok=True)
out.save(dst)
o = np.asarray(out)
ys, xs = np.nonzero(o[..., 3] >= 16)
fill = max(xs.max() - xs.min() + 1, ys.max() - ys.min() + 1) / SIZE
corners = [int(o[y, x, 3]) for y in (0, SIZE - 1) for x in (0, SIZE - 1)]
vis = o[o[..., 3] > 200][:, :3].astype(int)
greenish = float(((vis[:, 1] - np.maximum(vis[:, 0], vis[:, 2])) > 60).mean())
print(f"OUT {dst.name}: {out.size} {out.mode}, corners alpha {corners}, fill {fill:.3f}, cover {float((o[..., 3] >= 16).mean()):.2f}, "
      f"green left on the subject {greenish:.4f}")
