"""Pop Princess crop tee: the folds' relief, read from the shading of the approved views (stage 6).

  python tools/relief_pop_princess_top.py [--review=<dir>] [--k0=<mm>] [--lam=<x>] [--clip=<x>] [--cache=<dir>]
  (--cache=reference/game/workbench/build-pop-princess-covered-tex: the covered tee's bake; texture script --tee=)

The user (2026-12-02), on the views' tee: "I really love the look of the comparison shirt. Later, would it be possible
to use painted textures to simulate the wrinkles around the arm area?" This is tools/relief_y2k_tee.py (passed in game)
on views that need no warping: the four approved views (projects/pop-princess/reference/pack/{front,back,left,right}.png)
were painted over orthographic renders of this workbench's body (tools/refpack_body_views.py: 2048 x 2560, 1.3 px/mm,
mid 916.5 mm above the sole, flipped left to right; the sole is at world z -6.8 mm), and the tee was built to them.
Needs the bake of tools/texture_pop_princess_clothes.py (bake-4096.npz). For each view:
1. The tee's texels that face the view go straight to their pixels; their normals, smoothed over 10 mm, are splatted.
2. The view's light is fitted: the picture's luminance as a quadratic of those normals (9 numbers). What the model's own
   form explains drops out; the rest is folds, seams and the painter's noise.
3. The ratio to that, high-passed and faded where it isn't open cloth (the neckband, the hem and sleeve bands, the
   seams, the arms and the body), is integrated along the light's direction, long waves and the light's blind
   direction held down: a height in mm, relative to the model's surface.
4. Each texel takes the heights of the views that see it, weighted by how squarely. The front and back only: the side
   views were painted on a body without arms (objects.md) and sit 1-2 cm off the model (--sides=1 adds them, below the
   armholes).

Writes reference/game/workbench/build-pop-princess-clothes-tex/relief-4096.npz: per texel of the bake the height (mm)
and how much of it the views show (0-1).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "projects/pop-princess/reference/pack"
OPT = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
CACHE = ROOT / OPT.get("cache", "reference/game/workbench/build-pop-princess-clothes-tex")
K0 = float(OPT.get("k0", 38.0))       # mm: waves longer than this are the body's, not the cloth's [mine, as the Y2K tee]
LAM = float(OPT.get("lam", 0.35))     # how hard the light's blind direction is held down [as the Y2K tee]
CLIP = float(OPT.get("clip", 0.16))   # the ratio levels off here [as the Y2K tee]
GAIN = 0.42                           # ratio per unit of slope toward the light, where a view's own fit is loose [Y2K's fits]
PXMM, MID, SOLE, CX, CY = 1.3, 916.5, -6.8, 1024, 1280      # refpack_body_views; the sole: create_pop_princess_top.py
MM = 1 / PXMM
F, BK, SL = 60, 61, 62
SUB = 3                               # every third texel is splatted (8.7 texels a pixel)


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
    return blur(a * w, s) / np.maximum(blur(w, s), 1e-4)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smooth_normals(Ps, Ns, Pd, cell=4.0, sigma=7.0):
    """Normals of the points Ps averaged over the cloth (voxels, Gaussian), read at the points Pd."""
    r = int(np.ceil(3 * sigma / cell))
    lo = np.minimum(Ps.min(0), Pd.min(0)) - (r + 1) * cell
    hi = np.maximum(Ps.max(0), Pd.max(0))
    shape = tuple(int(q) for q in np.floor((hi - lo) / cell).astype(int) + r + 3)

    def corners(P):
        g = (P - lo) / cell
        i0 = np.floor(g).astype(np.int64)
        f = (g - i0).astype(np.float32)
        out = []
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                    out.append((np.ravel_multi_index((i0[:, 0] + a, i0[:, 1] + b, i0[:, 2] + c), shape), w))
        return out
    cs, cd = corners(Ps), corners(Pd)
    x = np.arange(-r, r + 1) * cell
    k = np.exp(-x * x / (2 * sigma * sigma))
    out = np.empty((len(Pd), 3), np.float32)
    for d in range(3):
        G = sum(np.bincount(q, w * Ns[:, d], int(np.prod(shape))) for q, w in cs).reshape(shape)
        for ax in range(3):
            G = np.apply_along_axis(np.convolve, ax, G, k, mode="same")
        G = G.ravel()
        out[:, d] = sum(w * G[q] for q, w in cd)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


def py(p):
    return CY - (p[:, 2] - SOLE - MID) * PXMM


VIEWS = {   # axis: toward the camera; right: the picture's right; px: world mm -> picture pixels
    "front": dict(axis=(0, 1, 0), right=(1, 0, 0), px=lambda p: np.stack([CX + p[:, 0] * PXMM, py(p)], 1)),
    "back": dict(axis=(0, -1, 0), right=(-1, 0, 0), px=lambda p: np.stack([CX - p[:, 0] * PXMM, py(p)], 1)),
    "left": dict(axis=(1, 0, 0), right=(0, -1, 0), px=lambda p: np.stack([CX - p[:, 1] * PXMM, py(p)], 1)),
    "right": dict(axis=(-1, 0, 0), right=(0, 1, 0), px=lambda p: np.stack([CX + p[:, 1] * PXMM, py(p)], 1)),
}

B = np.load(CACHE / "bake-4096.npz")
n = len(B["idx"])
P, REG, PIECE = B["P"].astype(np.float64) * 1000, B["region"], B["piece"]
N = B["N"].astype(np.float64)
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def dist(k):
    d = np.full(n, 1e3, np.float32)
    d[B[k + "_i"]] = B[k + "_d"]
    return d


D = {k: dist(k) for k in ("hem", "neck", "side", "shoulder", "armhole", "cuff", "underarm", "bandtop")}
SHELL = np.flatnonzero((PIECE == 0) & np.isin(REG, (F, BK, SL)))
# open cloth: away from the seams, and above the hem's and below the sleeves' stitched bands (14 mm, objects.md rows 3-4)
# (the hem 18-24 and the neck 4-9 mm: the back view paints its hem about 8 mm above the model's, and the neckband's
# shadow a few mm below the model's seam [measured on the review overlays])
KEEP = (ss(3, 7, D["armhole"]) * ss(2, 5, np.minimum(D["side"], D["shoulder"])) * ss(18, 24, D["hem"]) * ss(13, 17, D["cuff"])
        * ss(4, 9, D["neck"]) * ss(1.5, 4, D["underarm"]))
sub = SHELL[::SUB]
NS = smooth_normals(P[sub], N[sub], P[SHELL])                     # every shell texel's smoothed normal
NSUB = NS[::SUB][:len(sub)]
print("shell texels", len(SHELL), "splatted", len(sub))


def bil(img, q):
    H, W = img.shape
    x, y = np.clip(q[:, 0], 0, W - 1.001), np.clip(q[:, 1], 0, H - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, t = x - i, y - j
    return (img[j, i] * (1 - u) + img[j, i + 1] * u) * (1 - t) + (img[j + 1, i] * (1 - u) + img[j + 1, i + 1] * u) * t


def invert(r, gx, gy):
    """Height whose shading under a light leaning (gx right, gy up) on the picture is the ratio r."""
    g = np.hypot(gx, gy)
    pad = 160
    q = np.pad(r, pad)
    ky = -2 * np.pi * np.fft.fftfreq(q.shape[0], MM)[:, None]
    kx = 2 * np.pi * np.fft.rfftfreq(q.shape[1], MM)[None]
    kl = (kx * gx + ky * gy) / g
    k2 = kx ** 2 + ky ** 2
    k0 = 2 * np.pi / K0
    hp = k2 ** 2 / (k2 ** 2 + k0 ** 4)
    X = np.fft.rfft2(q) * hp * (1j * kl) / (g * (kl ** 2 + LAM * k2 * 0.15 + (0.35 * k0) ** 2))
    return np.fft.irfft2(X, s=q.shape)[pad:-pad, pad:-pad]


def view_sel(name, idx, nrm):
    v = VIEWS[name]
    f = nrm @ np.array(v["axis"], float)
    ok = f > 0.03
    if name in ("left", "right"):                                 # painted without arms: the panels below the armholes
        ok &= np.isin(REG[idx], (F, BK)) & (P[idx, 2] < 1400) & (D["armhole"][idx] > 20)
    return ok, f


def solve(name):
    v = VIEWS[name]
    im = np.asarray(Image.open(PACK / f"{name}.png").convert("RGB")).astype(np.float64) / 255
    H, W = im.shape[:2]
    L = lin(im).mean(2)
    cloth = (im[..., 0] - im[..., 1] > 0.20) & (im[..., 0] > 0.55)
    cloth |= blur(cloth.astype(float), 2.0) > 0.8
    ok, _ = view_sel(name, sub, NSUB)
    s_i = sub[ok]
    q = v["px"](P[s_i])
    ix = np.round(q).astype(int)
    inn = (ix[:, 0] >= 0) & (ix[:, 0] < W) & (ix[:, 1] >= 0) & (ix[:, 1] < H)
    ax = np.array(v["axis"], float)
    dep = (P[s_i] @ ax)[inn]
    order = np.argsort(dep)                                        # the nearest written last
    flat = (ix[inn][:, 1] * W + ix[inn][:, 0])[order]
    nn = NSUB[ok][inn][order]
    kk = KEEP[s_i][inn][order]
    img, hit, zb, over = np.zeros((H * W, 3)), np.zeros(H * W), np.full(H * W, -1e9), np.zeros(H * W)
    img[flat], hit[flat], zb[flat], over[flat] = nn, 1, dep[order], 1 - kk
    img, hit, zb, over = img.reshape(H, W, 3), hit.reshape(H, W), zb.reshape(H, W), over.reshape(H, W)
    cov = blur(hit, 2.0)
    M = np.stack([nblur(img[..., k], hit, 2.0) for k in range(3)], 2)
    cw = (cov > 0.05).astype(float)
    M = np.stack([nblur(M[..., k], cw, 10 / MM) for k in range(3)], 2)
    M /= np.maximum(np.linalg.norm(M, axis=2, keepdims=True), 1e-6)
    nx, ny, nz = M @ np.array(v["right"], float), M[..., 2], M @ ax
    over = np.clip(nblur(over, hit, 1.5), 0, 1) * (cov > 0.05)
    use = cloth & (cov > 0.08)
    w = ss(0.52, 0.90, blur(use.astype(float), 6 / MM)) * ss(0.08, 0.35, nz)
    A = np.stack([np.ones_like(nx), nx, ny, nz, nx * ny, nx * nz, ny * nz, nx * nx, ny * ny], 2)
    k = use & (w > 0.5) & (over < 0.3)
    co, *_ = np.linalg.lstsq(A[k], L[k], rcond=None)
    fit = A @ co
    res = np.where(use, L / np.maximum(fit, 0.05) - 1, 0)
    gain = np.stack([co[1] + co[4] * ny + co[5] * nz + 2 * co[7] * nx, co[2] + co[4] * nx + co[6] * nz + 2 * co[8] * ny], 2) / np.maximum(fit, .05)[..., None]
    ww = w * use * (1 - over)
    gx, gy = float(np.average(gain[..., 0], weights=ww + 1e-9)), float(np.average(gain[..., 1], weights=ww + 1e-9))
    res = res - nblur(res, np.maximum(ww, 1e-3), 0.45 * K0 / MM)
    r = CLIP * np.tanh(nblur(res, np.maximum(use.astype(float), 1e-3), 1.5 / MM) / CLIP) * w * use
    r = r * (1 - over) + nblur(r, np.maximum(1 - over, 1e-3), 9 / MM) * over      # seams filled from beside
    r2 = float((((L - fit) ** 2)[k]).mean() / L[k].var())
    g = np.hypot(gx, gy)
    lx, ly = (gx, gy) if g > 0.2 else (0.0, GAIN)                  # the view's own light where its fit says where it is
    h = invert(r, lx, ly)
    print(name, "L", L[k].mean().round(3), "unexplained", round(r2, 3), "gain x,y", round(gx, 3), round(gy, 3), "used", round(lx, 3), round(ly, 3),
          "ratio sd", r[k].std().round(4), "height mm p1 p50 p99", np.percentile(h[k], [1, 50, 99]).round(2))
    return dict(h=h, w=ww, r=r, L=L, fit=np.where(use, fit, 0), zb=zb, hit=hit, cloth=cloth, over=over, im=im)


num, den = np.zeros(n, np.float32), np.zeros(n, np.float32)
# The side views are left out unless --sides=1: painted on a body without arms, they show a capped armhole, not the
# sleeve, and their tee sits 1-2 cm off the model's (review overlay): only the painter's mottle comes through.
for name in [v for v in VIEWS if OPT.get("sides") == "1" or v in ("front", "back")]:
    s = solve(name)
    v = VIEWS[name]
    ok, f = view_sel(name, SHELL, NS)
    sel = SHELL[ok]
    q = v["px"](P[sel])
    zb = np.where(s["hit"] > 0, s["zb"], -1e9)
    zmax = np.maximum.reduce([np.roll(np.roll(zb, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    seen = (P[sel] @ np.array(v["axis"], float)) > zmax[np.clip(np.round(q[:, 1]).astype(int), 0, zb.shape[0] - 1),
                                                          np.clip(np.round(q[:, 0]).astype(int), 0, zb.shape[1] - 1)] - 4.0
    facing = ss(0.03, 0.6, f[ok]) if name in ("front", "back") else ss(0.35, 0.85, f[ok])
    wv = bil(blur(s["w"], 4 / MM), q) * facing * seen
    num[sel] += (bil(s["h"], q) * wv).astype(np.float32)
    den[sel] += wv.astype(np.float32)
    if "review" in OPT:
        d = Path(OPT["review"])
        d.mkdir(parents=True, exist_ok=True)
        gy_, gx_ = np.gradient(s["h"], MM)
        relit = np.clip(.5 - 1.6 * gy_, 0, 1)                    # lit from above (rows run down)
        tint = s["im"].copy()
        tint[s["hit"] > 0] = 0.5 * tint[s["hit"] > 0] + 0.5 * np.array([0.0, 0.6, 1.0])
        tiles = [np.clip(s["L"], 0, 1) ** (1 / 2.2), np.clip(s["fit"], 0, 1) ** (1 / 2.2), np.clip(.5 + 4 * s["r"], 0, 1), relit]
        y0, y1, x0, x1 = 380, 860, 520, 1530
        crop = [np.repeat(t[y0:y1, x0:x1, None], 3, 2) for t in tiles] + [tint[y0:y1, x0:x1], np.repeat(s["over"][y0:y1, x0:x1, None], 3, 2)]
        Image.fromarray((np.concatenate([np.concatenate(crop[:2], 1), np.concatenate(crop[2:4], 1), np.concatenate(crop[4:], 1)], 0) * 255)
                        .astype(np.uint8)).save(d / f"relief_{name}.png")
h = num / np.maximum(den, 1e-6) * ss(0.02, 0.35, den)
np.savez(CACHE / "relief-4096.npz", h=h.astype(np.float32), w=ss(0.02, 0.35, den).astype(np.float32))
k = den > 0.5
print("per texel: views show", round(float(k[SHELL].mean()), 3), "of the shell; height p1 p50 p99", np.percentile(h[k], [1, 50, 99]).round(2))
