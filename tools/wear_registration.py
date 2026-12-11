"""Registration of an image model's paint-over against the render it was painted on (the wear trials; handbook
2026-12-11, "Measure per-tile registration, not only silhouette IoU").

  python tools/wear_registration.py <folder> <view> [<view> ...] [--kind=lit|flat] [--json=<out.json>] [--min-edge=0.004]
      [--edges]  (adds edge_px_p50_p90_p99 and edge_share_over_4px: see edge_check)

Reads <folder>/paint_<view>.png (lit) or flat_<view>.png (flat), the painting painted_<view>.png or
painted_flat_<view>.png, and paint_<view>_mask.png (any non-black pixel is the garment's group). Reports per view:
- iou: the figure's silhouette (everything not the background) in the render against the painting's; the background
  is the render's corner colour, a pixel is background within 0.06 of it (0-1 scale) [mine];
- shift_px p50/p90/max: per 128 px tile over the garment (at least half the tile in the mask, enough edge energy), the
  shift between the two pictures' gradient magnitudes by phase correlation; --min-edge raises the edge energy a tile
  needs in the render (on a lit paint-over a smooth tile holds mostly the new folds, which the correlation locks onto);
- shift_p90_by_group_tiles: {mask colour: [tiles, p90]}, a tile going to the colour most of its mask pixels have;
- mean_abs_tone: mean |painting - render| luminance on the garment (how much was changed).
Standard library + numpy + Pillow; runs outside Blender."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LUM = np.array([0.2126, 0.7152, 0.0722])
TILE = 128


def load(p):
    return np.asarray(Image.open(p).convert("RGB"), np.float64) / 255.0


def figure(img, bg):
    return np.abs(img - bg).max(-1) > 0.06


def grad(g):
    gy, gx = np.gradient(g)
    return np.hypot(gx, gy)


def phase_shift(a, b):
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    A, B = np.fft.fft2((a - a.mean()) * win), np.fft.fft2((b - b.mean()) * win)
    R = A * np.conj(B)
    R /= np.maximum(np.abs(R), 1e-12)
    r = np.real(np.fft.ifft2(R))
    i, j = np.unravel_index(np.argmax(r), r.shape)
    di = i if i <= a.shape[0] // 2 else i - a.shape[0]
    dj = j if j <= a.shape[1] // 2 else j - a.shape[1]
    return float(np.hypot(di, dj))


def check(folder, view, kind, min_edge=0.004, edges=False):
    base = load(folder / (f"paint_{view}.png" if kind == "lit" else f"flat_{view}.png"))
    pnt = load(folder / (f"painted_{view}.png" if kind == "lit" else f"painted_flat_{view}.png"))
    mrgb = load(folder / f"paint_{view}_mask.png") > 0.5
    msk = mrgb.any(-1)
    if pnt.shape != base.shape:
        return dict(error=f"size {pnt.shape} vs {base.shape}")
    corners = np.concatenate([base[:8, :8].reshape(-1, 3), base[:8, -8:].reshape(-1, 3), base[-8:, :8].reshape(-1, 3), base[-8:, -8:].reshape(-1, 3)])
    bg = np.median(corners, 0)
    fa, fb = figure(base, bg), figure(pnt, bg)
    iou = float((fa & fb).sum() / max((fa | fb).sum(), 1))
    ga, gb = grad(base @ LUM), grad(pnt @ LUM)
    shifts, groups = [], []
    h, w = msk.shape
    for y in range(0, h - TILE + 1, TILE // 2):
        for x in range(0, w - TILE + 1, TILE // 2):
            m = msk[y:y + TILE, x:x + TILE]
            if m.mean() < 0.5:
                continue
            ta, tb = ga[y:y + TILE, x:x + TILE], gb[y:y + TILE, x:x + TILE]
            if ta.std() < min_edge:
                continue
            shifts.append(phase_shift(ta, tb))
            groups.append(int(np.argmax(mrgb[y:y + TILE, x:x + TILE].reshape(-1, 3).sum(0))))
    s = np.array(shifts) if shifts else np.array([np.nan])
    gnames = ("red", "green", "blue")
    by_group = {gnames[g]: [len([1 for gg in groups if gg == g]), round(float(np.percentile(s[np.array(groups) == g], 90)), 1)]
                for g in sorted(set(groups))}
    tone = float(np.abs((pnt - base) @ LUM)[msk].mean())
    out = dict(iou=round(iou, 4), tiles=len(shifts), shift_px_p50_p90_max=[round(float(np.nanpercentile(s, q)), 1) for q in (50, 90, 100)],
               shift_p90_by_group_tiles=by_group, mean_abs_tone=round(tone, 4))
    if edges:
        out.update(edge_check(base, pnt, msk))
    return out


def _dil(m):
    o = m.copy()
    o[1:] |= m[:-1]
    o[:-1] |= m[1:]
    o2 = o.copy()
    o2[:, 1:] |= o[:, :-1]
    o2[:, :-1] |= o[:, 1:]
    return o2


def edge_check(base, pnt, msk, cap=40):
    """--edges (2026-12-11, the Hello Owlie shorts/top/boots trial): for the render's strongest edges (top 8 % of the
    gradient inside the mask grown 6 px), the chessboard distance to the nearest strong edge of the painting (top 15 %),
    px, capped at 40. A moved outline or seam shows as a large distance; new painted folds do not count against it (they
    are edges in the painting only), which is what phase correlation on lit paint-overs cannot tell apart."""
    m = msk.copy()
    for _ in range(6):
        m = _dil(m)
    def box3(g):                                                  # the render's grain (swatch relief, samples) is not an edge
        p = np.pad(g, 1, mode="edge")
        return sum(p[i:i + g.shape[0], j:j + g.shape[1]] for i in range(3) for j in range(3)) / 9.0
    ga, gb = grad(box3(base @ LUM)), grad(box3(pnt @ LUM))
    ea = (ga > np.percentile(ga[m], 92)) & m
    eb = gb > np.percentile(gb[m], 85)
    d = np.full(eb.shape, float(cap))
    cur = eb.copy()
    d[cur] = 0
    for k in range(1, cap):
        nxt = _dil(cur)
        d[nxt & ~cur] = k
        cur = nxt
    dd = d[ea]
    return dict(edge_px_p50_p90_p99=[round(float(x), 1) for x in np.percentile(dd, (50, 90, 99))],
                edge_share_over_4px=round(float((dd > 4).mean()), 3))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    folder = Path(args[0])
    out = {v: check(folder, v, opt.get("kind", "lit"), float(opt.get("min-edge", 0.004)), "--edges" in sys.argv) for v in args[1:]}
    for v, r in out.items():
        print(v, opt.get("kind", "lit"), json.dumps(r))
    if "json" in opt:
        p = Path(opt["json"])
        old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        old.setdefault(opt.get("kind", "lit"), {}).update(out)
        p.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8", newline="\n")
