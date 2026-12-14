"""Crop an orbit.ps1 capture set (4K, o_000.png ... o_315.png) into 1920x1080 gallery images.

Writes <prefix>-<angle>.jpg for each view (16:9, she fills ~90% of the height) and <prefix>-turnaround.jpg (front,
side, back, other side in four 480x1080 panels). The orbit camera looks at her hips from 2.4 m, so she is centred;
the crop band (y 170-1970 at 3840x2160) fits a Body Type 1 character standing.

Camp captures read dark on a web page, so a gentle midtone lift is applied (gamma, default 0.85: black and white stay
put, a mid grey 0.50 becomes 0.55). --gamma 1 turns it off. Strip metadata after: `python outfit.py strip-metadata <out dir>`.

    python tools/ingame_photo/crop.py <capture dir> <out dir> <prefix> [--gamma 0.85]
"""
import argparse
import pathlib

from PIL import Image

Y0, Y1 = 170, 1970  # at 3840x2160


def lift(im, gamma):
    if gamma == 1:
        return im
    lut = [round(255 * (i / 255) ** gamma) for i in range(256)] * 3
    return im.point(lut)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("prefix")
    ap.add_argument("--gamma", type=float, default=0.85)
    ap.add_argument("--band", default=f"{Y0},{Y1}", help="y0,y1 of the crop band at 3840x2160; wider for a sheathed staff (Tangerine Tide, 2026-12-14)")
    a = ap.parse_args()
    src, dst = pathlib.Path(a.src), pathlib.Path(a.dst)
    dst.mkdir(parents=True, exist_ok=True)
    y0, y1 = (int(v) for v in a.band.split(","))
    h = y1 - y0
    w = h * 16 // 9
    shots = sorted(src.glob("o_*.png"))
    if not shots:
        raise SystemExit(f"no o_*.png in {src}")
    for f in shots:
        im = Image.open(f).convert("RGB")
        x0 = (im.width - w) // 2
        out = im.crop((x0, y0, x0 + w, y1)).resize((1920, 1080), Image.LANCZOS)
        lift(out, a.gamma).save(dst / f"{a.prefix}-{f.stem[2:]}.jpg", quality=92)
    pw = h * 480 // 1080
    sheet = Image.new("RGB", (1920, 1080))
    for i, ang in enumerate(("000", "090", "180", "270")):
        im = Image.open(src / f"o_{ang}.png").convert("RGB")
        px = im.width // 2 - pw // 2
        sheet.paste(im.crop((px, y0, px + pw, y1)).resize((480, 1080), Image.LANCZOS), (i * 480, 0))
    lift(sheet, a.gamma).save(dst / f"{a.prefix}-turnaround.jpg", quality=92)
    print(f"{len(shots)} views + turnaround -> {dst} (gamma {a.gamma})")


if __name__ == "__main__":
    main()
