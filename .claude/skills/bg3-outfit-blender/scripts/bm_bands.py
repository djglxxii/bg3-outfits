"""Measure a colour map's (BM's) cloth texture band by band, so a garment's grain, mottling and wash can be
compared with a reference mod's at the same physical scale.

System Python (numpy, Pillow). Read-only. Used on 2026-11-20 to compare Dorothy's denim with the jean shorts in
Ayuro's Sugewa mod (docs/third-party-mod-study.md, "Worn denim"; references/reference-matching.md §8).

  python bm_bands.py --bm=<BM.png> --texels-per-m=<n> (--rect=r0:r1,c0:c1 | --mask=<png>) [--inset-mm=4]
                     [--json=<out>]

--texels-per-m is the BM's texels per metre on the garment (the UV report's group density, or UV area against
3D area for a third-party mesh). --rect is in image rows and columns (row 0 at the top); --mask is a white-on-
black image the size of the BM (resized to it with nearest if it isn't). Convert a DDS to PNG first (texconv).

The luminance (Rec. 709 weights on the sRGB values) is split into bands by Gaussian blurs normalised by the mask
(so the background outside the islands doesn't bleed in), with sigmas in mm: weave (finer than 0.5 mm), grain
(0.5-2.5), mottle (2.5-12) and wash (12-50). Over the mask, eroded by --inset-mm from the island edges, it
reports the mean and p5/p95, and per band, relative to the mean:
- robust: 1.4826 x the median absolute deviation, the cloth itself (seams and stitching are too rare to move it)
- std, and p99 of |band|: these include the seams, topstitching, patches and edges
Baked AO and fold shading fall in the mottle and wash bands, so compare those only between maps baked alike.
"""
import json
import sys

import numpy as np
from numpy.fft import fft2, fftfreq, ifft2
from PIL import Image

BANDS = [(0.0, 0.5, "weave <0.5 mm"), (0.5, 2.5, "grain 0.5-2.5 mm"), (2.5, 12.0, "mottle 2.5-12 mm"),
         (12.0, 50.0, "wash 12-50 mm")]


def gauss(img, sigma):
    if sigma <= 0:
        return img
    fy, fx = fftfreq(img.shape[0])[:, None], fftfreq(img.shape[1])[None, :]
    return np.real(ifft2(fft2(img) * np.exp(-2 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy))))


def masked_gauss(img, m, sigma):
    """A Gaussian blur (sigma in texels) that only averages texels inside the mask."""
    if sigma <= 0:
        return img
    return gauss(img * m, sigma) / np.maximum(gauss(m.astype(np.float64), sigma), 1e-3)


def luminance(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float64) / 255
    return a @ np.array([0.2126, 0.7152, 0.0722])


def measure(L, m, tpmm, inset_mm=4.0):
    inner = gauss(m.astype(np.float64), inset_mm * tpmm) > 0.98
    if not inner.any():
        raise SystemExit("no texels left inside the mask after the inset")
    mean = float(L[inner].mean())
    rep = dict(texels=int(inner.sum()), mean=round(mean, 3),
               p5_p95=[round(float(np.percentile(L[inner], q)), 3) for q in (5, 95)])
    level = {s: masked_gauss(L, m, s * tpmm) for s in sorted({b[0] for b in BANDS} | {b[1] for b in BANDS})}
    for lo, hi, label in BANDS:
        x = (level[lo] - level[hi])[inner] / mean
        med = np.median(x)
        rep[label] = dict(robust=round(float(1.4826 * np.median(np.abs(x - med))), 4),
                          std=round(float(x.std()), 4), p99=round(float(np.percentile(np.abs(x), 99)), 4))
    return rep


def main(argv):
    o = dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)
    if "bm" not in o or "texels-per-m" not in o or not ("rect" in o or "mask" in o):
        raise SystemExit(__doc__)
    L = luminance(o["bm"])
    if "mask" in o:
        mk = Image.open(o["mask"]).convert("L")
        if mk.size != (L.shape[1], L.shape[0]):
            mk = mk.resize((L.shape[1], L.shape[0]), Image.NEAREST)
        m = np.asarray(mk) > 127
    else:
        (r0, r1), (c0, c1) = [map(int, part.split(":")) for part in o["rect"].split(",")]
        m = np.zeros(L.shape, bool)
        m[r0:r1, c0:c1] = True
    rep = measure(L, m, float(o["texels-per-m"]) / 1000, float(o.get("inset-mm", 4.0)))
    rep.update(texels_per_m=float(o["texels-per-m"]), bm=o["bm"])
    print(json.dumps(rep))
    if "json" in o:
        with open(o["json"], "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2)


if __name__ == "__main__":
    main(sys.argv[1:])
