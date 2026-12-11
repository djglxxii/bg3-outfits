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
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reference/game/hello-owlie/refpack/out"
TRIAL = ROOT / "reference/game/hello-owlie/fur-paint-trial"
TILES = TRIAL / "tiles"
LUM = np.array([0.2126, 0.7152, 0.0722])
TEXEL_MM = 0.36                      # the boots' fur, mm a texel (fur-study notes: 0.36 mm per texel)
FADE = 96

# name: (painted file, frame mm as asked in the prompt, rows kept [first, last) or None for all)
FIBRES = {
    "inner": ("fur-fibres-inner.png", 80.0, None),
    "outer": ("fur-fibres-outer-2.png", 80.0, None),
}


def load(path):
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


def crossfade(img, fade=FADE):
    for axis in (0, 1):
        n = img.shape[axis]
        w = np.linspace(0, 1, fade, dtype=np.float32).reshape((-1, 1, 1) if axis == 0 else (1, -1, 1))
        head, tail = np.take(img, range(fade), axis), np.take(img, range(n - fade, n), axis)
        body = np.take(img, range(fade, n - fade), axis)
        img = np.concatenate([w * head + (1 - w) * tail, body], axis)
    return img


def prep():
    TILES.mkdir(parents=True, exist_ok=True)
    rep = {}
    for name, (fn, frame_mm, rows) in FIBRES.items():
        src = OUT / fn
        if not src.exists():
            print("OUT missing", src)
            continue
        rgb = load(src)
        a, v = key(rgb)
        first, last = rows if rows else even_rows(a)
        a, v = a[first:last], v[first:last]
        # under clear pixels: the fibres' value round about (cover-weighted mean over ~2 mm), so no green, no black
        r = max(2, int(round(2.0 / (frame_mm / rgb.shape[1]))))
        wv = box(np.stack([a * v, a], -1), r)
        near = wv[..., 0] / np.maximum(wv[..., 1], 1e-4)
        near = np.where(wv[..., 1] > 1e-3, near, float((a * v).sum() / max(a.sum(), 1e-6)))
        v = np.where(a > 0.35, v, near * (1 - a / 0.35) + v * (a / 0.35))
        tile = crossfade(np.stack([v, v, v, a], -1).astype(np.float32))
        Image.fromarray(np.clip(np.round(tile * 255), 0, 255).astype(np.uint8), "RGBA").save(TILES / f"fibres-{name}.png")
        px_mm = frame_mm / rgb.shape[1]
        rep[name] = dict(source=f"reference/game/hello-owlie/refpack/out/{fn}", frame_mm=frame_mm, rows_kept=[first, last],
                         tile_px=list(tile.shape[:2]), tile_mm=[round(tile.shape[1] * px_mm, 1), round(tile.shape[0] * px_mm, 1)],
                         mm_per_px=round(px_mm, 4),
                         cover_mean=round(float(tile[..., 3].mean()), 3), share_over_half=round(float((tile[..., 3] > 0.5).mean()), 3),
                         green_spill_max_after=0.0)
        print("OUT", name, json.dumps(rep[name]))
    (TILES / "tiles.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")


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
    return dict(file=str(Path(path).relative_to(ROOT)).replace("\\", "/"), frame_mm=frame_mm, mm_per_px=round(mm_px, 4),
                lum_p5_p50_p95=[round(float(x), 3) for x in np.percentile(lum, (5, 50, 95))],
                lum_mean=round(float(lum.mean()), 3), lum_std=round(float(lum.std()), 3),
                rel_p5_p95_over_median=[round(float(np.percentile(lum, 5)) / med, 3), round(float(np.percentile(lum, 95)) / med, 3)],
                at_texel_lum_p5_p50_p95=[round(float(x), 3) for x in np.percentile(lt, (5, 50, 95))],
                at_texel_share_below_085_median=round(float(dark_tex.mean()), 4),
                at_texel_speck_share=round(float(speck.mean()), 4),
                feature_halfwidth_mm_across_along=[fa, fl],
                feature_texels_across_along=[round(fa / TEXEL_MM, 1), round(fl / TEXEL_MM, 1)],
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
