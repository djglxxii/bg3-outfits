"""Mottle index of a render: how blotchy a region's tone is at the scale of a few centimetres (1.0.0.54 stocking diagnosis).

Luminance (linear) band-passed between two Gaussian blurs, fine and broad in mm at the render's px/mm, inside a box,
as a percentage of the box's mean: the standard deviation, and the p1-p99 spread. The leg's own roundness is broader
than the broad blur over most of a thigh, so variants of one view compare; a number alone means little [mine].

  python -I tools/mottle_index.py <png> <px_per_mm> <x0,y0,x1,y1> [<x0,y0,x1,y1> ...] [--fine=3 --broad=25] [--ref=<png>]

--ref: measure the variant against a render of the same view with every texture layer off (log of the luminance ratio),
so the leg's own shading drops out and only what the maps add is left.
"""
import sys

import numpy as np
from PIL import Image


def blur(a, sigma):
    r = int(3 * sigma) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.pad(a, r, mode="reflect")
    pad = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, pad)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, pad)


def luminance(path):
    img = np.asarray(Image.open(path).convert("RGB"), np.float64) / 255
    lin = np.where(img <= 0.04045, img / 12.92, ((img + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722])


def index(path, pxmm, boxes, fine=3.0, broad=25.0, ref=None):
    lum = luminance(path)
    if ref is not None:                                  # what the maps add: log ratio to the bare render, in percent
        sig = np.log(np.maximum(lum, 1e-4) / np.maximum(luminance(ref), 1e-4))
        band = blur(sig, fine * pxmm) - blur(sig, broad * pxmm)
        return [(round(100 * band[y0:y1, x0:x1].std(), 2),
                 round(100 * (np.percentile(band[y0:y1, x0:x1], 99) - np.percentile(band[y0:y1, x0:x1], 1)), 2))
                for x0, y0, x1, y1 in boxes]
    band = blur(lum, fine * pxmm) - blur(lum, broad * pxmm)
    out = []
    for x0, y0, x1, y1 in boxes:
        b, m = band[y0:y1, x0:x1], lum[y0:y1, x0:x1].mean()
        out.append((round(100 * b.std() / m, 2), round(100 * (np.percentile(b, 99) - np.percentile(b, 1)) / m, 2)))
    return out


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    o = dict(x[2:].split("=") for x in sys.argv[1:] if x.startswith("--"))
    boxes = [tuple(map(int, b.split(","))) for b in a[2:]]
    print([tuple(float(x) for x in r) for r in index(a[0], float(a[1]), boxes, float(o.get("fine", 3)),
                                                      float(o.get("broad", 25)), o.get("ref"))])
