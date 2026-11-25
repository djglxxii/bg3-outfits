"""Y2K tee: the folds' relief, recovered from the shading of the sheet itself (plan section 23).

  python tools/relief_y2k_tee.py [--size=4096] [--review=<dir>] [--k0=<mm>] [--lam=<x>]

Needs the bakes of tools/texture_y2k_tee.py (positions, normals, lines) at 2048 and at --size. For each view of the sheet:
1. Every texel of the tee the view faces is sent to its place on the picture (VIEWS: a straight scale, bent by landmarks where
   the sheet's pose or body differs: the sleeves hang lower on HUM_F's rest, her ribs are deeper).
2. The sheet's light is fitted: the picture's luminance as a quadratic of the model's smoothed normals (9 numbers). What the
   model's own form explains drops out; the rest is folds, seams and print.
3. The ratio to that, high-passed and faded where it isn't cloth (neckband, hems, hair, the picture's edges), is integrated
   along the light's direction on the picture, the way shading adds up, with long waves and the light's blind direction held
   down. The result is a height in mm, relative to the model's surface.

4. Each texel takes the heights of the views that face it, weighted by how squarely they do.

Writes reference/game/workbench/build-y2k-tee-tex/relief-<size>.npz: per texel of the bake the height (mm) and how much of it
the sheet shows (0-1), which tools/texture_y2k_tee.py composes with the knit, the seams and the rest.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SHEET = ROOT / "projects/y2k-jeans/art/source/reference/y2k-turnaround.png"
CACHE = ROOT / "reference/game/workbench/build-y2k-tee-tex"
OPT = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
SIZE = int(OPT.get("size", 4096))
K0 = float(OPT.get("k0", 38.0))       # mm: waves longer than this are the body's, not the cloth's [mine]
LAM = float(OPT.get("lam", 0.35))     # how hard the light's blind direction is held down [mine]
CLIP = float(OPT.get("clip", 0.16))   # the ratio levels off here: beyond it is a shadow or a border, not a slope [mine]
GAIN = 0.42                           # ratio per unit of slope toward the light: the fits give 0.41 at the front and 0.44 at the back;
                                      # the side views' fits are loose (1.5 and 1.9), so they use this too
F, BK, SL = 60, 61, 62


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def blur(a, s):
    """Gaussian blur, edges repeated."""
    if s <= 0:
        return a
    p = int(3 * s) + 1
    x = np.arange(-p, p + 1)
    k = np.exp(-x * x / (2 * s * s))
    k /= k.sum()
    b = np.pad(a, p, mode="edge")
    for ax in (0, 1):
        n = b.shape[ax]
        f = np.fft.rfft(b, n=n + 2 * p, axis=ax)
        sh = [1, 1]
        sh[ax] = -1
        c = np.fft.irfft(f * np.fft.rfft(k, n=n + 2 * p).reshape(sh), n=n + 2 * p, axis=ax)
        b = np.take(c, np.arange(p, p + n), axis=ax)
    return b[p:-p, p:-p]


def nblur(a, w, s):
    """Blur of a weighted by w."""
    return blur(a * w, s) / np.maximum(blur(w, s), 1e-4)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tps(src, dst, reg=0.0):
    """Thin-plate spline src -> dst (n, 2): returns f(points)."""
    def u(r2):
        return np.where(r2 > 0, r2 * np.log(np.maximum(r2, 1e-9)), 0)
    c, s = src.mean(0), src.std()
    S = (src - c) / s
    n = len(S)
    A = np.zeros((n + 3, n + 3))
    A[:n, :n] = u(((S[:, None] - S[None]) ** 2).sum(2)) + reg * np.eye(n)
    A[:n, n:] = np.column_stack([np.ones(n), S])
    A[n:, :n] = A[:n, n:].T
    w = np.linalg.solve(A, np.concatenate([dst, np.zeros((3, 2))]))

    def f(p):
        out = np.empty((len(p), 2))
        for a in range(0, len(p), 200000):
            q = (p[a:a + 200000] - c) / s
            out[a:a + 200000] = u(((q[:, None] - S[None]) ** 2).sum(2)) @ w[:n] + np.column_stack([np.ones(len(q)), q]) @ w[n:]
        return out
    return f


def smooth_normals(P, N, cell=4.0, sigma=7.0):
    """Normals averaged over the cloth round each point (voxels, Gaussian): the mesh's own sharp turn at the armhole's seam
    would switch a view on and off within a millimetre."""
    r = int(np.ceil(3 * sigma / cell))
    lo = P.min(0) - (r + 1) * cell
    g = (P - lo) / cell
    i0 = np.floor(g).astype(np.int64)
    f = (g - i0).astype(np.float32)
    shape = tuple(int(q) for q in i0.max(0) + r + 3)
    cor = []
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                cor.append((np.ravel_multi_index((i0[:, 0] + a, i0[:, 1] + b, i0[:, 2] + c), shape), w))
    x = np.arange(-r, r + 1) * cell
    k = np.exp(-x * x / (2 * sigma * sigma))
    out = np.empty_like(N)
    for d in range(3):
        G = sum(np.bincount(q, w * N[:, d], int(np.prod(shape))) for q, w in cor).reshape(shape)
        for ax in range(3):
            G = np.apply_along_axis(np.convolve, ax, G, k, mode="same")
        G = G.ravel()
        out[:, d] = sum(w * G[q] for q, w in cor)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


B = np.load(CACHE / "bake-2048.npz")
P, N, REG = B["P"].astype(float) * 1000, B["N"].astype(float), B["region"]
N /= np.linalg.norm(N, axis=1, keepdims=True)
LN = {k: v * 1000 for k, v in np.load(CACHE / "lines.npz").items()}
tee = Image.open(SHEET).convert("RGBA")
bg = Image.new("RGBA", tee.size, (128, 128, 128, 255))
bg.alpha_composite(tee)
tee = bg.convert("RGB")


def top(k):
    return LN[k][LN[k][:, 2].argmax()]


def low(k):
    return LN[k][LN[k][:, 2].argmin()]


# ------------------------------------------------------------------------------------------------ the views
# tile: the front detail picture, 0.301 x 0.312 mm a pixel at x7 (measured on the side lines and hem, 2026-11-24)
VIEWS = {
    "front": dict(box=(628, 748, 832, 915), up=7, axis=(0, 1, 0), mm=0.306, low=1.5,
                  px=lambda p: np.stack([717 + p[:, 0] / .301, 155 + (1519.5 - p[:, 2]) / .312], 1)),
    "back": dict(low=2.6, box=(880, 60, 1075, 190), up=5, axis=(0, -1, 0), mm=0.93,
                 px=lambda p: np.stack([452 - p[:, 0] / .918, 145 + (1532 - p[:, 2]) / .95], 1)),
    "right": dict(low=2.6, box=(545, 60, 660, 190), up=5, axis=(-1, 0, 0), mm=0.93, px=lambda p: np.stack([315 + p[:, 1] / .918, 145 + (1532 - p[:, 2]) / .95], 1)),
    "left": dict(low=2.6, box=(1320, 60, 1420, 190), up=5, axis=(1, 0, 0), mm=0.93, px=lambda p: np.stack([195 - p[:, 1] / .918, 145 + (1532 - p[:, 2]) / .95], 1)),
}


def landmarks(name):
    """(model mm points, sheet pixels): where the sheet shows each."""
    def P3(*q):
        return np.array(q, float)
    if name == "front":
        m = [top("armhole_0"), low("armhole_0"), top("cuff_0"), low("cuff_0"), top("armhole_1"), low("armhole_1"), top("cuff_1"), low("cuff_1"),
             low("neck_0"), low("bandtop_0"), top("shoulder_0") if LN["shoulder_0"][0, 0] > 0 else top("shoulder_1")]
        s = [(1190, 155), (1174, 585), (1400, 405), (1192, 612), (245, 155), (262, 585), (33, 430), (245, 612), (717, 198), (717, 155)]
        m = m[:10]
        for sgn in (1, -1):                                      # the sides below the armpit fit as they are
            for z in (1365, 1340, 1310, 1280, 1250):
                q = LN["side_1" if sgn > 0 else "side_0"]
                a = q[np.abs(q[:, 2] - z).argmin()]
                m.append(a)
                s.append(tuple(VIEWS["front"]["px"](a[None])[0]))
            m.append(P3(sgn * 92, 60, 1535))                     # the shoulder's slope beside the neckband
            s.append((717 + sgn * 265, 112))
            m.append(P3(sgn * 100, 60, 1470))
            s.append((717 + sgn * 100 / .301, 250))
        for x, z in ((0, 1450), (0, 1390), (0, 1330), (0, 1276), (-60, 1276), (60, 1276), (-60, 1390), (60, 1390)):
            m.append(P3(x, 100, z))
            s.append(tuple(VIEWS["front"]["px"](m[-1][None])[0]))
        return np.array(m), np.array(s, float)
    if name == "back":
        m, s = [], []
        for sgn, i in ((1, 1), (-1, 0)):
            for z in (1390, 1360, 1330, 1300, 1270, 1250):
                q = LN[f"side_{i}"]
                a = q[np.abs(q[:, 2] - z).argmin()]
                m.append(a)
                b = VIEWS["back"]["px"](a[None])[0]
                s.append((b[0] + (0 if z > 1300 else -sgn * (1300 - z) / 50 * 6), b[1]))   # a little wider at the hem
        # sheet: the sleeve's outer corner, its under corner and the underarm (crop pixels)
        for sgn, i in ((1, 0), (-1, 1)):
            c = 452
            m += [top(f"armhole_{i}"), top(f"cuff_{i}"), low(f"cuff_{i}")]
            s += [(c - sgn * 150, 122), (c - sgn * 240, 160), (c - sgn * 213, 262)]
        m += [np.array([0, -90, 1532.0]), np.array([0, -54, 1236.0])]
        s += [(452, 160), (452, 450)]
        return np.array(m), np.array(s, float)
    return None


def side_map(name, im_white):
    """Side views: at each height, the model's back edge, side seam and front edge go to the sheet's."""
    v = VIEWS[name]
    sgn = -1 if name == "right" else 1
    sel = np.isin(REG, (F, BK)) & (P[:, 2] < 1400) & (P[:, 0] * sgn > 0)
    zs = np.arange(1236, 1401, 4.0)
    q = LN["side_1" if sgn > 0 else "side_0"]
    rows = []
    for z in zs:
        s = sel & (np.abs(P[:, 2] - z) < 4)
        y0, y1 = P[s, 1].min(), P[s, 1].max()
        ysm = q[np.abs(q[:, 2] - z).argmin()][1]
        py = v["px"](np.array([[0, 0, z]]))[0, 1]
        r = int(np.clip(py, 0, im_white.shape[0] - 1))
        xs = np.flatnonzero(im_white[max(r - 2, 0):r + 3].max(0))
        rows.append((y0, ysm, y1, py, xs.min() if len(xs) else np.nan, xs.max() if len(xs) else np.nan))
    return zs, np.array(rows)


def to_px(name, pts, white):
    v = VIEWS[name]
    q = v["px"](pts)
    lm = landmarks(name)
    if lm is not None:
        base = v["px"](lm[0])
        return tps(base, lm[1])(q)
    zs, r = side_map(name, white)
    z = np.clip(pts[:, 2], zs[0], zs[-1])
    y0, ysm, y1 = (np.interp(z, zs, r[:, k]) for k in range(3))
    ok = np.isfinite(r[:, 4])
    xl, xr = (np.convolve(np.pad(np.interp(zs, zs[ok], r[ok, k]), 3, mode="edge"), np.ones(7) / 7, "valid") for k in (4, 5))
    xl, xr = np.interp(z, zs, xl), np.interp(z, zs, xr)
    # the sheet's side seam on the picture (crop pixels), read off the high-passed view
    sm = np.interp(q[:, 1], (290, 330, 430), (278, 287, 309) if name == "right" else (229, 222, 205))
    if name == "right":                                          # faces right: back edge left
        a, b, c_ = xl, sm, xr
    else:
        a, b, c_ = xr, sm, xl
    y = pts[:, 1]
    x = np.where(y < ysm, a + (b - a) * np.clip((y - y0) / np.maximum(ysm - y0, 1), 0, 1), b + (c_ - b) * np.clip((y - ysm) / np.maximum(y1 - ysm, 1), 0, 1))
    return np.stack([x, q[:, 1]], 1)


def invert(r, gx, gy, mm):
    """Height whose shading under a light leaning (gx right, gy up) on the picture is the ratio r."""
    H, W = r.shape
    g = np.hypot(gx, gy)
    pad = 160
    q = np.pad(r, pad)
    ky = -2 * np.pi * np.fft.fftfreq(q.shape[0], mm)[:, None]     # up is -row
    kx = 2 * np.pi * np.fft.rfftfreq(q.shape[1], mm)[None]
    kl = (kx * gx + ky * gy) / g
    k2 = kx ** 2 + ky ** 2
    R_ = np.fft.rfft2(q)
    k0 = 2 * np.pi / K0
    hp = k2 ** 2 / (k2 ** 2 + k0 ** 4)
    # r = -(g . grad h): R = -i g kl H
    X = R_ * hp * (1j * kl) / (g * (kl ** 2 + LAM * k2 * 0.15 + (0.35 * k0) ** 2))
    return np.fft.irfft2(X, s=q.shape)[pad:-pad, pad:-pad]


def solve(name):
    v = VIEWS[name]
    c = tee.crop(v["box"])
    im = np.asarray(c.resize((c.width * v["up"], c.height * v["up"]), Image.LANCZOS)).astype(float) / 255
    L = lin(im).mean(2)
    white = (im.min(2) > .55) & (im.max(2) - im.min(2) < .10)
    white |= blur(white.astype(float), 2.4 * v["up"]) > 0.8          # a fold's darkest spot inside the cloth
    ax = np.array(v["axis"], float)
    face = N @ ax
    sel = np.isin(REG, (F, BK, SL, 63)) & (face > 0.05)
    if name in ("right", "left"):
        sel &= (P[:, 2] < 1400) & np.isin(REG, (F, BK))
    q = to_px(name, P[sel], white)
    H, W = L.shape
    # splat the nearest cloth's normal on the picture
    ix = np.round(q).astype(int)
    ok = (ix[:, 0] >= 0) & (ix[:, 0] < W) & (ix[:, 1] >= 0) & (ix[:, 1] < H)
    dep = (P[sel] @ ax)[ok]
    order = np.argsort(dep)
    flat = (ix[ok][:, 1] * W + ix[ok][:, 0])[order]
    src = np.flatnonzero(sel)[ok][order]
    img = np.zeros((H * W, 3))
    hit = np.zeros(H * W)
    img[flat] = N[src]
    hit[flat] = 1
    img, hit = img.reshape(H, W, 3), hit.reshape(H, W)
    s_fill = 3.0 if name == "front" else 2.0
    cov = blur(hit, s_fill)
    M = np.stack([nblur(img[..., k], hit, s_fill) for k in range(3)], 2)
    s_n = 10 / v["mm"]                                            # the body's form: normals over 10 mm
    cw = (cov > 0.05).astype(float)
    M = np.stack([nblur(M[..., k], cw, s_n) for k in range(3)], 2)
    M /= np.maximum(np.linalg.norm(M, axis=2, keepdims=True), 1e-6)
    # picture axes
    right = {"front": (1, 0, 0), "back": (-1, 0, 0), "right": (0, 1, 0), "left": (0, -1, 0)}[name]
    nx, ny, nz = M @ np.array(right, float), M[..., 2], M @ ax
    use = white & (cov > 0.08)
    # cloth weight: away from the picture's non-white and from the model's other parts
    inside = blur(use.astype(float), 6 / v["mm"])
    w = ss(0.52, 0.90, inside)
    w *= ss(0.08, 0.35, nz)
    yy, xx = np.mgrid[0:H, 0:W]
    over = np.zeros((H, W))                                       # what lies over the cloth: hair, seams, the V
    if name == "front":
        hair = np.exp(-((xx - 420) / 26.) ** 4 - ((yy - 130) / 85.) ** 4) + np.exp(-((xx - 1058) / 24.) ** 4 - ((yy - 210) / 150.) ** 4)
        hair += np.exp(-((xx - 996) / 22.) ** 4 - ((yy - 130) / 70.) ** 4)
        over = np.maximum(over, np.clip(hair, 0, 1))
        w *= ss(205, 225, yy + 0.00018 * 0 * xx + 60 * ((xx - 717) / 280.) ** 2 * (np.abs(xx - 717) < 300))   # below the neckband
    def seg(a, b, r):                                            # 1 within r pixels of a straight line, fading over r more
        a, b = np.array(a, float), np.array(b, float)
        t = np.clip(((xx - a[0]) * (b - a)[0] + (yy - a[1]) * (b - a)[1]) / ((b - a) ** 2).sum(), 0, 1)
        return 1 - ss(r, 2 * r, np.hypot(xx - a[0] - t * (b - a)[0], yy - a[1] - t * (b - a)[1]))
    if name == "front":                                          # armhole seams and sleeve hems: drawn from the model's own lines
        for a, b, rr in (((241, 150), (246, 440), 8), ((1191, 150), (1186, 440), 8), ((33, 425), (238, 600), 28), ((1400, 440), (1200, 595), 28)):
            over = np.maximum(over, seg(a, b, rr))
    if name == "back":
        for a, b, rr in (((303, 150), (298, 262), 4), ((606, 150), (614, 262), 4), ((212, 165), (246, 268), 11), ((697, 165), (672, 268), 11)):
            over = np.maximum(over, seg(a, b, rr))
    if name in ("right", "left"):
        over = np.maximum(over, seg(*(((276, 285), (311, 440)) if name == "right" else ((230, 285), (203, 440))), 5))
    if name == "back":
        w *= ss(162, 186, yy)
        vee = np.exp(-((xx - 452) / 34.) ** 6 - ((yy - 182) / 24.) ** 6)
        over = np.maximum(over, np.clip(vee, 0, 1))
    if name in ("right", "left"):
        w *= ss(300, 330, yy)
    # second-order light on the smoothed normals
    A = np.stack([np.ones_like(nx), nx, ny, nz, nx * ny, nx * nz, ny * nz, nx * nx, ny * ny], 2)
    k = use & (w > 0.5) & (over < 0.3)
    co, *_ = np.linalg.lstsq(A[k], L[k], rcond=None)
    fit = A @ co
    res = np.where(use, L / np.maximum(fit, 0.05) - 1, 0)
    gain = np.stack([co[1] + co[4] * ny + co[5] * nz + 2 * co[7] * nx, co[2] + co[4] * nx + co[6] * nz + 2 * co[8] * ny], 2) / np.maximum(fit, .05)[..., None]
    gx, gy = float(np.average(gain[..., 0], weights=w * use)), float(np.average(gain[..., 1], weights=w * use))
    ww = w * use
    res = res - nblur(res, np.maximum(ww, 1e-3), 0.45 * K0 / v["mm"])
    r = CLIP * np.tanh(nblur(res, np.maximum(use.astype(float), 1e-3), v["low"] / v["mm"]) / CLIP) * ww
    r = r * (1 - over) + nblur(r, np.maximum(1 - over, 1e-3), 9 / v["mm"]) * over     # filled from beside: a hole's edges would draw lines
    r2 = float((((L - fit) ** 2)[k]).mean() / L[k].var())
    h = invert(r, 0.0, GAIN, v["mm"])
    print(name, "L", L[k].mean().round(3), "unexplained", round(r2, 3), "gain x,y", round(gx, 3), round(gy, 3),
          "ratio sd", r[k].std().round(4), "height mm p1 p50 p99", np.percentile(h[k], [1, 50, 99]).round(2))
    return dict(h=h, w=ww, r=r, L=L, fit=np.where(use, fit, 0), white=white)


B2 = B if SIZE == 2048 else np.load(CACHE / f"bake-{SIZE}.npz")
P2, N2, REG2 = B2["P"].astype(float) * 1000, B2["N"].astype(float), B2["region"]
N2 /= np.linalg.norm(N2, axis=1, keepdims=True)
NS2 = N2.copy()
o_ = np.isin(REG2, (F, BK, SL))
NS2[o_] = smooth_normals(P2[o_], N2[o_])
num, den = np.zeros(len(P2), np.float32), np.zeros(len(P2), np.float32)


def bil(img, q):
    H, W = img.shape
    x, y = np.clip(q[:, 0], 0, W - 1.001), np.clip(q[:, 1], 0, H - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, t = x - i, y - j
    return (img[j, i] * (1 - u) + img[j, i + 1] * u) * (1 - t) + (img[j + 1, i] * (1 - u) + img[j + 1, i + 1] * u) * t


for name in VIEWS:
    s = solve(name)
    v = VIEWS[name]
    ax = np.array(v["axis"], float)
    f = NS2 @ ax
    sel = np.isin(REG2, (F, BK, SL)) & (f > 0.03)
    if name in ("right", "left"):
        sel &= (P2[:, 2] < 1400) & np.isin(REG2, (F, BK))
    sel = np.flatnonzero(sel)
    q = to_px(name, P2[sel], s["white"])
    wv = bil(blur(s["w"], 4 / v["mm"]), q) * (ss(0.03, 0.6, f[sel]) if name in ("front", "back") else ss(0.35, 0.85, f[sel]))
    num[sel] += (bil(s["h"], q) * wv).astype(np.float32)
    den[sel] += wv.astype(np.float32)
    if "review" in OPT:
        d = Path(OPT["review"])
        d.mkdir(parents=True, exist_ok=True)
        mm = v["mm"]
        gy_, gx_ = np.gradient(s["h"], mm)
        relit = np.clip(.5 + 1.6 * gy_, 0, 1)                     # lit from above
        tiles = [np.clip(s["L"] / 1.0, 0, 1) ** (1 / 2.2), np.clip(s["fit"], 0, 1) ** (1 / 2.2), np.clip(.5 + 4 * s["r"], 0, 1), relit]
        Image.fromarray((np.concatenate([np.concatenate(tiles[:2], 1), np.concatenate(tiles[2:], 1)], 0) * 255).astype(np.uint8)).save(d / f"relief_{name}.png")
h = num / np.maximum(den, 1e-6) * ss(0.02, 0.35, den)               # what a view shows at a slant keeps its height
np.savez(CACHE / f"relief-{SIZE}.npz", h=h.astype(np.float32), w=ss(0.02, 0.35, den).astype(np.float32))
k = den > 0.5
print("per texel: sheet shows", round(float((den > 0.5).mean()), 3), "height p1 p50 p99", np.percentile(h[k], [1, 50, 99]).round(2))
