"""Hello Owlie boots, fur paint trial (2026-12-11): image-model fur for the cuff and pom-poms, textures only.

Plain Python (numpy, Pillow); nothing here touches Blender, art/ or the game.

  python tools/hello_owlie_fur_paint.py prep        the painted fibre tiles keyed off green into RGBA tiles
  python tools/hello_owlie_fur_paint.py measure     swatch and tile numbers (old vs new), fur-paint-trial/numbers.json

What prep makes (reference/game/hello-owlie/fur-paint-trial/tiles/, read by tools/texture_hello_owlie.py --fur-fibres=):
- fibres-<name>.png: RGB the fibre's own value (despilled: the green taken out; under clear pixels the neighbouring fibre
  value, never green or black), A its cover (1 - the pixel's green excess: a neutral fibre of cover a over pure green
  is (a v, a v + 1 - a, a v), so G - max(R, B) = 1 - a whatever its value v). Cropped to the rows where the cover is even
  (a painted strip can leave a green band at its top or bottom), then cross-faded at the edges so it tiles.
Every number is [mine] unless marked.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reference/game/hello-owlie/refpack/out"
TRIAL = ROOT / "reference/game/hello-owlie/fur-paint-trial"
TILES = TRIAL / "tiles"
LUM = np.array([0.2126, 0.7152, 0.0722])
TEXEL_MM = 0.36                      # the boots' fur, mm a texel (fur-study notes: 0.36 mm per texel)
FADE = 96

# name: (painted file, frame mm as asked in the prompt, rows kept [first, last) or None for all, share solid at a 0.5 cut
# wanted or None for the cover as painted). The inner tile's gaps came back as green-tinted fibre, not clear green (its
# cover p20 0.969): read as painted it is 99.9% solid at 0.5, so its cover is re-centred to 80% solid (shell A today:
# 79.5%). The outer tile came back 58.5% solid; re-centred to 42% (shell B today: 39.7%), which keeps each lock's middle
# and trims its wispy edges.
FIBRES = {
    "inner": ("fur-fibres-inner.png", 80.0, None, 0.80),
    "outer": ("fur-fibres-outer-2.png", 80.0, None, 0.42),
    # the first outer tile: fine single wisps, 2.5% solid as painted (asked for a third). Read at twice its painted size
    # (--fur-fibre-px-mm) it is a layer of thin strands that shows edge-on more than face-on; re-centred to 15% solid
    "outer_fine": ("fur-fibres-outer.png", 80.0, None, 0.15),
    # the inner tile nearly closed (95% solid): its gaps showed the roll 3.8 mm below in the shell's sun shadow, grey
    # spots on the face (trial B)
    "inner95": ("fur-fibres-inner.png", 80.0, None, 0.95),
}


def load(path):
    from PIL import Image
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0


def box(img, r):
    """Box blur of radius r px, wrapping (tiles)."""
    out = img
    for axis in (0, 1):
        c = np.cumsum(np.concatenate([np.take(out, range(out.shape[axis] - r - 1, out.shape[axis]), axis), out,
                                      np.take(out, range(0, r), axis)], axis), axis=axis)
        n = out.shape[axis]
        hi = np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis)
        lo = np.take(c, range(0, n), axis)
        out = (hi - lo) / (2 * r + 1)
    return out


def key(rgb):
    """(cover, value): cover 1 - green excess; value the fibre's own brightness (max(R, B) / cover)."""
    ge = np.clip(rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2]), 0, 1)
    a = 1.0 - ge
    v = np.maximum(rgb[..., 0], rgb[..., 2]) / np.maximum(a, 1e-3)
    return np.clip(a, 0, 1), np.clip(v, 0, 1)


def even_rows(a, tol=0.9):
    """[first, last) of the rows whose cover is within tol of the middle half's median row cover."""
    rows = a.mean(1)
    h = len(rows)
    med = np.median(rows[h // 4: 3 * h // 4])
    ok = rows >= tol * med
    first = int(np.argmax(ok))
    last = h - int(np.argmax(ok[::-1]))
    return first, last


def _seam(cost):
    """Least-cost path down the rows of cost (h, f), one column a row, moving at most one column a row: the column
    index per row (image quilting's minimum-error boundary cut)."""
    h, f = cost.shape
    M = cost.astype(np.float64).copy()
    back = np.zeros((h, f), np.int64)
    for y in range(1, h):
        prev = np.stack([np.r_[np.inf, M[y - 1, :-1]], M[y - 1], np.r_[M[y - 1, 1:], np.inf]])
        k = np.argmin(prev, 0)
        back[y] = np.arange(f) + k - 1
        M[y] += prev[k, np.arange(f)]
    path = np.zeros(h, np.int64)
    path[-1] = int(np.argmin(M[-1]))
    for y in range(h - 1, 0, -1):
        path[y - 1] = back[y, path[y]]
    return path


def crossfade(img, fade=FADE):
    """Make a tile repeat: its last `fade` rows and columns are joined into its first ones. Not by a cross-fade (two
    alpha patterns averaged give a band of half-clear haze that a 0.5 cut turns to noise) but along the least-different
    line through the overlap (cover counted 4x the value), each pixel whole from one side or the other: so the join
    runs between tufts and is a ragged line of whole fur, not a seam."""
    for axis in (1, 0):
        t = img if axis == 1 else img.transpose(1, 0, 2)
        n = t.shape[1]
        head, tail, body = t[:, :fade], t[:, n - fade:], t[:, fade:n - fade]
        cost = 4 * (head[..., 3] - tail[..., 3]) ** 2 + (head[..., 0] - tail[..., 0]) ** 2
        path = _seam(cost)
        take_head = (np.arange(fade)[None, :] >= path[:, None])[..., None]      # left of the line: the tail goes on
        t = np.concatenate([np.where(take_head, head, tail), body], 1)
        img = t if axis == 1 else t.transpose(1, 0, 2)
    return img


def prep():
    TILES.mkdir(parents=True, exist_ok=True)
    rep = {}
    for name, (fn, frame_mm, rows, solid) in FIBRES.items():
        src = OUT / fn
        if not src.exists():
            print("OUT missing", src)
            continue
        rgb = load(src)
        a, v = key(rgb)
        first, last = rows if rows else even_rows(a)
        a, v = a[first:last], v[first:last]
        a_painted = a
        # the green's own cover level (its noise) to 0, then a power on the cover so a share `solid` is over 0.5: the
        # green stays clear whatever the power (a straight re-centring lifted a sparse tile's whole background to 0.2)
        low = a[a < 0.15]                                         # the green's noise: the top of what is nearly clear
        bg = float(np.percentile(low, 99)) if low.size > 1000 else 0.0
        a = np.clip((a - bg) / (1 - bg), 0, 1)
        gamma = 1.0
        if solid is not None:
            t = float(np.clip(np.percentile(a, 100 * (1 - solid)), 0.02, 0.999))
            gamma = math.log(0.5) / math.log(t)
            a = a ** gamma
        # the fibre value only where the painted cover is high enough to read it (max(R, B) / cover is noise on a faint
        # fibre); elsewhere, and under clear pixels, the fibres' value round about (~2 mm), so never green or black
        r = max(2, int(round(2.0 / (frame_mm / rgb.shape[1]))))
        good = (a_painted > 0.5).astype(np.float32)
        wv = box(np.stack([good * v, good], -1), r)
        near = wv[..., 0] / np.maximum(wv[..., 1], 1e-4)
        near = np.where(wv[..., 1] > 1e-3, near, float((good * v).sum() / max(good.sum(), 1e-6)))
        k = np.clip((a_painted - 0.3) / 0.4, 0, 1)
        v = v * k + near * (1 - k)
        tile = crossfade(np.stack([v, v, v, a], -1).astype(np.float32))
        from PIL import Image
        Image.fromarray(np.clip(np.round(tile * 255), 0, 255).astype(np.uint8), "RGBA").save(TILES / f"fibres-{name}.png")
        px_mm = frame_mm / rgb.shape[1]
        rep[name] = dict(source=f"reference/game/hello-owlie/refpack/out/{fn}", frame_mm=frame_mm, rows_kept=[first, last],
                         tile_px=list(tile.shape[:2]), tile_mm=[round(tile.shape[1] * px_mm, 1), round(tile.shape[0] * px_mm, 1)],
                         mm_per_px=round(px_mm, 4),
                         cover_as_painted_over_half=round(float((a_painted > 0.5).mean()), 3), solid_wanted=solid,
                         green_cover_level=round(bg, 3), cover_power=round(gamma, 3),
                         cover_mean=round(float(tile[..., 3].mean()), 3), share_over_half=round(float((tile[..., 3] > 0.5).mean()), 3),
                         green_spill_max=round(float(np.max(tile[..., 1] - np.maximum(tile[..., 0], tile[..., 2]))), 4),
                         value_p5_p50_solid=[round(float(x), 3) for x in np.percentile(tile[..., 0][tile[..., 3] > 0.5], (5, 50))],
                         value_p5_p50_keyed_edge=[round(float(x), 3) for x in np.percentile(tile[..., 0][(tile[..., 3] > 0.05) & (tile[..., 3] < 0.5)], (5, 50))],
                         value_p5_under_clear=round(float(np.percentile(tile[..., 0][tile[..., 3] <= 0.05], 5)), 3) if (tile[..., 3] <= 0.05).any() else None)
        print("OUT", name, json.dumps(rep[name]))
    (TILES / "tiles.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------------------------------- the cuff's own frame
def ring_coords(P, roll_sel, bins=180):
    """For the cuff (a roll bent into a ring round the shaft): per point, the angle round the shaft phi (rad) and the
    angle round the roll's section theta (rad: 0 straight up from the section's middle, + toward the outside, - toward
    the mouth), for one boot's points P (n, 3) at a time (roll_sel: its roll points, which set the frame), x mirrored
    for the boot at -x. The section's middle at each phi is the middle of the roll's extent there (radius and height),
    smoothed round the ring. Returns phi, theta, the mean ring radius (m) and the mean section half-height (m)."""
    X = np.abs(P[:, 0])
    roll = np.flatnonzero(roll_sel)
    cx, cy = float(X[roll].mean()), float(P[roll, 1].mean())
    phi = np.arctan2(P[:, 1] - cy, X - cx)
    rho = np.hypot(X - cx, P[:, 1] - cy)
    b = np.clip(((phi[roll] + np.pi) / (2 * np.pi) * bins).astype(int), 0, bins - 1)
    rc, zc, hh = np.zeros(bins), np.zeros(bins), np.zeros(bins)
    for k in range(bins):
        m = roll[b == k]
        rc[k] = 0.5 * (rho[m].min() + rho[m].max())
        zc[k] = 0.5 * (P[m, 2].min() + P[m, 2].max())
        hh[k] = 0.5 * (P[m, 2].max() - P[m, 2].min())
    for _ in range(3):                                            # smooth round the ring
        rc, zc = (np.roll(rc, 1) + rc + np.roll(rc, -1)) / 3, (np.roll(zc, 1) + zc + np.roll(zc, -1)) / 3
    f = (phi + np.pi) / (2 * np.pi) * bins - 0.5
    k0 = np.floor(f).astype(int)
    w = f - k0
    r_at = rc[k0 % bins] * (1 - w) + rc[(k0 + 1) % bins] * w
    z_at = zc[k0 % bins] * (1 - w) + zc[(k0 + 1) % bins] * w
    theta = np.arctan2(rho - r_at, P[:, 2] - z_at)
    return phi, theta, float(rc.mean()), float(hh.mean())


# ---------------------------------------------------------------------------------------------------- measurement
def feature_mm(l, mm_px):
    """Half-width of the autocorrelation of the band-passed luminance (0.5 px to 20 mm), across and along the frame:
    roughly a tuft's or a fibre bunch's width and length, in mm."""
    big = max(1, int(round(20.0 / mm_px / 2)))
    h = l - box(l[..., None], big)[..., 0]
    f = np.fft.rfft2(h)
    ac = np.fft.irfft2(f * np.conj(f), s=h.shape)
    ac /= ac[0, 0]
    out = []
    for prof in (ac[0, : h.shape[1] // 2], ac[: h.shape[0] // 2, 0]):
        k = int(np.argmax(prof < 0.5))
        out.append(round(float(k * mm_px), 2))
    return out          # [across, along]


def swatch_numbers(path, frame_mm):
    rgb = load(path)
    lum = rgb @ LUM
    mm_px = frame_mm / rgb.shape[1]
    med = float(np.median(lum))
    # a texel's view: the swatch averaged over one texel (0.36 mm) as the map samples it
    r_tex = max(1, int(round(TEXEL_MM / mm_px / 2)))
    lt = box(lum[..., None], r_tex)[..., 0]
    dark_tex = lt < 0.85 * float(np.median(lt))
    # small dark specks: a texel-sized dark spot against its 3 mm surroundings
    r3 = max(1, int(round(3.0 / mm_px / 2)))
    speck = lt < 0.88 * box(lt[..., None], r3)[..., 0]
    fa, fl = feature_mm(lum, mm_px)
    # the same on the swatch as a texel sees it (averaged over 0.36 mm): what is left of it at our texel density
    ta, tl_ = feature_mm(lt, mm_px)
    return dict(file=str(Path(path).relative_to(ROOT)).replace("\\", "/"), frame_mm=frame_mm, mm_per_px=round(mm_px, 4),
                lum_p5_p50_p95=[round(float(x), 3) for x in np.percentile(lum, (5, 50, 95))],
                lum_mean=round(float(lum.mean()), 3), lum_std=round(float(lum.std()), 3),
                rel_p5_p95_over_median=[round(float(np.percentile(lum, 5)) / med, 3), round(float(np.percentile(lum, 95)) / med, 3)],
                at_texel_lum_p5_p50_p95=[round(float(x), 3) for x in np.percentile(lt, (5, 50, 95))],
                at_texel_share_below_085_median=round(float(dark_tex.mean()), 4),
                at_texel_speck_share=round(float(speck.mean()), 4),
                feature_halfwidth_mm_across_along=[fa, fl],
                feature_texels_across_along=[round(fa / TEXEL_MM, 1), round(fl / TEXEL_MM, 1)],
                at_texel_feature_halfwidth_mm_across_along=[ta, tl_],
                at_texel_feature_texels_across_along=[round(ta / TEXEL_MM, 1), round(tl_ / TEXEL_MM, 1)],
                at_texel_lum_std=round(float(lt.std()), 4),
                mean_rgb=[round(float(x), 3) for x in rgb.reshape(-1, 3).mean(0)])


def measure():
    res = dict(texel_mm=TEXEL_MM,
               swatch_old=swatch_numbers(OUT / "swatch-fur.png", 120.0),
               swatch_new=swatch_numbers(OUT / "fur-swatch-2.png", 120.0))
    tj = TILES / "tiles.json"
    if tj.exists():
        res["tiles"] = json.loads(tj.read_text(encoding="utf-8"))
    TRIAL.mkdir(parents=True, exist_ok=True)
    (TRIAL / "numbers.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"prep": prep, "measure": measure}[sys.argv[1]]()
