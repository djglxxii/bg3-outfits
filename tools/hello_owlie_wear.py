"""Hello Owlie jacket, painted-wear trial (2026-12-11): read the image model's paint-overs of
tools/render_hello_owlie_wear.py's renders back onto texels (references/painted-textures.md sections 2 and 6). Imported
by tools/texture_hello_owlie.py --wear=<dir>; runs inside Blender (the position passes are EXR).

The method is the Harlequin one (tools/harlequin_bt1_wear.py, tools/texture_harlequin_m_painted.py read_group): per view,
the log of the painting over the render on one group's own pixels (the mask render), its fine part (smoothed, less the
broad mean), every weight a ramp (outliers, erosion, the position-pass occlusion test, depth jumps, the frame's 30 px
edge), each texel taking the views it faces (cos^2) times an optional per-view hand-over weight. Lit paintings
(painted_<view>.png over paint_<view>.png) give relief; flat ones (painted_flat_<view>.png over flat_<view>.png) give
tone. Renders, masks, positions and cameras.json are in the same folder. Every number is [mine].
"""
import json
from pathlib import Path

import bpy
import numpy as np

import texlib as tl

LUM = np.array([0.2126, 0.7152, 0.0722])
OCC_JUMP, OCC_MM, FRAME_FADE = 0.004, 6.0, 30.0                    # a 4 mm depth jump; a 6 mm fade; 30 px at the frame's edge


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


def read(P, N, ts_, folder, code, views, kind, smooth_mm, broad_mm, handover=None, outlier=(0.5, 0.9), keep=None, fill_mm=0.0,
         grazing=None, segments=False, margin_mm=0.0):
    """Per texel ts_ (indices into P, N, metres): the weighted mean over the views of the painting's fine log ratio to
    the render. kind "lit" or "flat". handover(view, ts_) -> extra weight per texel, or None. Returns (band, weight sum,
    report). fill_mm > 0: small holes the outlier test cut (the dark core of a deep painted crease, 2026-12-11: each left a
    raised island ringed by the crease, a pinched dimple) are filled from the reading within about 2 x fill_mm round them
    instead of left at zero; a hole wider than that (a redrawn object) stays out. grazing=(lo, hi): fade the result where
    the summed view weight is under hi (texels only seen edge-on, whose reading is stretched across the surface).
    keep: a dict to receive each view's value and weight terms per texel (for diagnosis).
    segments (flat paintings; 2026-12-11, the shorts, top and boots): the render's own flat tones mark the real features
    (each pocket, the yoke, the stitching, a binding); the model evened some of them out (the back pockets came back as
    white as the seat), which reads back as a bright patch the size of the pocket. Each flat tone's median change is
    taken out first, so only the variation inside a feature is read; the anti-aliased edge pixels between tones (any
    tone with under 400 pixels in the view) are left out.
    margin_mm (2026-12-11, the shorts): leave out the group's pixels within this distance of another group's pixels
    (the garter straps and the belt lie flat on the shorts, so no depth jump marks them; their edges and shadows, a pixel
    or two off in the painting, read back as a groove beside each strap), and fade the reading in over about 0.9 to 3 x
    margin_mm. The body and the pieces outside every group are black in the mask and do not count."""
    folder = Path(folder)
    cams = json.loads((folder / "cameras.json").read_text(encoding="utf-8"))["views"]
    num, wsum = np.zeros(len(ts_)), np.zeros(len(ts_))
    per, vrep = {}, {}
    for view in views:
        pf = folder / (f"painted_{view}.png" if kind == "lit" else f"painted_flat_{view}.png")
        if not pf.exists():
            vrep[view] = "no painting"
            continue
        cam_ = cams[view]
        pxmm = cam_["px_per_mm"]
        base = tl.load_png(folder / (f"paint_{view}.png" if kind == "lit" else f"flat_{view}.png"))[..., :3].astype(np.float64)
        pnt = tl.load_png(pf)[..., :3].astype(np.float64)
        msk = tl.load_png(folder / f"paint_{view}_mask.png")[..., :3].astype(np.float64)
        pos = load_exr(folder / f"paint_{view}_pos.exr")
        assert base.shape == pnt.shape == msk.shape, (view, base.shape, pnt.shape, msk.shape)
        lb, lp = tl.lin(base) @ LUM, tl.lin(pnt) @ LUM
        is_k = (np.abs(msk - np.array(code)) < 0.5).all(-1).astype(np.float64)
        L = np.log(np.clip(lp, 1e-4, None) / np.clip(lb, 1e-4, None))
        mramp = None
        if margin_mm > 0:
            other_ = ((msk.sum(-1) > 0.5) & (is_k < 0.5)).astype(np.float64)
            is_k = is_k * (1 - tl.smoothstep(0.0, 0.02, near(other_, margin_mm * pxmm)))
            # and the reading itself fades in from about 0.9 to 3 x margin_mm: cut off short, a raised band next to the strap
            # ends in a step that shades as a groove beside it
            rr_ = 1.5 * margin_mm * pxmm
            mramp = 1 - tl.smoothstep(0.0, 0.25, near(near(other_, rr_), rr_))
        seg_rep = None
        if segments:
            q_ = np.round(np.clip(base, 0, 1) * 63).astype(np.int64)
            lab_ = np.where(is_k > 0.5, (q_[..., 0] * 64 + q_[..., 1]) * 64 + q_[..., 2], -1).ravel()
            u_, inv_, cnt_ = np.unique(lab_, return_inverse=True, return_counts=True)
            med_ = np.zeros(len(u_))
            Lf_ = L.ravel()
            big_ = np.flatnonzero((cnt_ >= 400) & (u_ >= 0))
            for i_ in big_:
                med_[i_] = np.median(Lf_[inv_ == i_])
            L = L - med_[inv_].reshape(L.shape)
            is_k = is_k * ((cnt_ >= 400)[inv_].reshape(L.shape))
            seg_rep = dict(tones=int(len(big_)), offsets_p5_95=[round(float(v_), 3) for v_ in np.percentile(med_[big_], (5, 95))] if len(big_) else None)
        rb, rs = broad_mm * pxmm, smooth_mm * pxmm
        cov0 = near(near(is_k, rb), rb)
        dL = L - near(near(L * is_k, rb), rb) / np.maximum(cov0, 1e-5)
        ok = is_k * (1 - tl.smoothstep(*outlier, np.abs(dL)))             # what the painting redrew or moved: out, softly
        ok = tl.smoothstep(0.6, 1.0, near(ok, 2))                         # eroded about 2 px, softly
        L = L * ok
        cov2, covs = near(near(ok, rb), rb), near(near(ok, rs), rs)
        fine_ = near(near(L, rs), rs) / np.maximum(covs, 1e-5)
        broad = near(near(L, rb), rb) / np.maximum(cov2, 1e-5)
        conf = tl.smoothstep(0.5, 0.9, covs)
        wr = (fine_ - broad) * conf * tl.smoothstep(0.005, 0.03, cov2)
        if mramp is not None:
            wr = wr * mramp
        okw = near(ok, 1)
        if fill_mm > 0:
            rf = fill_mm * pxmm
            den_f = near(near(conf, rf), rf)
            fill = near(near(wr * conf, rf), rf) / np.maximum(den_f, 1e-5)
            hole = is_k * (1 - conf) * tl.smoothstep(0.3, 0.55, den_f)
            wr = wr + hole * fill
            okw = np.maximum(okw, near(hole, 1))
        hgt, wid = lb.shape
        c_, r_, u_, d_ = (np.array(cam_[k]) for k in ("centre", "right", "up", "toward"))
        pxm = pxmm * 1000
        xx = wid / 2 - 0.5 + ((P[ts_] - c_) @ r_) * pxm
        yy = hgt / 2 - 0.5 + ((P[ts_] - c_) @ u_) * pxm                 # load_png's rows run from the bottom
        inside = (xx > 0) & (xx < wid - 1) & (yy > 0) & (yy < hgt - 1)
        xi, yi = np.clip(np.round(xx).astype(int), 0, wid - 1), np.clip(np.round(yy).astype(int), 0, hgt - 1)
        dpos = np.linalg.norm(pos[yi, xi] - P[ts_], axis=1)
        seen_ = 1 - tl.smoothstep(0.004, 0.008, dpos)                    # keep a texel only within 8 mm of what the pixel shows
        jump = np.zeros(pos.shape[:2], bool)
        dv = np.linalg.norm(np.diff(pos, axis=0), axis=-1) > OCC_JUMP
        dh = np.linalg.norm(np.diff(pos, axis=1), axis=-1) > OCC_JUMP
        jump[:-1] |= dv
        jump[1:] |= dv
        jump[:, :-1] |= dh
        jump[:, 1:] |= dh
        occ = 1 - tl.smoothstep(0.0, 0.02, near(jump.astype(np.float64), OCC_MM * pxmm))
        occ = near(occ, OCC_MM * pxmm / 2)
        w = (np.clip(N[ts_].astype(np.float64) @ d_, 0, 1) ** 2 * inside * seen_ * np.clip(tl.bilinear(okw, xx, yy, wrap=False), 0, 1)
             * np.clip(tl.bilinear(occ, xx, yy, wrap=False), 0, 1))
        F = FRAME_FADE
        w = w * tl.smoothstep(0, F, xx) * tl.smoothstep(0, F, wid - 1 - xx) * tl.smoothstep(0, F, yy) * tl.smoothstep(0, F, hgt - 1 - yy)
        if handover is not None:
            w = w * handover(view, ts_)
        v_ = tl.bilinear(wr, xx, yy, wrap=False)
        num += w * v_
        wsum += w
        per[view] = (v_, w)
        if keep is not None:
            keep[view] = dict(v=v_.astype(np.float32), w=w.astype(np.float32), seen=(seen_ * inside).astype(np.float32),
                              ok=np.clip(tl.bilinear(okw, xx, yy, wrap=False), 0, 1).astype(np.float32),
                              occ=np.clip(tl.bilinear(occ, xx, yy, wrap=False), 0, 1).astype(np.float32))
        vrep[view] = dict(pixels=int(is_k.sum()), kept=round(float(ok.sum() / max(is_k.sum(), 1)), 3), texels_seen=int((w > 0.05).sum()),
                          pos_err_mm_p50_90=[round(float(q) * 1000, 2) for q in np.percentile(dpos[w > 0.05], (50, 90))] if (w > 0.05).any() else None,
                          log_p5_50_95=[round(float(q), 3) for q in np.percentile(wr[ok > 0.5], (5, 50, 95))] if (ok > 0.5).any() else None)
        if seg_rep is not None:
            vrep[view]["segments"] = seg_rep
    agree = {}
    vs = list(per)
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            (a, wa), (b, wb) = per[vs[i]], per[vs[j]]
            both = (wa > 0.25) & (wb > 0.25)
            if both.sum() > 2000:
                agree[f"{vs[i]}~{vs[j]}"] = dict(texels=int(both.sum()), r=round(float(np.corrcoef(a[both], b[both])[0, 1]), 3))
    out_ = num / (wsum + 0.15)
    if grazing is not None:
        out_ = out_ * tl.smoothstep(*grazing, wsum)
    return out_, wsum, dict(views=vrep, agreement=agree, unseen=int((wsum < 0.05).sum()), of=int(len(ts_)))


def height_to_normal_ortho(size, idx, H, P, texel_m, Nw):
    """tl.height_to_normal with the slope resolved into an orthogonal tangent frame (a copy of
    tools/texture_harlequin_m_painted.py's, 1.0.0.49): T is +U's direction in the surface, B the surface direction at
    right angles to it on +V's side, the slope along B solved from the two measured ones."""
    n_ = len(idx)
    pos = np.full(size * size, -1, np.int64)
    pos[idx] = np.arange(n_)
    Hm = H.astype(np.float64) / 1000.0
    col = idx % size
    out = {}
    for name, step, lo_ok, hi_ok in (("u", 1, col > 0, col < size - 1), ("v", size, idx >= size, idx < size * size - size)):
        nf = np.where(hi_ok, pos[np.clip(idx + step, 0, size * size - 1)], -1)
        nb = np.where(lo_ok, pos[np.clip(idx - step, 0, size * size - 1)], -1)
        vf = np.where((nf >= 0)[:, None], P[np.maximum(nf, 0)] - P, 0.0)
        vb = np.where((nb >= 0)[:, None], P - P[np.maximum(nb, 0)], 0.0)
        df, db = np.linalg.norm(vf, axis=1), np.linalg.norm(vb, axis=1)
        f = (nf >= 0) & (df < 3 * texel_m) & (df > 0)
        b = (nb >= 0) & (db < 3 * texel_m) & (db > 0)
        hf = np.where(f, Hm[np.maximum(nf, 0)] - Hm, 0.0)
        hb = np.where(b, Hm - Hm[np.maximum(nb, 0)], 0.0)
        num = np.where(f & b, hf + hb, np.where(f, hf, np.where(b, hb, 0.0)))
        den = np.where(f & b, df + db, np.where(f, df, np.where(b, db, 1.0)))
        vec = np.where((f & b)[:, None], vf + vb, np.where(f[:, None], vf, np.where(b[:, None], vb, 0.0)))
        out[name] = (num / den, vec)
    (su, vu), (sv, vv) = out["u"], out["v"]
    n3 = Nw.astype(np.float64)
    n3 /= np.maximum(np.linalg.norm(n3, axis=1, keepdims=True), 1e-9)
    T = vu - (vu * n3).sum(1, keepdims=True) * n3
    tl_ = np.linalg.norm(T, axis=1)
    T /= np.maximum(tl_, 1e-12)[:, None]
    Bp = np.cross(n3, T)
    vvn = vv / np.maximum(np.linalg.norm(vv, axis=1, keepdims=True), 1e-12)
    cos_, sin_ = (vvn * T).sum(1), (vvn * Bp).sum(1)
    ok = (tl_ > 0) & (np.abs(sin_) > 0.25) & (np.linalg.norm(vv, axis=1) > 0)
    gB = np.where(ok, (sv - cos_ * su) / np.where(ok, np.abs(sin_), 1.0), sv)
    frame = dict(sheared_over_10deg=round(float((np.abs(cos_[ok]) > np.sin(np.radians(10))).mean()), 3), no_frame=int((~ok).sum()))
    return np.stack([-su, -gB], axis=1), frame                            # the slopes (tangent, bitangent)
