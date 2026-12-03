"""Pop Princess shoes item: the rib-knit maps for the Marvelous Designer warmer (tools/pop_princess_md_warmer.py).

  python tools/pop_princess_md_warmer_maps.py [--ribs=40] [--src=<folder with the rolled warmer's Warmer_*.png>]

The MD warmer's UVs are one straight island: x = --ribs rib periods round the tube (48 px each: the straightened rib below), y = the tube's
cut length at 5,167 px/m, from (16, 16) px. Every texel there takes the knit from a strip of the rolled warmer's own
maps (Warmer_BM/NM/PM/MSK, 4096: columns 1300-1589, rows 2100-2355, six ribs where no fold is shaded). The ribs
there lean a little (the rolled warmer's island is curved; across the whole width their spacing changes, and averaging
33 of them blurred the rib away), so each row's rib phase is read (the 6th harmonic of the normal's X over the window),
the row is shifted to phase 0, and its ribs are averaged into one 48 px rib: straight, and repeating exactly. Each
row is then levelled to the window's mean, so the source's soft shading doesn't band every 256 rows.
Across: that rib, --ribs times. Up: the 256 rows, mirrored every 256, with the normal's Y (green, bg3-ag encoding: X in
alpha, Y in green) negated in the mirrored rows. The knit of the approved render (review/md-warmer-trial-textured-
v1.png), which mirror-tiled the raw strip. The rest of the map is the
strip's mean (BM, PM, MSK; BM's alpha 0 there, as the alpha-tested shader's gate asks) or flat (NM). The rolled warmer's maps are copied first to
reference/game/workbench/build-pop-princess-warmer-rolls-maps/ (once) and read from there.
Strip the metadata afterwards (python outfit.py strip-metadata).
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OPT = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
RIBS = int(OPT.get("ribs", 40))
TEX = ROOT / "projects/pop-princess-shoes/art/textures"
SRC = Path(OPT.get("src", ROOT / "reference/game/workbench/build-pop-princess-warmer-rolls-maps"))
SIZE, PAD, PERIOD, PXM = 4096, 16, 48, 5167.0
NRIB = 6
X0, X1, Y0, Y1 = 1300, 1590, 2100, 2356    # the sharpest 6-rib window (searched: aligned contrast 30.5 of the raw 36.9)
SRC_PERIOD = (X1 - X0) / NRIB              # 48.33 px there
TUBE_MM = 174.9 * 2.8 + 172.3 + 17.4         # as tools/pop_princess_md_warmer.py lays it out (lower x 2.8, upper, band)
W = int(round(RIBS * PERIOD))
H = int(round(TUBE_MM / 1000 * PXM))
G = 24                                        # gutter round the island, same knit, so mips don't bleed [mine]

if not SRC.exists():
    SRC.mkdir(parents=True)
    for k in ("BM", "NM", "PM", "MSK"):
        shutil.copy2(TEX / f"Warmer_{k}.png", SRC / f"Warmer_{k}.png")
    print("OUT rolled warmer maps kept in", SRC)

# each strip row's rib phase, from the normal's X (alpha) at the rib frequency
nm = np.asarray(Image.open(SRC / "Warmer_NM.png"))[Y0:Y1, X0:X1, 3].astype(np.float64)
spec = np.fft.rfft(nm - nm.mean(1, keepdims=True), axis=1)[:, NRIB]
phase = np.unwrap(np.angle(spec))
shift = -phase / (2 * np.pi) * SRC_PERIOD                            # px to add to x so every row starts in phase
print(f"OUT rib phase drift over the strip: {np.ptp(shift):.1f} px")
t_src = np.arange(PERIOD) * (SRC_PERIOD / PERIOD)                    # one rib, resampled to PERIOD px


def one_rib(chan):
    """(rows, PERIOD): the window's ribs of one channel, rows aligned by phase, averaged."""
    xs_ = np.arange(X1 - X0, dtype=np.float64)
    out = np.zeros((Y1 - Y0, PERIOD))
    for r in range(Y1 - Y0):
        pos = (t_src[None, :] + np.arange(NRIB - 1)[:, None] * SRC_PERIOD + shift[r]) % (X1 - X0 - 1)
        out[r] = np.interp(pos, xs_, chan[r]).mean(0)
    return out


xs = np.arange(-G, W + G)
ys = np.arange(-G, H + G)                     # from the island's bottom edge, upward
rx = np.mod(xs, PERIOD)
k = np.mod(ys, 2 * (Y1 - Y0))
mirrored = k >= (Y1 - Y0)
sy = np.where(mirrored, Y0 + 2 * (Y1 - Y0) - 1 - k, Y0 + k)
rows = SIZE - 1 - (PAD + ys)                  # image rows (top down) for UV v = (PAD + y) / SIZE
cols = PAD + xs
ok_r = (rows >= 0) & (rows < SIZE)
ok_c = (cols >= 0) & (cols < SIZE)
for key in ("BM", "NM", "PM", "MSK"):
    src = np.asarray(Image.open(SRC / f"Warmer_{key}.png"))
    strip = src[Y0:Y1, X0:X1]
    rib = np.stack([one_rib(strip[..., c].astype(np.float64)) for c in range(strip.shape[2])], -1)
    rib = rib - rib.mean(1, keepdims=True) + rib.mean((0, 1), keepdims=True)   # each row levelled: no banding from the source's shading
    out = np.empty_like(src)
    if key == "NM":
        out[...] = (0, 128, 255, 128) if src.shape[2] == 4 else (0, 128, 255)
    else:
        out[...] = strip.reshape(-1, strip.shape[2]).mean(0).round().astype(src.dtype)
        if key == "BM" and src.shape[2] == 4:
            out[..., 3] = 0                   # unused space see-through: the builder's alpha-test gate wants both kinds
    patch = np.clip(np.round(rib[(sy - Y0)[:, None], rx[None, :]]), 0, 255).astype(src.dtype)
    if key == "NM":
        g = patch[..., 1].astype(np.int32)
        patch[..., 1] = np.where(mirrored[:, None], 255 - g, g).astype(src.dtype)
    out[np.ix_(rows[ok_r], cols[ok_c])] = patch[np.ix_(ok_r, ok_c)]
    Image.fromarray(out).save(TEX / f"Warmer_{key}.png")
    print(f"OUT Warmer_{key}.png {out.shape} island {W} x {H} px at ({PAD}, {PAD}) from the bottom left")
