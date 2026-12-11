"""Harlequin Outfit, Body Type 1: read the image model's paint-overs of tools/render_harlequin_bt1_wear.py's lit renders
back onto texels, as relief (references/painted-textures.md section 6). Imported by tools/texture_harlequin.py and
tools/texture_harlequin_boots.py when they run with --wear=<dir>; runs inside Blender (the position passes are EXR).

The method is Body Type 2's (tools/texture_harlequin_m_painted.py, read_group, 1.0.0.51): per view, the log of the
painting over the render on the group's own pixels (the mask render), detrended by its broad mean, smoothed, every
weight a ramp (outliers, erosion, the position-pass occlusion test, depth jumps, the frame's edge), each texel taking
the views it faces (cos^2). Paintings: <wear>/painted_<view>.png; renders, masks, positions and cameras.json:
projects/harlequin/reference/bt1-wear/. A view may read its render from another file (cameras.json "base"): Body Type 1's
torso_left painting is torso_right's mirrored (the image call was refused; the bodysuit is mirror-symmetric, mask IoU
0.9999), so its render is torso_right's mirrored too. Every number is [mine] unless marked.
"""
import json
from pathlib import Path

import bpy
import numpy as np

import texlib as tl

ROOT = Path(__file__).resolve().parents[1]
RENDERS = ROOT / "projects/harlequin/reference/bt1-wear"
LUM = np.array([0.2126, 0.7152, 0.0722])
CODE = dict(suit=(1, 0, 0), knit=(0, 1, 0), patent=(0, 0, 1))
OCC_JUMP, OCC_MM, FRAME_FADE = 0.004, 6.0, 30.0                    # a 4 mm depth jump; a 6 mm fade; 30 px at the frame's edge
BASE = {"torso_left": "paint_torso_left_mirrored-base.png"}


def load_exr(path):
    im = bpy.data.images.load(str(path))
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    return px.reshape(h, w, 4)[..., :3]


def near(a_, r_):
    """a box blur (2r + 1 wide, wrapping) by running sums: its cost does not grow with r"""
    r_ = max(1, int(round(r_)))
    for ax in (0, 1):
        c = np.cumsum(np.concatenate([np.take(a_, range(-r_ - 1, 0), ax), a_, np.take(a_, range(0, r_), ax)], ax), ax)
        a_ = (np.take(c, range(2 * r_ + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * r_ - 1), ax)) / (2 * r_ + 1)
    return a_


def read(P, N, ts_, wear_dir, group, views, smooth_mm, broad_mm):
    """Per texel ts_ (indices into P, N, metres): the weighted mean over the views of the painting's fine log ratio to the
    render. Returns (band, weight sum, report)."""
    wear_dir = Path(wear_dir) if Path(wear_dir).is_absolute() else ROOT / wear_dir
    cams = json.loads((RENDERS / "cameras.json").read_text(encoding="utf-8"))["views"]
    num, wsum = np.zeros(len(ts_)), np.zeros(len(ts_))
    per, vrep = {}, {}
    for view in views:
        cam_ = cams[view]
        pxmm = cam_["px_per_mm"]
        base = tl.load_png(RENDERS / BASE.get(view, f"paint_{view}.png"))[..., :3].astype(np.float64)
        pnt = tl.load_png(wear_dir / f"painted_{view}.png")[..., :3].astype(np.float64)
        msk = tl.load_png(RENDERS / f"paint_{view}_mask.png")[..., :3].astype(np.float64)
        pos = load_exr(RENDERS / f"paint_{view}_pos.exr")
        assert base.shape == pnt.shape == msk.shape, (view, base.shape, pnt.shape, msk.shape)
        lb, lp = tl.lin(base) @ LUM, tl.lin(pnt) @ LUM
        is_k = (np.abs(msk - np.array(CODE[group])) < 0.5).all(-1).astype(np.float64)
        L = np.log(np.clip(lp, 1e-4, None) / np.clip(lb, 1e-4, None))
        rb, rs = broad_mm * pxmm, smooth_mm * pxmm
        # outliers by their departure from the local mean (the painting may lighten a whole boot; Body Type 2 tested raw L)
        cov0 = near(near(is_k, rb), rb)
        dL = L - near(near(L * is_k, rb), rb) / np.maximum(cov0, 1e-5)
        ok = is_k * (1 - tl.smoothstep(0.5, 0.9, np.abs(dL)))
        ok = tl.smoothstep(0.6, 1.0, near(ok, 2))                    # eroded about 2 px, softly
        L = L * ok
        cov2, covs = near(near(ok, rb), rb), near(near(ok, rs), rs)
        fine_ = near(near(L, rs), rs) / np.maximum(covs, 1e-5)
        broad = near(near(L, rb), rb) / np.maximum(cov2, 1e-5)
        wr = (fine_ - broad) * tl.smoothstep(0.5, 0.9, covs) * tl.smoothstep(0.005, 0.03, cov2)
        hgt, wid = lb.shape
        c_, r_, u_, d_ = (np.array(cam_[k]) for k in ("centre", "right", "up", "toward"))
        pxm = pxmm * 1000
        xx = wid / 2 - 0.5 + ((P[ts_] - c_) @ r_) * pxm
        yy = hgt / 2 - 0.5 + ((P[ts_] - c_) @ u_) * pxm                 # load_png's rows run from the bottom
        inside = (xx > 0) & (xx < wid - 1) & (yy > 0) & (yy < hgt - 1)
        xi, yi = np.clip(np.round(xx).astype(int), 0, wid - 1), np.clip(np.round(yy).astype(int), 0, hgt - 1)
        pos_ = pos                                                    # Blender's pixels run from the bottom row, as load_png's
        seen_ = 1 - tl.smoothstep(0.004, 0.010, np.linalg.norm(pos_[yi, xi] - P[ts_], axis=1))
        jump = np.zeros(pos_.shape[:2], bool)
        dv = np.linalg.norm(np.diff(pos_, axis=0), axis=-1) > OCC_JUMP
        dh = np.linalg.norm(np.diff(pos_, axis=1), axis=-1) > OCC_JUMP
        jump[:-1] |= dv
        jump[1:] |= dv
        jump[:, :-1] |= dh
        jump[:, 1:] |= dh
        occ = 1 - tl.smoothstep(0.0, 0.02, near(jump.astype(np.float64), OCC_MM * pxmm))
        occ = near(occ, OCC_MM * pxmm / 2)
        w = (np.clip(N[ts_].astype(np.float64) @ d_, 0, 1) ** 2 * inside * seen_ * np.clip(tl.bilinear(near(ok, 1), xx, yy, wrap=False), 0, 1)
             * np.clip(tl.bilinear(occ, xx, yy, wrap=False), 0, 1))
        F = FRAME_FADE
        w = w * tl.smoothstep(0, F, xx) * tl.smoothstep(0, F, wid - 1 - xx) * tl.smoothstep(0, F, yy) * tl.smoothstep(0, F, hgt - 1 - yy)
        v_ = tl.bilinear(wr, xx, yy, wrap=False)
        num += w * v_
        wsum += w
        per[view] = (v_, w)
        vrep[view] = dict(pixels=int(is_k.sum()), kept=round(float(ok.sum() / max(is_k.sum(), 1)), 3), texels_seen=int((w > 0.05).sum()),
                          log_p5_50_95=[round(float(q), 3) for q in np.percentile(wr[ok > 0], (5, 50, 95))] if ok.any() else None)
    agree = {}
    vs = list(per)
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            (a, wa), (b, wb) = per[vs[i]], per[vs[j]]
            both = (wa > 0.25) & (wb > 0.25)
            if both.sum() > 2000:
                agree[f"{vs[i]}~{vs[j]}"] = dict(texels=int(both.sum()), r=round(float(np.corrcoef(a[both], b[both])[0, 1]), 3))
    return num / (wsum + 0.15), wsum, dict(views=vrep, agreement=agree, unseen=int((wsum < 0.05).sum()), of=int(len(ts_)))
