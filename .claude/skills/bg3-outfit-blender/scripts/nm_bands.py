"""Measure a normal map's folds and weave separately, so a garment's creases can be compared with a reference.

System Python (numpy, Pillow). Read-only. Used on 2026-11-19 to compare Dorothy's shorts with Skirbie's Dolphin
Shorts (docs/third-party-mod-study.md, "Soft cloth folds"; references/folds.md §5).

  python nm_bands.py --nm=<NM.png|.dds> --texels-per-m=<n> (--rect=r0:r1,c0:c1 | --mask=<png>)
                     [--packing=bg3-ag|opengl|directx] [--band-mm=3] [--detrend-mm=40] [--json=<out>]

--texels-per-m is the NM's texels per metre on the garment (the UV report's group density, or UV area against
3D area for a third-party mesh). --rect is in image rows and columns (row 0 at the top); --mask is a white-on-
black image the size of the NM. bg3-ag is BG3's packing (x in alpha, DirectX y in green, z in blue).

Reports, over the measured texels:
- tilt: mean tilt from flat, raw and with the region's mean x/y removed (a few mods carry a constant offset)
- folds: tilt of features wider than --band-mm (mean, p90, share over 8 deg), i.e. creases and drape
- weave: tilt of what is finer (fabric grain, stitching)
- height: fold heights in mm, integrated from the normals (Frankot-Chellappa), with shapes wider than
  --detrend-mm removed: p5, p95 and std
- wavelength: the slope spectrum's median wavelength in mm (how far apart the folds are)
"""
import json
import sys
from pathlib import Path

import numpy as np
from numpy.fft import fft2, fftfreq, ifft2
from PIL import Image


def load_nm(path, packing):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float64) / 255
    if packing == "bg3-ag":
        x, y = 2 * a[..., 3] - 1, 1 - 2 * a[..., 1]
    elif packing == "directx":
        x, y = 2 * a[..., 0] - 1, 1 - 2 * a[..., 1]
    else:
        x, y = 2 * a[..., 0] - 1, 2 * a[..., 1] - 1
    return x, y                                     # tangent x right, y up (OpenGL)


def gauss(img, sigma):
    fy, fx = fftfreq(img.shape[0])[:, None], fftfreq(img.shape[1])[None, :]
    return np.real(ifft2(fft2(img) * np.exp(-2 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy))))


def tilt(x, y):
    return np.degrees(np.arccos(np.sqrt(np.clip(1 - x * x - y * y, 0, 1))))


def heights(px, py):
    """Height (texel units) from slopes per texel along columns (px) and rows going up (py): Frankot-Chellappa."""
    H, W = px.shape
    u, v = np.meshgrid(fftfreq(W) * 2 * np.pi, fftfreq(H) * 2 * np.pi)
    d = u * u + v * v
    d[0, 0] = 1
    Z = (-1j * u * fft2(px) + 1j * v * fft2(py)) / d     # image rows run down, y runs up
    Z[0, 0] = 0
    return np.real(ifft2(Z))


def measure(x, y, mask, tpm, band_mm=3.0, detrend_mm=40.0):
    rows, cols = np.nonzero(mask)
    pad = int(detrend_mm / 1000 * tpm) + 8
    r0, r1 = max(0, rows.min() - pad), min(mask.shape[0], rows.max() + 1 + pad)
    c0, c1 = max(0, cols.min() - pad), min(mask.shape[1], cols.max() + 1 + pad)
    m = mask[r0:r1, c0:c1].astype(np.float64)
    X, Y = x[r0:r1, c0:c1], y[r0:r1, c0:c1]
    px_mm = tpm / 1000
    inner = (gauss(m, 2 * band_mm * px_mm) > 0.99) & (m > 0)
    if inner.sum() < 100:
        inner = m > 0
    bx, by = X[m > 0].mean(), Y[m > 0].mean()
    Xc, Yc = (X - bx) * m, (Y - by) * m
    wm = np.maximum(gauss(m, band_mm * px_mm), 1e-3)
    lx, ly = gauss(Xc, band_mm * px_mm) / wm * m, gauss(Yc, band_mm * px_mm) / wm * m
    t_raw, t_c, t_f, t_w = tilt(X, Y)[inner], tilt(Xc, Yc)[inner], tilt(lx, ly)[inner], tilt(Xc - lx, Yc - ly)[inner]
    lz = np.sqrt(np.clip(1 - lx * lx - ly * ly, 1e-4, 1))
    h = heights(-lx / lz, -ly / lz) / px_mm                       # mm
    h = h - gauss(h * m, detrend_mm * px_mm) / np.maximum(gauss(m, detrend_mm * px_mm), 1e-3)
    hv = h[inner]
    F = np.abs(fft2(lx)) ** 2 + np.abs(fft2(ly)) ** 2
    fr = np.sqrt(fftfreq(lx.shape[0])[:, None] ** 2 + fftfreq(lx.shape[1])[None, :] ** 2)
    lo, hi = 1 / (300 * px_mm), 1 / (2 * band_mm * px_mm)          # 300 mm .. twice the band
    edges = np.geomspace(lo, min(hi, 0.5), 60)
    pw = np.array([F[(fr >= a) & (fr < b)].sum() for a, b in zip(edges, edges[1:])])
    cum = np.cumsum(pw)
    k = int(np.searchsorted(cum, cum[-1] / 2))
    wl = 1 / np.sqrt(edges[k] * edges[k + 1]) / px_mm
    return dict(texels=int(inner.sum()), bias_xy=[round(float(bx), 3), round(float(by), 3)],
                tilt_deg=dict(raw=round(float(t_raw.mean()), 2), centred=round(float(t_c.mean()), 2)),
                folds_deg=dict(mean=round(float(t_f.mean()), 2), p90=round(float(np.percentile(t_f, 90)), 2),
                               share_over_8=round(float((t_f > 8).mean()), 3)),
                weave_deg=round(float(t_w.mean()), 2),
                height_mm=dict(p5=round(float(np.percentile(hv, 5)), 2), p95=round(float(np.percentile(hv, 95)), 2),
                               std=round(float(hv.std()), 2)),
                wavelength_mm_median=round(float(wl), 1), band_mm=band_mm, texels_per_m=tpm)


def main(argv):
    o = dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)
    x, y = load_nm(o["nm"], o.get("packing", "bg3-ag"))
    if "mask" in o:
        mask = np.asarray(Image.open(o["mask"]).convert("L")) > 127
    else:
        (r0, r1), (c0, c1) = (tuple(int(v) for v in part.split(":")) for part in o["rect"].split(","))
        mask = np.zeros(x.shape, bool)
        mask[r0:r1, c0:c1] = True
    rep = measure(x, y, mask, float(o["texels-per-m"]), float(o.get("band-mm", 3)), float(o.get("detrend-mm", 40)))
    rep["nm"] = str(o["nm"])
    print(json.dumps(rep))
    if "json" in o:
        Path(o["json"]).write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
