"""Compare a model with a reference photo: read pixels off the photo, solve the photo's camera from matching
landmarks, and overlay a render from that camera. Plain Python with numpy, Pillow and opencv-python (not
Blender). The process is in references/reference-matching.md.

  grid    <image> <out.png> [--box=x0,y0,x1,y1] [--scale=2]
          The image (or a crop) with a labelled pixel grid, for reading positions. Use the same box on the
          photo and on a render from the solved camera to compare them pixel for pixel.
  solve   <model_landmarks.json> <photo_landmarks.json> <out_camera.json> [--marks=<png>]
          [--exclude=name,name] [--fmin=400] [--fmax=8000]
          Camera from landmark pairs (cv2.solvePnP, searching the focal length). Prints the RMS and every
          landmark's model-minus-photo residual; writes a camera that render_from_camera.py reads.
  overlay <photo> <render_rgba.png> <out.png> [--mode=outline|blend]
          The render's silhouette (red) over the photo; blend also lays the render over it at 55 %.
  side    <photo> <render.png> <out.png> [--height=700]
          Photo and render side by side.

model_landmarks.json: {"name": [x, y, z], ...} in world metres (a generator's --landmarks output, or
landmarks_from_empties.py). photo_landmarks.json: {"image": [w, h], "points": {"name": [u, v], ...}} in the
photo's own pixels; names match the model's.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def opts(args):
    return {a[2:].split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else "1" for a in args if a.startswith("--")}


def pos(args):
    return [a for a in args if not a.startswith("--")]


def grid(args):
    src, out = pos(args)[:2]
    o = opts(args)
    im = Image.open(src).convert("RGB")
    box = tuple(int(v) for v in o["box"].split(",")) if "box" in o else (0, 0, im.width, im.height)
    scale = float(o.get("scale", 1))
    im = im.crop(box)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    step = 25 if scale >= 2 else 50
    ox, oy = box[:2]
    for g in range((ox // step + 1) * step, box[2], step):
        x = (g - ox) * scale
        d.line([(x, 0), (x, im.height)], fill=(255, 0, 0) if g % 100 == 0 else (255, 160, 160))
        d.text((x + 2, 2), str(g), fill=(255, 0, 0))
    for g in range((oy // step + 1) * step, box[3], step):
        y = (g - oy) * scale
        d.line([(0, y), (im.width, y)], fill=(0, 120, 255) if g % 100 == 0 else (150, 200, 255))
        d.text((2, y + 2), str(g), fill=(0, 80, 255))      # the label sits just below its line
    im.save(out)
    print(out, im.size)


def solve(args):
    import cv2
    lm_path, photo_path, out_cam = pos(args)[:3]
    o = opts(args)
    model = json.loads(Path(lm_path).read_text(encoding="utf-8"))
    photo = json.loads(Path(photo_path).read_text(encoding="utf-8"))
    W, H = photo["image"]
    pts = photo["points"]
    missing = [n for n in pts if n not in model]
    if missing:
        sys.exit(f"photo landmarks with no model point: {missing}")
    exclude = set(o["exclude"].split(",")) if "exclude" in o else set()
    names = [n for n in pts if n not in exclude]
    if len(names) < 6:
        sys.exit("need at least 6 landmarks, spread in depth as well as across the image")
    obj = np.array([model[n] for n in names], np.float64)
    img = np.array([pts[n] for n in names], np.float64)
    best = None
    f = float(o.get("fmin", 400))
    while f <= float(o.get("fmax", 8000)):
        K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]], np.float64)
        ok, rv, tv = cv2.solvePnP(obj, img, K, None, flags=cv2.SOLVEPNP_SQPNP)
        if ok:
            ok, rv, tv = cv2.solvePnP(obj, img, K, None, rv, tv, useExtrinsicGuess=True,
                                      flags=cv2.SOLVEPNP_ITERATIVE)
            proj, _ = cv2.projectPoints(obj, rv, tv, K, None)
            err = float(np.sqrt(np.mean(np.sum((proj[:, 0] - img) ** 2, axis=1))))
            if best is None or err < best[0]:
                best = (err, f, rv, tv, K)
        f *= 1.02
    err, f, rv, tv, K = best
    R, _ = cv2.Rodrigues(rv)
    C = (-R.T @ tv).ravel()
    lens = f * 36 / W
    print(f"focal {f:.0f} px (lens {lens:.1f} mm on a 36 mm sensor), rms {err:.2f} px over {len(names)} points")
    if f < float(o.get("fmin", 400)) * 1.05 or f > float(o.get("fmax", 8000)) / 1.05:
        print("WARNING: the focal length hit the search limit: the landmarks are probably too flat or clustered")
    print("camera at", np.round(C, 4), "looking along", np.round(R.T @ np.array([0, 0, 1.0]), 3))
    allnames = list(pts)
    proj, _ = cv2.projectPoints(np.array([model[n] for n in allnames], np.float64), rv, tv, K, None)
    for n, p in zip(allnames, proj[:, 0]):
        dx, dy = p - pts[n]
        print(f"  {n:24s} model-photo dx {dx:+6.1f} dy {dy:+6.1f} px{'' if n in names else '  (not fitted)'}")
    M = R.T @ np.diag([1.0, -1.0, -1.0])           # Blender: world-from-camera, looking along -Z, +Y up
    Path(out_cam).write_text(json.dumps(dict(location=C.tolist(), matrix=M.tolist(), lens=lens, sensor=36.0,
                                             res=[W, H], rms_px=err), indent=1), encoding="utf-8")
    print("camera", out_cam)
    if "marks" in o and "photo" in photo:
        im = Image.open(photo["photo"]).convert("RGB")
        d = ImageDraw.Draw(im)
        for n, p in zip(allnames, proj[:, 0]):
            q, p = tuple(pts[n]), tuple(float(c) for c in p)
            d.line([q, p], fill=(255, 0, 0))
            d.ellipse([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], fill=(0, 200, 0))   # photo: green
            d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(255, 0, 0))   # model: red
        im.save(o["marks"])
        print("marks", o["marks"])


def overlay(args):
    import cv2
    photo, render, out = pos(args)[:3]
    mode = opts(args).get("mode", "outline")
    P = np.array(Image.open(photo).convert("RGB"), np.float32)
    Rr = np.array(Image.open(render).convert("RGBA").resize((P.shape[1], P.shape[0])), np.float32)
    a = Rr[..., 3:4] / 255.0
    O = P * (1 - 0.55 * a) + Rr[..., :3] * 0.55 * a if mode == "blend" else P.copy()
    mask = (Rr[..., 3] > 127).astype(np.uint8)
    O[cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0] = (255, 40, 40)
    Image.fromarray(O.clip(0, 255).astype(np.uint8)).save(out)
    print(out)


def side(args):
    photo, render, out = pos(args)[:3]
    h = int(opts(args).get("height", 700))
    ims = []
    for p in (photo, render):
        im = Image.open(p).convert("RGBA")
        flat = Image.new("RGBA", im.size, (205, 196, 184, 255))      # transparent renders on a floor tone
        flat.alpha_composite(im)
        ims.append(flat.convert("RGB").resize((round(im.width * h / im.height), h), Image.LANCZOS))
    sheet = Image.new("RGB", (sum(i.width for i in ims) + 10, h), (30, 30, 34))
    sheet.paste(ims[0], (0, 0))
    sheet.paste(ims[1], (ims[0].width + 10, 0))
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    cmd, rest = sys.argv[1], sys.argv[2:]
    dict(grid=grid, solve=solve, overlay=overlay, side=side)[cmd](rest)
