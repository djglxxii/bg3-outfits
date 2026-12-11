"""Hello Owlie boots, fur trial stage 1 (Body Type 1, HUM_F): the cuff's and pom-poms' fur as alpha cards cut from
Larian's Barbarian_A boot fur, on our own strand atlas. A TRIAL: it works on a copy of the workbench
(reference/game/workbench/hello-owlie-fur.blend) and writes its textures to reference/game/hello-owlie/fur-trial/
(git-ignored); nothing in any art/ folder changes.

Why (2026-12-11): the user said the cuff looks "sort of like styrofoam" in game. The fur study
(projects/hello-owlie-boots/review/fur-study/notes.md) measured why: a smooth closed roll with two see-through shells
3.8 and 7.5 mm out and a hard-edged blob alpha. Larian's boot ruff is separate rooted cards on a strand atlas. The user
approved cutting the cards from Larian's barbarian boots, made shorter and plusher than Larian's pelt (the source picture:
soft fluffy white faux-fur cuffs and pom-poms), on our own material so the fur keeps taking dye.

What it builds (all sizes [mine] unless named):
- HO_BootFur keeps the roll (tag 90) and its backing (97); the two offset shells (93, 94) are deleted. The roll is the
  fur's base: a trial BM copy repaints its texels as dense short under-fur (tufts and hollows), so no bare core shows
  between cards.
- HO_PomPoms: the two shells (95, 96) deleted, the core (92) shrunk to POM_CORE_MM and raised so the cord's tail still
  ends inside it (same topology, so its UVs and weights stand).
- HO_BootFurCards (new): the cards. Each is one of Larian's 4-triangle folded cards (or a 24-triangle bent card cut to
  8 triangles), its shape (fold, tip width, lean, bend) kept in its own frame and resized: rooted ON the roll (its root
  edge 0.2 mm off it), leaning out along a flow field with a parting at the roll's outer waist (above it the fibres flow
  up, over the top and into the mouth; below it, down and under), turned by a smooth field and a jitter, at an
  elevation off the surface. A card that would cross the leg, the shaft, the sole, the cord, the patch, the roll or a
  pom-pom core is shortened, then steepened, then left out; one that crosses another card within ROOT_ZONE of the
  surface (a card's root) is left out. Card tips may cross other card tips (Larian's ruff: 15,976 crossing pairs).
  Weights: the roll's (or the pom-pom core's) at the card's root, so a card is rigid with what it grows from.
  Normals: the surface normal at the root. UV map "UVMap" maps a sprite cell of the trial card atlas (fur_cards_*.png).

  python tools/create_hello_owlie_boot_fur.py atlas                      draws the trial atlas (no Blender)
  tools/bin/blender.cmd --background reference/game/workbench/hello-owlie-fur.blend --python-exit-code 1
      --python tools/create_hello_owlie_boot_fur.py -- [--save] [--strict] [key=value ...]
  ... --python tools/create_hello_owlie_boot_fur.py -- poses           pose check of the built cards (never saves)
"""
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIAL = ROOT / "reference/game/hello-owlie/fur-trial"
REVIEW = ROOT / "projects/hello-owlie-boots/review/fur-trial"
LARIAN_GLB = ROOT / "reference/game/fur-study/meshes/HUM_F_ARM_Barbarian_A_Footwear.glb"
LARIAN_FUR = "HUM_F_ARM_Barbarian_A_Footwear_Fur_Mesh"
LARIAN_BASE = "HUM_F_ARM_Barbarian_A_Footwear_Mesh"

# ---- the atlas (drawn by code; no image-model calls) ----------------------------------------------------------------
ATLAS = 1024                      # px, 4 x 4 cells of 256
CELLS = 4
SPRITE_MM = 24.0                  # mm a cell's height stands for (a median card): fibre widths are set at this scale
FIBRE_MM = (0.50, 0.75)           # fibre width at the root, mm (the brief: 0.5-0.8 mm)
FIBRES = (140, 200)               # fibres per tuft


def draw_atlas(seed=11):
    """16 soft plush tufts, root at the bottom of each cell (v = 0), each a bundle of fine fibres that splay out of a
    root bundle, crimp a little and taper to soft tips: white, darker at the root, alpha graded at the fibre edges and
    toward the tips. Returns BM (RGBA, fill colour under clear texels = the fibre colour), NM (tangent space, OpenGL:
    +y = +v), R (roughness), and alpha shares."""
    import numpy as np
    rng = np.random.default_rng(seed)
    S, C = ATLAS, ATLAS // CELLS
    px_mm = C / SPRITE_MM
    A = np.zeros((S, S), np.float32)              # coverage (alpha), image rows top-down
    RGB = np.zeros((S, S), np.float32)            # brightness, premultiplied by coverage
    NX = np.zeros((S, S), np.float32)
    NY = np.zeros((S, S), np.float32)
    for cell in range(CELLS * CELLS):
        cx0, cy0 = (cell % CELLS) * C, (cell // CELLS) * C
        nfib = int(rng.integers(*FIBRES))
        spread = rng.uniform(0.18, 0.28)         # root bundle half width (share of the cell)
        fan = math.radians(rng.uniform(35, 60))   # how far the side fibres splay
        lean = math.radians(rng.normal(0, 7))     # the tuft's own lean
        curl = rng.uniform(0.5, 1.1)
        for f in range(nfib):
            x0 = 0.5 + np.clip(rng.normal(0, spread), -0.36, 0.36)
            y0 = 0.30 * rng.random() ** 1.6           # fibres start up the lower third: no solid root band
            side = (x0 - 0.5) / 0.36
            th0 = lean + side * fan + rng.normal(0, math.radians(11))
            length = rng.uniform(0.40, 1.0) * (1 - 0.2 * abs(side) ** 1.5) * (1 - 0.5 * y0)
            wisp = rng.random() < 0.35            # a finer, paler wisp: the soft outline
            if not wisp and rng.random() < 0.30:  # short under-fibres thicken the root
                length *= rng.uniform(0.35, 0.6)
            k = rng.normal(0, curl) * (1.8 if wisp else 1.0)      # bend (radians over the fibre)
            amp, lam, ph = math.radians(rng.uniform(8, 18)), rng.uniform(0.14, 0.28), rng.uniform(0, 2 * math.pi)
            w0 = (0.42 if wisp else rng.uniform(*FIBRE_MM)) * px_mm / 2   # half width, px
            peak = 0.55 if wisp else 0.92         # a fibre's own opacity: overlapping fibres build the solid root
            bright = rng.uniform(0.93, 1.0)
            n = 28
            s = np.linspace(0, 1, n + 1)
            th = th0 + k * s * (1 + 0.5 * s) + amp * np.sin(2 * math.pi * s * length / lam + ph)
            ds = length / n
            xs = x0 + np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * ds)])
            ys = y0 + np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * ds)])
            X = cx0 + xs * C                       # to pixels: x right, y down
            Y = cy0 + (C - 1) - ys * C
            # the fibre on its own canvas (max over its segments, so the joins don't double up), then over the tuft
            pad = w0 + 3
            lo_x, hi_x = int(max(cx0, math.floor(X.min() - pad))), int(min(cx0 + C - 1, math.ceil(X.max() + pad)))
            lo_y, hi_y = int(max(cy0, math.floor(Y.min() - pad))), int(min(cy0 + C - 1, math.ceil(Y.max() + pad)))
            if lo_x > hi_x or lo_y > hi_y:
                continue
            yy, xx = np.mgrid[lo_y:hi_y + 1, lo_x:hi_x + 1].astype(np.float32)
            fc = np.zeros(xx.shape, np.float32)
            fb = np.zeros(xx.shape, np.float32)
            fnx = np.zeros(xx.shape, np.float32)
            fny = np.zeros(xx.shape, np.float32)
            for i in range(n):
                t0, t1 = s[i], s[i + 1]
                hw = w0 * (1 - 0.8 * t0) ** 0.8
                xa, ya, xb, yb = X[i], Y[i], X[i + 1], Y[i + 1]
                m = (np.abs(xx + 0.5 - 0.5 * (xa + xb)) < abs(xb - xa) / 2 + hw + 2) & (np.abs(yy + 0.5 - 0.5 * (ya + yb)) < abs(yb - ya) / 2 + hw + 2)
                if not m.any():
                    continue
                dx, dy = xb - xa, yb - ya
                L2 = dx * dx + dy * dy + 1e-9
                u = np.clip(((xx[m] + 0.5 - xa) * dx + (yy[m] + 0.5 - ya) * dy) / L2, 0, 1)
                px_, py_ = xa + u * dx - (xx[m] + 0.5), ya + u * dy - (yy[m] + 0.5)
                d = np.sqrt(px_ * px_ + py_ * py_)
                tt = t0 + u * (t1 - t0)
                a_tip = np.clip((1 - tt) / 0.5, 0, 1)            # graded over the last half of the fibre, per texel
                a_tip = a_tip * a_tip * (3 - 2 * a_tip)
                cov = np.clip((hw + 0.6 - d) / 1.2, 0, 1) * a_tip * peak   # 1.2 px soft edge
                better = cov > fc[m]
                if not better.any():
                    continue
                L = math.sqrt(L2)
                perp = (-dy / L, dx / L)
                sgn = np.clip((-(px_) * perp[0] - (py_) * perp[1]) / max(hw, 0.5), -1, 1) * 0.7
                b = bright * (0.88 + 0.12 * np.clip(tt * 1.5, 0, 1) ** 0.7) * (0.97 if wisp else 1.0)   # darker toward the root
                idx = np.flatnonzero(m.ravel())[better]
                fc.ravel()[idx] = cov[better]
                fb.ravel()[idx] = b[better]
                fnx.ravel()[idx] = (sgn * perp[0])[better]
                fny.ravel()[idx] = (-sgn * perp[1])[better]          # image y down -> +v up
            # keep clear of the cell's sides and top: no hard cut where a card's edge is
            ex = np.minimum(xx + 0.5 - cx0, cx0 + C - (xx + 0.5))
            ey = (yy + 0.5) - cy0
            eb = cy0 + C - (yy + 0.5)                       # and fade in over the root's first 6%: no hard root line
            over = fc * np.clip(ex / 10.0, 0, 1) * np.clip(ey / 10.0, 0, 1) * np.clip(eb / (0.06 * C), 0.15, 1)
            sl = (slice(lo_y, hi_y + 1), slice(lo_x, hi_x + 1))
            RGB[sl] = RGB[sl] * (1 - over) + fb * over
            NX[sl] = NX[sl] * (1 - over) + fnx * over
            NY[sl] = NY[sl] * (1 - over) + fny * over
            A[sl] = A[sl] + over * (1 - A[sl])
    # colour where nothing is: the fibre colour spread out (never black, or mipmaps darken the edges)
    col = np.where(A > 1e-3, RGB / np.maximum(A, 1e-3), 0)
    fill = _spread(col, A > 0.02, iters=40)
    col = np.where(A > 0.02, col, fill)
    col = np.clip(col, 0, 1)
    white = np.array([1.0, 0.99, 0.975], np.float32)
    BM = np.zeros((S, S, 4), np.float32)
    BM[..., :3] = col[..., None] * white
    BM[..., 3] = np.clip(A, 0, 1)
    nz = np.sqrt(np.clip(1 - NX ** 2 - NY ** 2, 0, 1))
    NM = np.stack([NX * 0.5 + 0.5, NY * 0.5 + 0.5, nz * 0.5 + 0.5], -1)
    NM[A < 0.02] = (0.5, 0.5, 1.0)
    R = np.full((S, S), 0.95, np.float32)
    a8 = np.round(BM[..., 3] * 255).astype(np.uint8)
    shares = dict(clear=float((a8 == 0).mean()), graded=float(((a8 > 0) & (a8 < 255)).mean()), solid=float((a8 == 255).mean()))
    shares["cut_0.5_opaque"] = float((a8 >= 128).mean())
    return BM, NM, R, shares, px_mm


def _spread(col, have, iters=40):
    """Fill the texels without fibre with the average of their filled neighbours, ring by ring."""
    import numpy as np
    c = np.where(have, col, 0).astype(np.float32)
    h = have.astype(np.float32)
    for _ in range(iters):
        cs = sum(np.roll(np.roll(c, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        hs = sum(np.roll(np.roll(h, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        grow = (h == 0) & (hs > 0)
        c = np.where(grow, cs / np.maximum(hs, 1e-6), c)
        h = np.where(grow, 1.0, h)
    return np.where(h > 0, c, 0.9)


def atlas_main():
    import numpy as np
    from PIL import Image
    TRIAL.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    BM, NM, R, shares, px_mm = draw_atlas()
    to8 = lambda a: np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(to8(BM), "RGBA").save(TRIAL / "fur_cards_BM.png")
    Image.fromarray(to8(NM), "RGB").save(TRIAL / "fur_cards_NM.png")
    Image.fromarray(to8(R), "L").save(TRIAL / "fur_cards_R.png")
    # a preview on grey, for the sheet
    a = BM[..., 3:4]
    prev = BM[..., :3] * a + np.array([0.42, 0.44, 0.48]) * (1 - a)
    Image.fromarray(to8(prev), "RGB").save(TRIAL / "fur_cards_preview.png")
    info = dict(size=ATLAS, cells=CELLS, sprite_mm=SPRITE_MM, mm_per_texel=round(1 / px_mm, 4),
                fibre_width_mm=FIBRE_MM, fibre_width_texels=[round(w * px_mm, 1) for w in FIBRE_MM],
                alpha_shares={k: round(v, 3) for k, v in shares.items()}, seconds=round(time.time() - t0, 1))
    (TRIAL / "fur_cards_atlas.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print("OUT atlas", json.dumps(info))


if __name__ == "__main__" and "bpy" not in sys.modules and len(sys.argv) > 1 and sys.argv[1] == "atlas":
    atlas_main()
    sys.exit(0)


# ---- pass 2: pile strips (no tuft outline) ---------------------------------------------------------------------------
PILE_COLS, PILE_ROWS = 4, 2       # 8 strips, each a cell 256 wide x 512 tall in a 1024 atlas
PILE_W, PILE_H = 256, 512
PILE_L_MM = 28.0                  # mm a cell's height stands for (a median outside fin); the width then stands for 14 mm
PILE_FIBRE_MM = (0.40, 0.70)


def draw_pile_atlas(seed=23):
    """8 strips of pile, each filled edge to edge with fine near-parallel fibres from the root (v = 0, the cell's bottom)
    to a ragged tip: lengths uneven, the last third thinning to wisps, the root third nearly solid, slightly wavy; the
    strip's left and right edges wrap into each other (each fibre is drawn at x, x - W and x + W), so neighbouring fins
    merge into one pile with no margin. White, a touch darker only deep at the roots. Fill under clear texels = fibre
    colour. Returns BM (RGBA), NM (OpenGL tangent: +y = +v), R, alpha shares, px per mm."""
    import numpy as np
    rng = np.random.default_rng(seed)
    S = PILE_W * PILE_COLS
    px_mm = PILE_H / PILE_L_MM
    A = np.zeros((S, S), np.float32)
    RGB = np.zeros((S, S), np.float32)
    NX = np.zeros((S, S), np.float32)
    NY = np.zeros((S, S), np.float32)
    for cell in range(PILE_COLS * PILE_ROWS):
        cx0, cy0 = (cell % PILE_COLS) * PILE_W, (cell // PILE_COLS) * PILE_H
        nfib = int(rng.integers(150, 190))
        lean = math.radians(rng.normal(0, 3))
        for f in range(nfib):
            x0 = rng.random()                                    # across the strip, 0..1 (wraps)
            y0 = 0.04 * rng.random()
            r = rng.random()
            if r < 0.40:                                         # under-pile: short, solid at the root
                length = rng.uniform(0.25, 0.5)
            elif r < 0.75:
                length = rng.uniform(0.55, 0.92)
            else:                                                # the long ones make the ragged tip edge
                length = rng.uniform(0.85, 0.99)
            wisp = rng.random() < 0.30
            th0 = lean + rng.normal(0, math.radians(8))          # fibres cross a little: fluff, not grass
            amp, lam, ph = math.radians(rng.uniform(6, 14)), rng.uniform(0.16, 0.32), rng.uniform(0, 2 * math.pi)
            k = rng.normal(0, 0.5)
            w0 = (0.34 if wisp else rng.uniform(*PILE_FIBRE_MM)) * px_mm / 2
            peak = 0.6 if wisp else 0.95
            bright = rng.uniform(0.96, 1.0)
            n = 24
            s = np.linspace(0, 1, n + 1)
            th = th0 + k * s + amp * np.sin(2 * math.pi * s * length / lam + ph)
            ds = length / n
            xs = x0 + np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * ds)]) * (PILE_H / PILE_W)
            ys = y0 + np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * ds)])
            for shift in (-1.0, 0.0, 1.0):
                X = cx0 + (xs + shift) * PILE_W
                Y = cy0 + (PILE_H - 1) - ys * PILE_H
                pad = w0 + 3
                lo_x, hi_x = int(max(cx0, math.floor(X.min() - pad))), int(min(cx0 + PILE_W - 1, math.ceil(X.max() + pad)))
                lo_y, hi_y = int(max(cy0, math.floor(Y.min() - pad))), int(min(cy0 + PILE_H - 1, math.ceil(Y.max() + pad)))
                if lo_x > hi_x or lo_y > hi_y:
                    continue
                yy, xx = np.mgrid[lo_y:hi_y + 1, lo_x:hi_x + 1].astype(np.float32)
                fc = np.zeros(xx.shape, np.float32)
                fb = np.zeros(xx.shape, np.float32)
                fnx = np.zeros(xx.shape, np.float32)
                fny = np.zeros(xx.shape, np.float32)
                for i in range(n):
                    t0_, t1_ = s[i], s[i + 1]
                    hw = w0 * (1 - 0.75 * t0_) ** 0.7
                    xa, ya, xb, yb = X[i], Y[i], X[i + 1], Y[i + 1]
                    m = (np.abs(xx + 0.5 - 0.5 * (xa + xb)) < abs(xb - xa) / 2 + hw + 2) & \
                        (np.abs(yy + 0.5 - 0.5 * (ya + yb)) < abs(yb - ya) / 2 + hw + 2)
                    if not m.any():
                        continue
                    dx, dy = xb - xa, yb - ya
                    L2 = dx * dx + dy * dy + 1e-9
                    u = np.clip(((xx[m] + 0.5 - xa) * dx + (yy[m] + 0.5 - ya) * dy) / L2, 0, 1)
                    px_, py_ = xa + u * dx - (xx[m] + 0.5), ya + u * dy - (yy[m] + 0.5)
                    d = np.sqrt(px_ * px_ + py_ * py_)
                    tt = t0_ + u * (t1_ - t0_)
                    a_tip = np.clip((1 - tt) / 0.35, 0, 1)          # thins over the last third
                    a_tip = a_tip * a_tip * (3 - 2 * a_tip)
                    cov = np.clip((hw + 0.6 - d) / 1.2, 0, 1) * a_tip * peak
                    better = cov > fc[m]
                    if not better.any():
                        continue
                    Lr = math.sqrt(L2)
                    perp = (-dy / Lr, dx / Lr)
                    sgn = np.clip((-(px_) * perp[0] - (py_) * perp[1]) / max(hw, 0.5), -1, 1) * 0.7
                    hgt = (ys[0] + tt * length)                     # height in the strip, 0..1
                    b = bright * (0.92 + 0.08 * np.clip(hgt / 0.3, 0, 1) ** 0.8)   # darker only deep at the roots
                    idx = np.flatnonzero(m.ravel())[better]
                    fc.ravel()[idx] = cov[better]
                    fb.ravel()[idx] = b[better]
                    fnx.ravel()[idx] = (sgn * perp[0])[better]
                    fny.ravel()[idx] = (-sgn * perp[1])[better]
                sl_ = (slice(lo_y, hi_y + 1), slice(lo_x, hi_x + 1))
                RGB[sl_] = RGB[sl_] * (1 - fc) + fb * fc
                NX[sl_] = NX[sl_] * (1 - fc) + fnx * fc
                NY[sl_] = NY[sl_] * (1 - fc) + fny * fc
                A[sl_] = A[sl_] + fc * (1 - A[sl_])
    # the strip's top corners fade (the outer quarter of each side, over the top half), with a wavy line: a fin seen
    # side-on ends in a ragged crown, not a straight-sided blade; the lower half stays edge to edge so fins merge
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    ux = (xx % PILE_W + 0.5) / PILE_W
    hv = 1 - ((yy % PILE_H) + 0.5) / PILE_H
    wob = 0.04 * np.sin(hv * 37 + (xx // PILE_W) * 1.7) + 0.03 * np.sin(hv * 71 + (yy // PILE_H) * 2.3)
    sfade = np.clip((hv - 0.45) / 0.55, 0, 1)
    edge = np.clip((0.5 - np.abs(ux - 0.5) + wob) / np.maximum(0.25 * sfade, 1e-3), 0, 1)
    A = A * np.where(sfade > 0, edge, 1.0)
    col = np.where(A > 1e-3, RGB / np.maximum(A, 1e-3), 0)
    fill = _spread(col, A > 0.02, iters=60)
    col = np.clip(np.where(A > 0.02, col, fill), 0, 1)
    BM = np.zeros((S, S, 4), np.float32)
    BM[..., :3] = col[..., None] * np.array([1.0, 0.995, 0.985], np.float32)
    BM[..., 3] = np.clip(A, 0, 1)
    nz = np.sqrt(np.clip(1 - NX ** 2 - NY ** 2, 0, 1))
    NM = np.stack([NX * 0.5 + 0.5, NY * 0.5 + 0.5, nz * 0.5 + 0.5], -1)
    NM[A < 0.02] = (0.5, 0.5, 1.0)
    R = np.full((S, S), 0.95, np.float32)
    a8 = np.round(BM[..., 3] * 255).astype(np.uint8)
    shares = dict(clear=float((a8 == 0).mean()), graded=float(((a8 > 0) & (a8 < 255)).mean()), solid=float((a8 == 255).mean()),
                  cut_0_5_opaque=float((a8 >= 128).mean()))
    # by height in the strip: thirds (bottom = root)
    thirds = {}
    for k_, name in enumerate(("root_third", "middle_third", "tip_third")):
        rows = np.concatenate([np.arange(cy0 + PILE_H - (k_ + 1) * PILE_H // 3, cy0 + PILE_H - k_ * PILE_H // 3)
                               for cy0 in (0, PILE_H)])
        thirds[name] = round(float((a8[rows] >= 128).mean()), 3)
    shares["cut_0_5_opaque_by_third"] = thirds
    return BM, NM, R, shares, px_mm


def pile_main():
    import numpy as np
    from PIL import Image
    TRIAL.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    BM, NM, R, shares, px_mm = draw_pile_atlas()
    to8 = lambda a: np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(to8(BM), "RGBA").save(TRIAL / "fur_pile_BM.png")
    Image.fromarray(to8(NM), "RGB").save(TRIAL / "fur_pile_NM.png")
    Image.fromarray(to8(R), "L").save(TRIAL / "fur_pile_R.png")
    a = BM[..., 3:4]
    prev = BM[..., :3] * a + np.array([0.42, 0.44, 0.48]) * (1 - a)
    Image.fromarray(to8(prev), "RGB").save(TRIAL / "fur_pile_preview.png")
    info = dict(size=PILE_W * PILE_COLS, cells=[PILE_COLS, PILE_ROWS], cell_px=[PILE_W, PILE_H], strip_length_mm=PILE_L_MM,
                mm_per_texel=round(1 / px_mm, 4), fibre_width_mm=PILE_FIBRE_MM,
                fibre_width_texels=[round(w * px_mm, 1) for w in PILE_FIBRE_MM],
                alpha_shares={k: (round(v, 3) if isinstance(v, float) else v) for k, v in shares.items()},
                seconds=round(time.time() - t0, 1))
    (TRIAL / "fur_pile_atlas.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print("OUT pile atlas", json.dumps(info))


if __name__ == "__main__" and "bpy" not in sys.modules and len(sys.argv) > 1 and sys.argv[1] == "pile":
    pile_main()
    sys.exit(0)


# ======================================================================================================================
# Blender: the cards
# ======================================================================================================================
MM = 0.001
TAG_ROLL, TAG_BACKING, TAG_SHELLS = 90, 97, (93, 94)
TAG_POM, TAG_POM_SHELLS = 92, (95, 96)
TAG_CARD_CUFF, TAG_CARD_POM = 98, 99
CARDS = "HO_BootFurCards"
HARD_NAMES = ("HO_BootUpper", "HO_BootSole", "HO_BootCord", "HO_BootMascot", "HO_BootFur", "HO_PomPoms")
DEFAULTS = dict(
    spacing=12.0,                 # mm between cuff card roots (Poisson disc) on the roll's open face
    length=(18.0, 30.0),          # mm, root to tip, before shortening to fit
    aspect=(1.0, 1.45),           # width / length (Larian's 4-triangle cards: about 1.1)
    elev=(12.0, 28.0),            # degrees off the surface, the cuff
    elev_parting=(28.0, 48.0),    # at the parting (the roll's outer waist): fluffed out
    turn=28.0,                    # degrees: the smooth field's sway of the flow
    jitter=14.0,                  # degrees, per card
    curved=0.12,                  # share of cards cut from Larian's 24-triangle bent cards (8 triangles here)
    deep_density=0.35,            # root density deep in the mouth (more than 22 mm under its rim), against 1
    pom_core=17.5,                # mm, the pom-pom core's radius (was 22)
    pom_raise=7.5,                # mm the core's centre moves up, so the cord's tail still ends inside it
    pom_cards=80,                 # cards per pom-pom
    pom_length=(11.0, 17.0),
    pom_aspect=(0.90, 1.30),
    pom_elev=(14.0, 38.0),
    max_standoff=30.0,
    root_width=0.45,              # the root edge drawn in to this share of the card's width: a tuft's foot, the sprite fans out
    root_lift=0.2,                # mm the root edge stands off the surface
    root_zone=2.0,                # mm: a card crossing another within this of the surface crosses its root
    seed=7,
)


def card_faces(rows):
    """Triangles of a card grid of `rows` rows x 3 columns, wound so the normal is the card's +Z."""
    f = []
    for r_ in range(rows - 1):
        for c_ in range(2):
            a_, b_, c2, d_ = r_ * 3 + c_, r_ * 3 + c_ + 1, (r_ + 1) * 3 + c_ + 1, (r_ + 1) * 3 + c_
            f += [(a_, b_, c2), (a_, c2, d_)]
    return f


def larian_library(bpy, np, ml, Vector, BVHTree):
    """Larian's Barbarian_A boot fur cards (the local extract), each as its own shape in its own frame: across the root
    edge (x, by its width), up the card (y, by its length) and off it (z, by its length; the side the boot's surface
    is on below). 4-triangle cards are 3 columns x 2 rows (folded down the middle); the 24-triangle bent cards are
    3 x 7, cut here to their root, middle and tip rows (8 triangles). UVs normalised to the card's sprite: u across,
    v 0 at the root, 1 at the tip."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(LARIAN_GLB))
    new = [o for o in bpy.data.objects if o not in before]
    lfur = next(o for o in new if o.name.startswith(LARIAN_FUR))
    lbase = next(o for o in new if o.name.startswith(LARIAN_BASE) and o.type == "MESH")
    bv, bf = ml.world_mesh(lbase, True)
    btree = BVHTree.FromPolygons(bv, bf, all_triangles=True)
    me = lfur.data
    me.calc_loop_triangles()
    M = lfur.matrix_world
    P = np.array([tuple(M @ v.co) for v in me.vertices])
    uvl = me.uv_layers[0].data
    corner_uv = {}
    for lt in me.loop_triangles:
        for vi, li in zip(lt.vertices, lt.loops):
            corner_uv[vi] = tuple(uvl[li].uv)
    key = np.round(P / 1e-5).astype(np.int64)
    wid = {}
    w = np.array([wid.setdefault(tuple(k), len(wid)) for k in key])
    par = list(range(len(wid)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    tris = [tuple(lt.vertices) for lt in me.loop_triangles]
    for t in tris:
        for a_, b_ in ((t[0], t[1]), (t[1], t[2])):
            x, y = find(w[a_]), find(w[b_])
            if x != y:
                par[x] = y
    comp = {}
    for t in tris:
        comp.setdefault(find(w[t[0]]), set()).update(t)
    library, st = [], dict(cards=len(comp), w=[], l=[], elev=[])
    for vs in comp.values():
        vs = sorted(vs)
        U = np.array([corner_uv[v] for v in vs])
        X = P[vs]
        us, vv = np.unique(np.round(U[:, 0], 3)), np.unique(np.round(U[:, 1], 3))
        if len(us) != 3 or len(vv) not in (2, 7):
            continue
        grid = np.zeros((len(vv), 3, 3))
        guv = np.zeros((len(vv), 3, 2))
        for p_, u_ in zip(X, U):
            grid[int(np.argmin(np.abs(vv - u_[1]))), int(np.argmin(np.abs(us - u_[0])))] = p_
            guv[int(np.argmin(np.abs(vv - u_[1]))), int(np.argmin(np.abs(us - u_[0])))] = u_
        sd = np.array([[btree.find_nearest(Vector(grid[r_, c_]))[3] for c_ in range(3)] for r_ in range(len(vv))])
        if sd[-1].mean() < sd[0].mean():                 # root row first
            grid, guv = grid[::-1], guv[::-1]
        if len(vv) == 7:
            grid, guv = grid[[0, 3, 6]], guv[[0, 3, 6]]
        o = grid[0, 1]
        Wv = grid[0, 2] - grid[0, 0]
        W = np.linalg.norm(Wv)
        D = grid[-1, 1] - o
        L = np.linalg.norm(D)
        if W < 0.005 or L < 0.010:
            continue
        Xh = Wv / W
        Yh = D - (D @ Xh) * Xh
        Yh /= np.linalg.norm(Yh)
        bn = np.array(btree.find_nearest(Vector(o))[1])
        if np.cross(Xh, Yh) @ bn < 0:                     # turn it so its +z is away from the boot it grew on
            Xh = -Xh
            grid, guv = grid[:, ::-1], guv[:, ::-1]
            o = grid[0, 1]
        Zh = np.cross(Xh, Yh)
        loc = np.stack([((grid - o) @ Xh) / W, ((grid - o) @ Yh) / L, ((grid - o) @ Zh) / L], -1)
        umin, umax = guv[..., 0].min(), guv[..., 0].max()
        uvn = np.stack([(guv[..., 0] - umin) / max(umax - umin, 1e-9), np.repeat(np.linspace(0, 1, len(grid))[:, None], 3, 1)], -1)
        library.append(dict(loc=loc, uv=uvn, rows=len(grid)))
        st["w"].append(W / MM)
        st["l"].append(L / MM)
        st["elev"].append(math.degrees(math.asin(max(-1.0, min(1.0, float((D / L) @ bn))))))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)
    return library, st


def blender_main():
    import bpy
    import bmesh
    import numpy as np
    from mathutils import Vector
    from mathutils import geometry as mg
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    sys.path.insert(0, str(ROOT / "tools"))
    import meshlib as ml
    import skinlib as sl
    import texlib as tl

    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "poses" in args:
        return poses_main()
    if "texture" in args:
        return texture_main()
    if "fins" in args:
        return fins_main(args)
    SAVE, STRICT = "--save" in args, "--strict" in args
    O = dict(DEFAULTS)
    for a in args:
        if "=" in a:
            k, v = a.split("=", 1)
            O[k] = tuple(float(x) for x in v.split(",")) if "," in v else float(v)
    rng = np.random.default_rng(int(O["seed"]))
    t0 = time.time()
    report = dict(options=dict(O), strict=STRICT)

    def log(*a):
        print("OUT", *a, flush=True)

    if not bpy.data.filepath.replace("\\", "/").endswith("workbench/hello-owlie-fur.blend"):
        raise RuntimeError("run this on the trial copy reference/game/workbench/hello-owlie-fur.blend only")

    library, lst = larian_library(bpy, np, ml, Vector, BVHTree)
    flat_lib = [c for c in library if c["rows"] == 2]
    bent_lib = [c for c in library if c["rows"] == 3]
    q = lambda a: [round(float(x), 1) for x in np.percentile(a, [10, 50, 90])]
    report["larian_library"] = dict(cards=lst["cards"], used=len(library), flat_4tri=len(flat_lib), bent_24tri_cut_to_8=len(bent_lib),
                                    width_mm_p10_50_90=q(lst["w"]), length_mm=q(lst["l"]), elevation_deg=q(lst["elev"]))
    log("larian library", report["larian_library"])

    # ---- the roll keeps its core and backing; the shells go ---------------------------------------------------------
    def drop_tags(obj, tags):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        lay = bm.faces.layers.int.get("HO_Region")
        gone = [f for f in bm.faces if f[lay] in tags]
        n = len(gone)
        bmesh.ops.delete(bm, geom=gone, context="FACES_ONLY")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
        return n
    fur = bpy.data.objects["HO_BootFur"]
    poms = bpy.data.objects["HO_PomPoms"]
    tag_of = lambda o: {a.value for a in o.data.attributes["HO_Region"].data}
    removed = {}
    if tag_of(fur) & set(TAG_SHELLS):
        removed["HO_BootFur: the two fibre shells, tags 93 and 94 (faces)"] = drop_tags(fur, TAG_SHELLS)
    if tag_of(poms) & set(TAG_POM_SHELLS):
        removed["HO_PomPoms: the two fibre shells, tags 95 and 96 (faces)"] = drop_tags(poms, TAG_POM_SHELLS)
    report["removed_faces"] = removed or "already removed (rerun)"
    # the pom-pom cores: smaller and raised (the same grid, so their UVs and weights stand)
    pv = np.array([tuple(v.co) for v in poms.data.vertices])
    Mp = np.array(poms.matrix_world)
    pw = pv @ Mp[:3, :3].T + Mp[:3, 3]
    centres, lab = [], np.zeros(len(pw), int)
    for k, sx in enumerate((1, -1)):
        s_ = (pw[:, 0] * sx) > 0
        ymid = pw[s_, 1].mean()
        for j, hi in enumerate((False, True)):
            sel = s_ & ((pw[:, 1] > ymid) == hi)
            lab[sel] = 2 * k + j
            centres.append(pw[sel].mean(0))
    radii = [float(np.linalg.norm(pw[lab == i] - centres[i], axis=1).mean()) for i in range(4)]
    if not all(abs(r - O["pom_core"] * MM) < 0.3 * MM for r in radii):
        was = round(float(np.mean(radii)) / MM, 1)
        new_c = [c + np.array([0, 0, O["pom_raise"] * MM]) for c in centres]
        for i in range(4):
            sel = lab == i
            pw[sel] = new_c[i] + (pw[sel] - centres[i]) * (O["pom_core"] * MM / radii[i])
        centres = new_c
        inv = np.linalg.inv(Mp)
        poms.data.vertices.foreach_set("co", (pw @ inv[:3, :3].T + inv[:3, 3]).ravel())
        poms.data.update()
    else:
        was = "already scaled (rerun)"
    report["pom_cores"] = dict(radius_mm=O["pom_core"], was_mm=was, raised_mm=O["pom_raise"],
                               centres_cm=[[round(float(x) * 100, 2) for x in c] for c in centres])
    cv, _ = ml.world_mesh(bpy.data.objects["HO_BootCord"], True)
    tail_in = []
    for c in centres:
        cc = Vector(c)
        near = [v for v in cv if (v - cc).length < 0.03 and v.z > cc.z]
        top = min(near, key=lambda v: (v - cc).length)       # the tail's end cap, inside the core
        tail_in.append(round((O["pom_core"] * MM - (top - cc).length) / MM, 1))
    report["pom_cores"]["tail_end_depth_inside_core_mm"] = tail_in

    # ---- obstacles and bases --------------------------------------------------------------------------------------
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    BV, BF = ml.world_mesh(body, True)
    BODY = BVHTree.FromPolygons(BV, BF, all_triangles=True)
    hard = {n: ml.world_mesh(bpy.data.objects[n], True) for n in HARD_NAMES}
    HARD = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in hard.items()}
    fv, ff = hard["HO_BootFur"]
    fur.data.calc_loop_triangles()
    ft_attr = fur.data.attributes["HO_Region"].data
    ftags = [ft_attr[lt.polygon_index].value for lt in fur.data.loop_triangles]
    ROLLBASE = HARD["HO_BootFur"]                       # roll + backing: what the cuff cards stand off
    POMBASE = HARD["HO_PomPoms"]

    vn = np.array([tuple(fur.matrix_world.to_3x3() @ v.normal) for v in fur.data.vertices])
    vn /= np.linalg.norm(vn, axis=1, keepdims=True)
    FV = np.array([tuple(v) for v in fv])
    RT = np.array([t for t, g in zip(ff, ftags) if g == TAG_ROLL and FV[list(t), 0].mean() > 0])
    area = np.linalg.norm(np.cross(FV[RT[:, 1]] - FV[RT[:, 0]], FV[RT[:, 2]] - FV[RT[:, 0]]), axis=1) / 2
    report["roll_open_face_cm2_per_boot"] = round(float(area.sum()) * 1e4, 1)
    up = bpy.data.objects["HO_BootUpper"]
    uv_, _ = ml.world_mesh(up, False)
    ut = up.data.attributes["HO_Region"].data
    top_pts = np.array([tuple(uv_[i]) for p_ in up.data.polygons if ut[p_.index].value == 81 for i in p_.vertices])
    top_pts = top_pts[top_pts[:, 0] > 0]
    AX = np.array([top_pts[:, 0].mean(), top_pts[:, 1].mean()])
    TOPZ = float(top_pts[:, 2].max())
    report["shaft_top"] = dict(axis_cm=[round(float(x) * 100, 2) for x in AX], top_z_cm=round(TOPZ * 100, 2))

    def sample_roll(n):
        tri = rng.choice(len(RT), n, p=area / area.sum())
        r1, r2 = rng.random(n), rng.random(n)
        s1 = np.sqrt(r1)
        bc = np.stack([1 - s1, s1 * (1 - r2), s1 * r2], 1)
        p = np.einsum("nk,nkj->nj", bc, FV[RT[tri]])
        nn = np.einsum("nk,nkj->nj", bc, vn[RT[tri]])
        return p, nn / np.linalg.norm(nn, axis=1, keepdims=True)

    def radial_of(p):
        r = np.zeros((len(p), 3))
        r[:, :2] = p[:, :2] - AX
        return r / np.linalg.norm(r, axis=1, keepdims=True)

    # ---- root points: a Poisson disc on the roll, thinner deep in the mouth --------------------------------------------
    cand, cn = sample_roll(60000)
    inside = (cn * radial_of(cand)).sum(1) < -0.3
    dens = np.where(inside & (cand[:, 2] < TOPZ - 22 * MM), O["deep_density"], 1.0)
    cell = O["spacing"] * MM
    grid, keep = {}, []
    for i in rng.permutation(len(cand)):
        if rng.random() > dens[i]:
            continue
        g = np.floor(cand[i] / cell).astype(int)
        near = [j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                for j in grid.get((g[0] + dx, g[1] + dy, g[2] + dz), ())]
        if any(np.linalg.norm(cand[j] - cand[i]) < cell for j in near):
            continue
        grid.setdefault(tuple(g), []).append(i)
        keep.append(i)
    roots, rnorm = cand[keep], cn[keep]
    log(f"{len(roots)} cuff roots ({O['spacing']} mm apart), {time.time() - t0:.0f} s")

    def nearest_on(tree, p):
        q_, n_, _, d_ = tree.find_nearest(Vector(p))
        return np.array(q_), np.array(n_), d_

    def card_points(shape, o, N, F, e_deg, L, W, base, flatten=False):
        """World points (rows x 3 x 3) of a library shape rooted at o: across F x N, leaning along F at e_deg off the
        surface; the root row snapped onto `base` and lifted root_lift (more where its edge would sag into it)."""
        e = math.radians(e_deg)
        Y = math.cos(e) * F + math.sin(e) * N
        X = np.cross(F, N)
        X /= np.linalg.norm(X)
        Z = np.cross(X, Y)
        loc = shape["loc"].copy()
        if flatten:                                         # laid along the roll: the fold opened out, wings up a little
            loc[..., 2] = np.abs(loc[..., 2]) * 0.3
        rw = O["root_width"]
        for r_ in range(len(loc)):                          # draw the root in: full width at the tip row
            loc[r_, :, 0] *= rw + (1 - rw) * r_ / (len(loc) - 1)
        pts = o + loc[..., 0:1] * W * X + loc[..., 1:2] * L * Y + loc[..., 2:3] * L * Z
        lift = O["root_lift"] * MM
        for c_ in range(3):
            q_, n_, _ = nearest_on(base, pts[0, c_])
            pts[0, c_] = q_ + n_ * lift
        for _ in range(3):                                     # the root edge's middles outside the base too
            worst = 0.0
            for a_, b_ in ((0, 1), (1, 2)):
                m_ = (pts[0, a_] + pts[0, b_]) / 2
                q_, n_, _ = nearest_on(base, m_)
                worst = min(worst, float((m_ - q_) @ n_) - 0.1 * MM)
            if worst >= 0:
                break
            for c_ in range(3):
                _, n_, _ = nearest_on(base, pts[0, c_])
                pts[0, c_] = pts[0, c_] + n_ * (-worst)
        return pts

    def blocked(pts, rows, base):
        V = [Vector(p) for p in pts.reshape(-1, 3)]
        F = card_faces(rows)
        if max(base.find_nearest(V[c_])[3] for c_ in range(3)) > 0.5 * MM:   # the root edge would sag into a tight curve
            return "root edge off the surface"
        if max(base.find_nearest(v)[3] for v in V) > O["max_standoff"] * MM:   # plush, not pelt: nothing past 30 mm
            return "taller than max_standoff"
        if min(v.x for v in V) < 1.5 * MM:                   # never past the mid line, where the other boot's cuff is
            return "mid line"
        t_ = BVHTree.FromPolygons(V, F, all_triangles=True)
        for n, tr in HARD.items():
            if t_.overlap(tr):
                return n
        if t_.overlap(BODY):
            return "body"
        Vm = [Vector((-v.x, v.y, v.z)) for v in V]           # the body is not symmetric: the right boot's twin too
        tm = BVHTree.FromPolygons(Vm, F, all_triangles=True)
        if tm.overlap(BODY):
            return "body (right)"
        for n, tr in HARD.items():
            if tm.overlap(tr):
                return n + " (right)"
        for vv in (V, Vm):                                   # nothing within 1 mm of the skin (the mouth's inner fold)
            for v in vv:
                q_, n_, _, _ = BODY.find_nearest(v, 0.004)
                if q_ is not None and (v - q_).dot(n_) < 1.0 * MM:
                    return "body (within 1 mm)"
        return None

    why, why_at = {}, {}
    # shorter and steeper first; then, where even that is blocked (the cuff's inner side, ~1 cm from the mid line and
    # the other boot's cuff), shorter cards laid almost flat along the roll: no bald patch where the cuffs nearly meet
    ladder = ((1.0, 0.0, False), (0.8, 0.0, False), (0.65, 10.0, False), (0.5, 20.0, False),
              (0.7, 6.0, True), (0.55, 4.0, True), (0.42, 3.0, True))

    def place(o, N, F, elev, L, W, base, shape, along=None):
        """along: the direction the roll runs (round the shaft), where it is nearly straight: the flat steps lay the
        card that way, so it follows the surface instead of the roll's tight section curve."""
        last = None
        for kL, de, flat in ladder:
            e_ = de if flat else min(elev + de, 85.0)
            F_ = F
            if flat and along is not None:
                F_ = along if F @ along >= 0 else -along
            pts = card_points(shape, o, N, F_, e_, L * kL, W * kL, base, flatten=flat)
            last = blocked(pts, shape["rows"], base)
            if last is None:
                return pts, kL
        why[last] = why.get(last, 0) + 1
        why_at.setdefault(last, []).append([round(float(x) * 100, 1) for x in o])
        return None, None

    def pick_shape():
        lib = bent_lib if (bent_lib and rng.random() < O["curved"]) else flat_lib
        return lib[int(rng.integers(len(lib)))]

    # flow: +S runs round the roll's section (outside up, over the top inward, down the inside); a parting at the outer
    # waist: above it the fibres go +S, below it -S (down the outside, in under the roll), each turned by a smooth field
    field = tl.vnoise((roots / (40 * MM)).astype(np.float64), int(O["seed"]) + 3)
    cards = []
    for i, (o, N) in enumerate(zip(roots, rnorm)):
        rad = np.array([o[0] - AX[0], o[1] - AX[1], 0.0])
        rad /= np.linalg.norm(rad)
        Aa = np.cross([0, 0, 1.0], rad)
        Aa -= (Aa @ N) * N
        Aa /= np.linalg.norm(Aa)
        S = np.cross(N, Aa)
        S /= np.linalg.norm(S)
        is_inside = (N @ rad) < -0.3
        lower = (not is_inside) and (N[2] < rng.uniform(-0.12, 0.12))
        F = -S if lower else S
        turn = math.radians(O["turn"] * field[i] + O["jitter"] * rng.uniform(-1, 1))
        F = F * math.cos(turn) + np.cross(N, F) * math.sin(turn)
        parting = (not is_inside) and abs(N[2]) < 0.35
        elev = rng.uniform(*(O["elev_parting"] if parting else O["elev"]))
        L = rng.uniform(*O["length"]) * MM
        W = L * rng.uniform(*O["aspect"])
        shape = pick_shape()
        pts, kL = place(o, N, F, elev, L, W, ROLLBASE, shape, along=Aa)
        if pts is not None:
            cards.append(dict(pts=pts, rows=shape["rows"], uv=shape["uv"], cell=int(rng.integers(CELLS * CELLS)), root=o,
                              normal=N, tag=TAG_CARD_CUFF, base="roll", L=L * kL, W=W * kL))
    n_cuff = len(cards)
    log(f"{n_cuff} cuff cards placed, left out {why}, {time.time() - t0:.0f} s")
    report["cuff_left_out_by"] = dict(why)
    report["cuff_left_out_at_cm"] = {k: v for k, v in why_at.items()}
    why.clear()

    # ---- pom-pom cards: radiating from the core, flowing down from the tail's entry at the top --------------------------
    rpom = O["pom_core"] * MM
    golden = math.pi * (3 - math.sqrt(5))
    n_pc = int(O["pom_cards"])
    for c in centres:
        if c[0] < 0:
            continue
        for k in range(n_pc):
            zz = 1 - 2 * (k + 0.5) / n_pc
            rr = math.sqrt(1 - zz * zz)
            ph = k * golden + rng.uniform(-0.15, 0.15)
            N = np.array([rr * math.cos(ph), rr * math.sin(ph), zz])
            o = c + N * rpom
            down = np.array([0, 0, -1.0]) + N * N[2]
            if np.linalg.norm(down) < 0.25:                   # near the poles: any way round
                down = np.cross(N, [1.0, 0, 0])
            F = down / np.linalg.norm(down)
            turn = math.radians(rng.uniform(-60, 60))
            F = F * math.cos(turn) + np.cross(N, F) * math.sin(turn)
            L = rng.uniform(*O["pom_length"]) * MM
            W = L * rng.uniform(*O["pom_aspect"])
            shape = pick_shape()
            pts, kL = place(o, N, F, rng.uniform(*O["pom_elev"]), L, W, POMBASE, shape)
            if pts is not None:
                cards.append(dict(pts=pts, rows=shape["rows"], uv=shape["uv"], cell=int(rng.integers(CELLS * CELLS)), root=o,
                                  normal=N, tag=TAG_CARD_POM, base="pom", L=L * kL, W=W * kL))
    log(f"{len(cards) - n_cuff} pom-pom cards placed (2 pom-poms), left out {why}")
    report["pom_left_out_by"] = dict(why)

    # ---- cards crossing another card at its root (or anywhere, --strict) are left out --------------------------------
    def all_tris(cs):
        V, F, own = [], [], []
        for k, c in enumerate(cs):
            b0 = len(V)
            V += [Vector(p) for p in c["pts"].reshape(-1, 3)]
            for f in card_faces(c["rows"]):
                F.append(tuple(b0 + x for x in f))
                own.append(k)
        return V, F, own

    def cross_points(V, a, b):
        pts = []
        for (x, y) in ((a, b), (b, a)):
            for e0, e1 in ((0, 1), (1, 2), (2, 0)):
                p0, p1 = V[y[e0]], V[y[e1]]
                d = p1 - p0
                ln = d.length
                if ln < 1e-9:
                    continue
                hit = mg.intersect_ray_tri(V[x[0]], V[x[1]], V[x[2]], d / ln, p0, False)
                if hit is not None and (hit - p0).length <= ln:
                    pts.append(hit)
        return pts

    base_of = {"roll": ROLLBASE, "pom": POMBASE}
    dropped = 0
    cc_log = []
    for rnd in range(8):
        V, F, own = all_tris(cards)
        tr = BVHTree.FromPolygons(V, F, all_triangles=True)
        bad, npairs, roots_hit = set(), 0, 0
        for i, j in tr.overlap(tr):
            ki, kj = own[i], own[j]
            if ki >= kj:
                continue
            npairs += 1
            if ki in bad or kj in bad:
                continue
            if STRICT:
                bad.add(kj)
                continue
            for p in cross_points(V, F[i], F[j]):
                d = min(base_of[cards[ki]["base"]].find_nearest(p)[3], base_of[cards[kj]["base"]].find_nearest(p)[3])
                if d < O["root_zone"] * MM:
                    roots_hit += 1
                    bad.add(kj)
                    break
        cc_log.append(dict(pairs=npairs, cards_left_out=len(bad)))
        log(f"round {rnd}: {npairs} crossing triangle pairs between cards; {len(bad)} cards left out")
        if not bad:
            break
        dropped += len(bad)
        cards = [c for k, c in enumerate(cards) if k not in bad]
    report["cards_crossing_cards"] = dict(rounds=cc_log, left_out=dropped, rule="strict: none may cross" if STRICT else
                                          f"no card crosses another within {O['root_zone']} mm of the surface; tips may cross")
    n_cuff = sum(c["tag"] == TAG_CARD_CUFF for c in cards)

    # ---- the object: the left boot's cards, then their mirror -------------------------------------------------------
    part = ml.Part()
    uvs, nrm, rootp, vtag = [], [], [], []
    Cpx = ATLAS // CELLS
    margin = 2
    for side in (1, -1):
        for c in cards:
            pts = c["pts"].reshape(-1, 3).copy()
            F = card_faces(c["rows"])
            if side < 0:
                pts[:, 0] *= -1
                F = [tuple(reversed(f)) for f in F]
            part.add([Vector(p) for p in pts], F, [c["tag"]] * len(F))
            cx0, cy0 = (c["cell"] % CELLS) * Cpx, (CELLS - 1 - c["cell"] // CELLS) * Cpx   # image row 0 is the top
            for (u, v) in c["uv"].reshape(-1, 2):
                uvs.append(((cx0 + margin + u * (Cpx - 2 * margin)) / ATLAS, (cy0 + margin + v * (Cpx - 2 * margin)) / ATLAS))
            mirror = np.array([side, 1, 1])
            nrm += [c["normal"] * mirror] * len(pts)
            rootp += [c["root"] * mirror] * len(pts)
            vtag += [c["tag"]] * len(pts)
    old = bpy.data.objects.get(CARDS)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    obj, ntris = ml.make_object(CARDS, part, "HO_Boots", "HO_BootFurCards", tag_attr="HO_Region", provisional_uv=False)
    me = obj.data
    uvl = me.uv_layers.new(name="UVMap")
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    uvl.data.foreach_set("uv", np.array(uvs, np.float32)[lv].ravel())
    me.normals_split_custom_set_from_vertices([tuple(n) for n in nrm])
    roll_src = sl.SkinSource(fur, keep=lambda t, c: True)
    pom_src = sl.SkinSource(poms)
    cache, weights = {}, []
    for r_, t_ in zip(rootp, vtag):
        key_ = (tuple(np.round(r_, 6)), t_)
        if key_ not in cache:
            cache[key_] = sl.finish((roll_src if t_ == TAG_CARD_CUFF else pom_src).weights_at(Vector(r_)))
        weights.append(cache[key_])
    sl.bind(obj, bpy.data.objects["Armature"], weights)
    log(f"{CARDS}: {len(cards)} cards a boot ({n_cuff} cuff, {len(cards) - n_cuff} pom-pom), {ntris} triangles (pair), {time.time() - t0:.0f} s")

    # ---- measurements ---------------------------------------------------------------------------------------------
    def stats(x, nd=1):
        x = np.asarray(x, float)
        return dict(zip(("min", "p10", "median", "p90", "max"), [round(float(v), nd) for v in np.percentile(x, [0, 10, 50, 90, 100])]))
    meas = {}
    for label, tag_ in (("cuff", TAG_CARD_CUFF), ("pom", TAG_CARD_POM)):
        cs = [c for c in cards if c["tag"] == tag_]
        base = base_of[cs[0]["base"]] if cs else ROLLBASE
        corner, tip, rootd, tilt, elev_ = [], [], [], [], []
        for c in cs:
            flat = c["pts"].reshape(-1, 3)
            d = np.array([base.find_nearest(Vector(p))[3] for p in flat]) / MM
            for f in card_faces(c["rows"]):
                corner += [d[x] for x in f]
                nn = np.cross(flat[f[1]] - flat[f[0]], flat[f[2]] - flat[f[0]])
                nn /= np.linalg.norm(nn) + 1e-12
                bn_ = np.array(base.find_nearest(Vector(flat[list(f)].mean(0)))[1])
                tilt.append(math.degrees(math.acos(min(1.0, abs(float(nn @ bn_))))))
            tip.append(d.max())
            rootd.append(d[:3].max())
            ax_ = c["pts"][-1, 1] - c["pts"][0, 1]
            elev_.append(math.degrees(math.asin(float(np.clip(ax_ / np.linalg.norm(ax_) @ c["normal"], -1, 1)))))
        meas[label] = dict(cards_per_boot=len(cs), length_mm=stats([c["L"] / MM for c in cs]), width_mm=stats([c["W"] / MM for c in cs]),
                           standoff_corners_mm=stats(corner), standoff_tips_mm=stats(tip), root_edge_off_surface_mm=stats(rootd, 2),
                           tilt_off_surface_deg=stats(tilt), axis_elevation_deg=stats(elev_))
    V, F, _ = all_tris([c for c in cards if c["tag"] == TAG_CARD_CUFF])
    ctree = BVHTree.FromPolygons(V, F, all_triangles=True)
    sp, sn = sample_roll(4000)
    layers = []
    for p, n in zip(sp, sn):
        d_ = Vector(n)
        o_ = Vector(p + n * 0.3 * MM)
        cnt = 0
        while cnt < 20:
            hit = ctree.ray_cast(o_, d_, 0.05)
            if hit[0] is None:
                break
            cnt += 1
            o_ = hit[0] + d_ * 1e-5
        layers.append(cnt)
    layers = np.array(layers)
    out_ = (sn * radial_of(sp)).sum(1) > -0.3
    meas["cuff"]["roll_layers_along_normal"] = dict(mean=round(float(layers.mean()), 2), share_none=round(float((layers == 0).mean()), 3),
                                                     share_1_or_more=round(float((layers >= 1).mean()), 3),
                                                     share_2_or_more=round(float((layers >= 2).mean()), 3),
                                                     share_2_or_more_outside_the_mouth=round(float((layers[out_] >= 2).mean()), 3))
    report["measured"] = meas
    names = list(HARD_NAMES) + [CARDS]
    wm = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
    own_, pairs_ = ml.crossings(wm, against=[CARDS])
    bt = BVHTree.FromPolygons(*wm[CARDS], all_triangles=True)
    report["crossings_at_rest"] = dict(cards_own_pairs=own_[CARDS], cards_vs={a: v for (a, b), v in pairs_.items() if b == CARDS},
                                       cards_vs_body=len(bt.overlap(BODY)))
    tris = {n: len(wm[n][1]) for n in ("HO_BootFur", "HO_PomPoms", CARDS)}
    report["triangles_pair"] = dict(tris, total=sum(tris.values()), before=9024 + 1780, larian_ruff_pair=6464)
    report["seconds"] = round(time.time() - t0, 1)
    REVIEW.mkdir(parents=True, exist_ok=True)
    (REVIEW / "fur-cards.json").write_text(json.dumps(report, indent=1, default=float) + "\n", encoding="utf-8")
    for k, v in report.items():
        log(f"{k}: {json.dumps(v, default=float)}")
    if SAVE:
        bpy.ops.wm.save_mainfile()
        log("saved", bpy.data.filepath)


# ======================================================================================================================
# pass 2: fins of pile standing out of the roll and the pom-pom cores
# ======================================================================================================================
FIN_DEFAULTS = dict(
    spacing=7.0,                  # mm between fin roots (Poisson disc) on the roll's open face
    length_out=(20.0, 35.0),      # mm, outside and over the top
    length_in=(8.0, 12.0),        # mm, inside the mouth and on the inner side, where the cuffs and the calf are close
    length_back=(20.0, 35.0),     # mm, the back of the cuff (12-20 was tried for the sprint fold: no gain, less fringe)
    back_y=0.55,                  # the back: roots whose direction from the shaft axis points backward (+y) past this
    inner_x=30.0,                 # mm: roots nearer the mid line than this count as the inner side
    aspect=(0.45, 0.60),          # width / length: the strip's own 1 : 2, so fibres keep their width in mm
    splay=40.0,                   # degrees: the fin's axis off the surface normal, uniform 0..splay, any way round
    deep_density=0.5,             # root density deep in the mouth (more than 22 mm under its rim), against 1
    pom_fins=150,                 # fins per pom-pom
    pom_length=(14.0, 19.0),
    pom_splay=25.0,
    max_standoff=38.0,
    root_width=0.40,              # root edge drawn in to this share of the width (the strip fans out a little)
    root_lift=0.2,
    seed=11,
)


def fins_main(args):
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import meshlib as ml
    import skinlib as sl
    if not bpy.data.filepath.replace("\\", "/").endswith("workbench/hello-owlie-fur.blend"):
        raise RuntimeError("run this on the trial copy reference/game/workbench/hello-owlie-fur.blend only")
    SAVE = "--save" in args
    O = dict(FIN_DEFAULTS)
    for a in args:
        if "=" in a:
            k, v = a.split("=", 1)
            O[k] = tuple(float(x) for x in v.split(",")) if "," in v else float(v)
    rng = np.random.default_rng(int(O["seed"]))
    t0 = time.time()
    report = dict(construction="pass 2: fins of pile (2 triangles each), standing out of the roll", options=dict(O))
    log = lambda *a: print("OUT", *a, flush=True)
    fur, poms = bpy.data.objects["HO_BootFur"], bpy.data.objects["HO_PomPoms"]
    tags_ = lambda o: {a.value for a in o.data.attributes["HO_Region"].data}
    if tags_(fur) & set(TAG_SHELLS) or tags_(poms) & set(TAG_POM_SHELLS):
        raise RuntimeError("run the pass 1 build first (it removes the shells and resizes the pom-pom cores)")

    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    BODY = BVHTree.FromPolygons(*ml.world_mesh(body, True), all_triangles=True)
    hard = {n: ml.world_mesh(bpy.data.objects[n], True) for n in HARD_NAMES}
    HARD = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in hard.items()}
    ROLLBASE, POMBASE = HARD["HO_BootFur"], HARD["HO_PomPoms"]
    fv, ff = hard["HO_BootFur"]
    fur.data.calc_loop_triangles()
    fa = fur.data.attributes["HO_Region"].data
    ftags = [fa[lt.polygon_index].value for lt in fur.data.loop_triangles]
    vn = np.array([tuple(fur.matrix_world.to_3x3() @ v.normal) for v in fur.data.vertices])
    vn /= np.linalg.norm(vn, axis=1, keepdims=True)
    FV = np.array([tuple(v) for v in fv])
    RT = np.array([t for t, g in zip(ff, ftags) if g == TAG_ROLL and FV[list(t), 0].mean() > 0])
    area = np.linalg.norm(np.cross(FV[RT[:, 1]] - FV[RT[:, 0]], FV[RT[:, 2]] - FV[RT[:, 0]]), axis=1) / 2
    up = bpy.data.objects["HO_BootUpper"]
    uv_, _ = ml.world_mesh(up, False)
    ut = up.data.attributes["HO_Region"].data
    top_pts = np.array([tuple(uv_[i]) for p_ in up.data.polygons if ut[p_.index].value == 81 for i in p_.vertices])
    top_pts = top_pts[top_pts[:, 0] > 0]
    AX = np.array([top_pts[:, 0].mean(), top_pts[:, 1].mean()])
    TOPZ = float(top_pts[:, 2].max())

    def radial(p):
        r = np.array([p[0] - AX[0], p[1] - AX[1], 0.0])
        return r / np.linalg.norm(r)

    # roots: Poisson disc on the roll's open face (left boot), thinner deep in the mouth
    tri = rng.choice(len(RT), 80000, p=area / area.sum())
    r1, r2 = rng.random(80000), rng.random(80000)
    s1 = np.sqrt(r1)
    bc = np.stack([1 - s1, s1 * (1 - r2), s1 * r2], 1)
    cand = np.einsum("nk,nkj->nj", bc, FV[RT[tri]])
    cn = np.einsum("nk,nkj->nj", bc, vn[RT[tri]])
    cn /= np.linalg.norm(cn, axis=1, keepdims=True)
    rad_c = np.stack([cand[:, 0] - AX[0], cand[:, 1] - AX[1], np.zeros(len(cand))], 1)
    rad_c /= np.linalg.norm(rad_c, axis=1, keepdims=True)
    inside_c = (cn * rad_c).sum(1) < -0.3
    dens = np.where(inside_c & (cand[:, 2] < TOPZ - 22 * MM), O["deep_density"], 1.0)
    cell = O["spacing"] * MM
    grid, keep = {}, []
    for i in rng.permutation(len(cand)):
        if rng.random() > dens[i]:
            continue
        g = np.floor(cand[i] / cell).astype(int)
        if any(np.linalg.norm(cand[j] - cand[i]) < cell for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
               for j in grid.get((g[0] + dx, g[1] + dy, g[2] + dz), ())):
            continue
        grid.setdefault(tuple(g), []).append(i)
        keep.append(i)
    roots, rnorm = cand[keep], cn[keep]
    log(f"{len(roots)} roots on the roll ({O['spacing']} mm apart)")

    def nearest(base, p):
        q_, n_, _, d_ = base.find_nearest(Vector(p))
        return np.array(q_), np.array(n_), d_

    def fin_points(o, Y, X, L, W, base):
        """4 points: root left, root right, tip left, tip right. Root snapped onto the base and lifted root_lift."""
        rw = O["root_width"]
        pts = np.array([o - X * W * rw / 2, o + X * W * rw / 2, o + Y * L - X * W / 2, o + Y * L + X * W / 2])
        lift = O["root_lift"] * MM
        for c_ in range(2):
            q_, n_, _ = nearest(base, pts[c_])
            pts[c_] = q_ + n_ * lift
        for _ in range(3):                                 # the root edge's middle outside the base too
            m_ = (pts[0] + pts[1]) / 2
            q_, n_, _ = nearest(base, m_)
            off = float((m_ - q_) @ n_) - 0.1 * MM
            if off >= 0:
                break
            pts[:2] += n_ * (-off)
        return pts

    FFACES = [(0, 1, 3), (0, 3, 2)]

    def blocked(pts, base):
        V = [Vector(p) for p in pts]
        if max(base.find_nearest(V[c_])[3] for c_ in range(2)) > 0.5 * MM:
            return "root edge off the surface"
        if max(base.find_nearest(v)[3] for v in V) > O["max_standoff"] * MM:
            return "taller than max_standoff"
        if min(v.x for v in V) < 1.5 * MM:
            return "mid line"
        t_ = BVHTree.FromPolygons(V, FFACES, all_triangles=True)
        for n, tr in HARD.items():
            if t_.overlap(tr):
                return n
        if t_.overlap(BODY):
            return "body"
        Vm = [Vector((-v.x, v.y, v.z)) for v in V]
        tm = BVHTree.FromPolygons(Vm, FFACES, all_triangles=True)
        if tm.overlap(BODY):
            return "body (right)"
        for n, tr in HARD.items():
            if tm.overlap(tr):
                return n + " (right)"
        for vv in (V, Vm):
            for v in vv:
                q_, n_, _, _ = BODY.find_nearest(v, 0.004)
                if q_ is not None and (v - q_).dot(n_) < 1.0 * MM:
                    return "body (within 1 mm)"
        return None

    def rot(v, axis, ang):
        axis = axis / np.linalg.norm(axis)
        return v * math.cos(ang) + np.cross(axis, v) * math.sin(ang) + axis * (axis @ v) * (1 - math.cos(ang))

    why, fins = {}, []
    ladder = ((1.0, None), (0.75, None), (0.55, None), (0.4, None), (0.6, 50.0), (0.4, 60.0))

    def place(o, N, Y, L, W, base, lean_dir, tag):
        last = None
        az = rng.uniform(0, math.pi)
        for kL, lean in ladder:
            Y_ = Y
            if lean is not None:                           # leaned over along the surface, away from what blocks it
                ax_ = np.cross(N, lean_dir)
                Y_ = rot(N, ax_, math.radians(lean))
            perp = np.cross(Y_, [0, 0, 1.0]) if abs(Y_[2]) < 0.9 else np.cross(Y_, [1.0, 0, 0])
            perp /= np.linalg.norm(perp)
            X = rot(perp, Y_, az)                          # the fin's plane: any azimuth round its axis
            pts = fin_points(o, Y_, X, L * kL, W * kL, base)
            last = blocked(pts, base)
            if last is None:
                fins.append(dict(pts=pts, root=o, normal=N, tag=tag, L=L * kL, W=W * kL, axis=Y_,
                                 cell=int(rng.integers(PILE_COLS * PILE_ROWS))))
                return True
        why[last] = why.get(last, 0) + 1
        return False

    zone_n = {"outside": 0, "inner side": 0, "mouth": 0}
    for o, N in zip(roots, rnorm):
        rd = radial(o)
        inside = (N @ rd) < -0.3
        inner = o[0] < O["inner_x"] * MM
        zone = "mouth" if inside else ("inner side" if inner else ("back" if rd[1] > O["back_y"] else "outside"))
        zone_n[zone] = zone_n.get(zone, 0) + 1
        L = rng.uniform(*{"outside": O["length_out"], "back": O["length_back"]}.get(zone, O["length_in"])) * MM
        W = L * rng.uniform(*O["aspect"])
        t_ = np.cross(N, rng.normal(size=3))
        t_ /= np.linalg.norm(t_)
        Y = rot(N, t_, math.radians(rng.uniform(0, O["splay"])))
        # leaning (when blocked): down the outside, into the mouth inside
        lean_dir = np.array([0, 0, -1.0]) - N * (-N[2])
        if np.linalg.norm(lean_dir) < 0.2:
            lean_dir = rd.copy()
        lean_dir /= np.linalg.norm(lean_dir)
        place(o, N, Y, L, W, ROLLBASE, lean_dir, TAG_CARD_CUFF)
    n_cuff = len(fins)
    report["cuff_roots_by_zone"] = zone_n
    report["cuff_left_out_by"] = dict(why)
    log(f"{n_cuff} cuff fins, left out {why}, {time.time() - t0:.0f} s")
    why.clear()

    # pom-pom cores: fins radiating all round (a Fibonacci sphere of roots)
    pv = np.array([tuple(poms.matrix_world @ v.co) for v in poms.data.vertices])
    left = pv[pv[:, 0] > 0]
    ymid = left[:, 1].mean()
    centres = [left[left[:, 1] <= ymid].mean(0), left[left[:, 1] > ymid].mean(0)]
    rpom = float(np.mean([np.linalg.norm(left[left[:, 1] <= ymid] - centres[0], axis=1).mean(),
                          np.linalg.norm(left[left[:, 1] > ymid] - centres[1], axis=1).mean()]))
    golden = math.pi * (3 - math.sqrt(5))
    npf = int(O["pom_fins"])
    for c in centres:
        for k in range(npf):
            zz = 1 - 2 * (k + 0.5) / npf
            rr = math.sqrt(1 - zz * zz)
            ph = k * golden
            N = np.array([rr * math.cos(ph), rr * math.sin(ph), zz])
            q_, n_, _ = nearest(POMBASE, c + N * rpom)
            o = q_
            t_ = np.cross(N, rng.normal(size=3))
            t_ /= np.linalg.norm(t_)
            Y = rot(N, t_, math.radians(rng.uniform(0, O["pom_splay"])))
            L = rng.uniform(*O["pom_length"]) * MM
            W = L * rng.uniform(*O["aspect"])
            lean_dir = np.cross(N, np.cross([0, 0, -1.0], N))
            if np.linalg.norm(lean_dir) < 0.2:
                lean_dir = np.cross(N, [1.0, 0, 0])
            lean_dir /= np.linalg.norm(lean_dir)
            place(o, N, Y, L, W, POMBASE, lean_dir, TAG_CARD_POM)
    report["pom_left_out_by"] = dict(why)
    report["pom_core_radius_mm"] = round(rpom / MM, 1)
    log(f"{len(fins) - n_cuff} pom-pom fins (2 pom-poms), left out {why}")

    # the object: left boot, then its mirror
    part = ml.Part()
    uvs, nrm, rootp, vtag = [], [], [], []
    S = PILE_W * PILE_COLS
    for side in (1, -1):
        for f in fins:
            pts = f["pts"].copy()
            F = FFACES
            if side < 0:
                pts[:, 0] *= -1
                F = [tuple(reversed(x)) for x in FFACES]
            part.add([Vector(p) for p in pts], F, [f["tag"]] * 2)
            col, row = f["cell"] % PILE_COLS, f["cell"] // PILE_COLS
            u0 = (col * PILE_W + 1) / S
            u1 = ((col + 1) * PILE_W - 1) / S
            v0 = (S - (row + 1) * PILE_H + 1) / S
            v1 = (S - row * PILE_H - 1) / S
            rw = O["root_width"]
            um = (u0 + u1) / 2
            for (u, v) in ((um - (um - u0) * rw, v0), (um + (u1 - um) * rw, v0), (u0, v1), (u1, v1)):
                uvs.append((u, v))
            m_ = np.array([side, 1, 1])
            nrm += [f["normal"] * m_] * 4
            rootp += [f["root"] * m_] * 4
            vtag += [f["tag"]] * 4
    old = bpy.data.objects.get(CARDS)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    obj, ntris = ml.make_object(CARDS, part, "HO_Boots", "HO_BootFurCards", tag_attr="HO_Region", provisional_uv=False)
    me = obj.data
    uvl = me.uv_layers.new(name="UVMap")
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    uvl.data.foreach_set("uv", np.array(uvs, np.float32)[lv].ravel())
    me.normals_split_custom_set_from_vertices([tuple(n) for n in nrm])
    roll_src, pom_src = sl.SkinSource(fur, keep=lambda t, c: True), sl.SkinSource(poms)
    cache, weights = {}, []
    for r_, t_ in zip(rootp, vtag):
        key_ = (tuple(np.round(r_, 6)), t_)
        if key_ not in cache:
            cache[key_] = sl.finish((roll_src if t_ == TAG_CARD_CUFF else pom_src).weights_at(Vector(r_)))
        weights.append(cache[key_])
    sl.bind(obj, bpy.data.objects["Armature"], weights)
    log(f"{CARDS}: {len(fins)} fins a boot ({n_cuff} cuff, {len(fins) - n_cuff} pom-pom), {ntris} triangles (pair)")

    def stats(x, nd=1):
        x = np.asarray(x, float)
        return dict(zip(("min", "p10", "median", "p90", "max"), [round(float(v), nd) for v in np.percentile(x, [0, 10, 50, 90, 100])]))
    meas = {}
    for label, tag_, base in (("cuff", TAG_CARD_CUFF, ROLLBASE), ("pom", TAG_CARD_POM, POMBASE)):
        fs = [f for f in fins if f["tag"] == tag_]
        tip, rootd, elev = [], [], []
        for f in fs:
            d = np.array([base.find_nearest(Vector(p))[3] for p in f["pts"]]) / MM
            tip.append(d.max())
            rootd.append(d[:2].max())
            elev.append(90 - math.degrees(math.acos(float(np.clip(f["axis"] @ f["normal"], -1, 1)))))
        meas[label] = dict(fins_per_boot=len(fs), length_mm=stats([f["L"] / MM for f in fs]),
                           width_mm=stats([f["W"] / MM for f in fs]), standoff_tips_mm=stats(tip),
                           root_edge_off_surface_mm=stats(rootd, 2), axis_off_surface_deg=stats(elev))
    if any(f["tag"] == TAG_CARD_CUFF for f in fins):
        outside = [f for f in fins if f["tag"] == TAG_CARD_CUFF and (f["normal"] @ radial(f["root"])) >= -0.3 and f["root"][0] >= O["inner_x"] * MM]
        meas["cuff"]["standoff_tips_outside_mm"] = stats([max(ROLLBASE.find_nearest(Vector(p))[3] for p in f["pts"]) / MM for f in outside])
    report["measured"] = meas
    names = list(HARD_NAMES) + [CARDS]
    wm = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
    own_, pairs_ = ml.crossings(wm, against=[CARDS])
    bt = BVHTree.FromPolygons(*wm[CARDS], all_triangles=True)
    report["crossings_at_rest"] = dict(fins_crossing_fins_pairs=own_[CARDS], fins_vs={a: v for (a, b), v in pairs_.items() if b == CARDS},
                                       fins_vs_body=len(bt.overlap(BODY)))
    tris = {n: len(wm[n][1]) for n in ("HO_BootFur", "HO_PomPoms", CARDS)}
    report["triangles_pair"] = dict(tris, total=sum(tris.values()), before=9024 + 1780, larian_ruff_pair=6464)
    report["seconds"] = round(time.time() - t0, 1)
    REVIEW.mkdir(parents=True, exist_ok=True)
    (REVIEW / "fur-cards.json").write_text(json.dumps(report, indent=1, default=float) + "\n", encoding="utf-8")
    for k, v in report.items():
        log(f"{k}: {json.dumps(v, default=float)}")
    if SAVE:
        bpy.ops.wm.save_mainfile()
        log("saved", bpy.data.filepath)


# ---- the roll's under-fur, a trial texture --------------------------------------------------------------------------
UNDER = dict(across=1.5, along=2.4, length=(4.0, 7.0), width=(0.7, 1.1), bend=0.8, rise=0.05, dome=0.2, turn=25.0,
             clump=7.0, jitter=10.0)                       # texlib.fur_tufts, mm: a dense short plush under the cards


def texture_main():
    """A trial copy of the boots' BM with the roll's and the pom-pom cores' texels repainted as dense short under-fur
    (short tufts flowing as the cards do, darker hollows, 5-10 mm clumps of tone), and a height map of it for the
    renders' bump. Both written to reference/game/hello-owlie/fur-trial/; art/ is read, never written."""
    import bpy
    import numpy as np
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import texlib as tl
    import meshlib as ml
    t0 = time.time()
    S = 4096
    src = bpy.data.images.load(str(ROOT / "projects/hello-owlie-boots/art/textures/BM.png"), check_existing=False)
    if tuple(src.size) != (S, S):
        raise RuntimeError(f"BM is {tuple(src.size)}")
    px = np.empty(S * S * 4, np.float32)
    src.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    fur, poms = bpy.data.objects["HO_BootFur"], bpy.data.objects["HO_PomPoms"]
    ms = []
    for obj, tag in ((fur, TAG_ROLL), (poms, TAG_POM)):
        m = tl.mesh_arrays(obj, face_attrs={"tag": "HO_Region"})
        m["laid"] = np.flatnonzero(m["tag"] == tag)
        ms.append(m)
    bk = tl.bake_texels(ms, S)
    idx, piece, P = bk["idx"], bk["piece"], bk["P"]
    height = np.zeros(S * S, np.float32)
    out = px.copy()
    # the roll: round the boot (u) and round the roll's section (v), mm
    up = bpy.data.objects["HO_BootUpper"]
    uv_, _ = ml.world_mesh(up, False)
    ut = up.data.attributes["HO_Region"].data
    top = np.array([tuple(uv_[i]) for p_ in up.data.polygons if ut[p_.index].value == 81 for i in p_.vertices])
    top = top[top[:, 0] > 0]
    AX = top[:, :2].mean(0)
    Z0 = float(top[:, 2].max())
    th_t = np.arctan2(top[:, 1] - AX[1], top[:, 0] - AX[0])
    o_ = np.argsort(th_t)
    th_s, rho_s = th_t[o_], np.hypot(top[o_, 0] - AX[0], top[o_, 1] - AX[1])
    R0, RSEC = 80.0, 22.0
    sel = piece == 0
    Q = P[sel].copy()
    Q[:, 0] = np.abs(Q[:, 0])
    th = np.arctan2(Q[:, 1] - AX[1], Q[:, 0] - AX[0])
    rho = np.hypot(Q[:, 0] - AX[0], Q[:, 1] - AX[1])
    rho0 = np.interp(th, np.concatenate([th_s - 2 * np.pi, th_s, th_s + 2 * np.pi]), np.tile(rho_s, 3)) + 0.012
    psi = np.arctan2(Q[:, 2] - Z0, rho - rho0)
    u_mm, v_mm = th * R0, psi * RSEC
    Pmm = Q * 1000.0
    part = tl.fbm(Pmm, 9.0, 2, seed=21) * 0.25 - 0.12            # the parting at the outer waist, wavering
    upper = psi > part
    a = np.where(upper, v_mm, -v_mm)
    h, vv, cov, stk = tl.fur_tufts(u_mm, a, 2 * math.pi * R0, seed=5, **UNDER)
    h2, _, cov2, stk2 = tl.fur_tufts(u_mm + 0.7, a + 1.1, 2 * math.pi * R0, seed=9, **UNDER)   # a second, offset layer: no bare base
    hh = np.maximum(h, h2)
    clump = tl.fbm(Pmm, 7.0, 3, seed=31)
    _paint(np, px, out, height, idx[sel], hh, np.where(h >= h2, stk, stk2), clump)
    # the pom-pom cores: round each ball (u) and down from its top (a)
    sel = piece == 1
    Q = P[sel]
    cs = []
    for sx in (1, -1):
        s_ = (Q[:, 0] * sx) > 0
        ym = Q[s_, 1].mean()
        for hi in (False, True):
            ss = s_ & ((Q[:, 1] > ym) == hi)
            cs.append((ss, Q[ss].mean(0)))
    for ss, c in cs:
        d = Q[ss] - c
        r = np.linalg.norm(d, axis=1).mean() * 1000
        lon = np.arctan2(d[:, 1], d[:, 0])
        lat = np.arcsin(np.clip(d[:, 2] / np.linalg.norm(d, axis=1), -1, 1))
        h, _, _, stk = tl.fur_tufts(lon * r, -lat * r, 2 * math.pi * r, seed=13, **UNDER)
        h2, _, _, stk2 = tl.fur_tufts(lon * r + 0.7, -lat * r + 1.1, 2 * math.pi * r, seed=17, **UNDER)
        ii = idx[sel][ss]
        _paint(np, px, out, height, ii, np.maximum(h, h2), np.where(h >= h2, stk, stk2), tl.fbm(Q[ss] * 1000, 7.0, 3, seed=33))
    # spill the repainted texels a few texels into the gutters round their islands (no other island's texels), so
    # filtering at an island's edge doesn't pick up the old colour or a height step
    allm = []
    for n in ("HO_BootUpper", "HO_BootSole", "HO_BootCord", "HO_BootMascot", "HO_BootFur", "HO_PomPoms"):
        allm.append(tl.mesh_arrays(bpy.data.objects[n]))
    covered = np.zeros(S * S, bool)
    covered[tl.bake_texels(allm, S)["idx"]] = True
    have = np.zeros(S * S, bool)
    have[idx] = True
    have2 = have.reshape(S, S)
    free = ~covered.reshape(S, S)
    col = out.reshape(S, S, 4)
    hgt = height.reshape(S, S)
    for _ in range(4):
        acc = np.zeros((S, S, 4), np.float32)
        hacc = np.zeros((S, S), np.float32)
        cnt = np.zeros((S, S), np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            hv = np.roll(np.roll(have2, dy, 0), dx, 1)
            acc += np.roll(np.roll(col, dy, 0), dx, 1) * hv[..., None]
            hacc += np.roll(np.roll(hgt, dy, 0), dx, 1) * hv
            cnt += hv
        grow = free & ~have2 & (cnt > 0)
        col[grow] = acc[grow] / cnt[grow][:, None]
        hgt[grow] = hacc[grow] / cnt[grow]
        have2 = have2 | grow
    out = col.reshape(-1, 4)
    height = hgt.reshape(-1)
    TRIAL.mkdir(parents=True, exist_ok=True)
    for name, arr in (("boots_BM_trial.png", out), ("boots_furheight_trial.png", np.repeat(height[:, None], 4, 1))):
        if name.startswith("boots_fur"):
            arr = arr.copy()
            arr[:, 3] = 1
        img = bpy.data.images.new(name, S, S, alpha=True)
        img.pixels.foreach_set(arr.ravel())
        img.filepath_raw = str(TRIAL / name)
        img.file_format = "PNG"
        img.save()
    print(f"OUT trial textures: {len(idx)} texels repainted, {time.time() - t0:.0f} s")


def _paint(np, px, out, height, ii, h, stk, clump):
    """Under-fur at texels ii: the existing colour's tint, brighter on the tufts' crowns, darker in the hollows."""
    tint = px[ii, :3].mean(0)
    tint = tint / max(float(tint.max()), 1e-6) * 0.97
    top = float(np.percentile(h, 98)) or 1.0
    hn = np.clip(h / top, 0, 1)
    g = (0.66 + 0.34 * hn ** 0.7 + 0.03 * stk * hn) * (1 + 0.06 * clump)
    out[ii, :3] = np.clip(g[:, None] * tint[None, :], 0, 1)
    out[ii, 3] = 1.0
    height[ii] = np.clip(0.15 + 0.7 * hn + 0.15 * clump, 0, 1)


def poses_main():
    """Every loop that moves the HUM_F mesh (the human's and the elf's idle, walk, run and sprint; anim_poses.loop_files),
    sampled at 16 frames: per loop, the deepest card vertex inside the visible leg (the check_hello_owlie_poses test: more
    than 1.5 mm behind the skin, and mostly along its normal; faces on the leg's open edges left out), with the roll's
    own depth beside it, and the frame with the left knee bent furthest. Writes fur-cards-poses.json and the frames the
    render script poses (reference/game/hello-owlie/fur-trial/tiles/pose_frames.json). Never saves."""
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Quaternion, Vector
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, str(ROOT / "tools"))
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import anim_poses
    import meshlib as ml_
    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    vis = body.copy()
    vis.data = body.data.copy()
    bpy.context.scene.collection.objects.link(vis)
    bmx = bmesh.new()
    bmx.from_mesh(vis.data)
    code = ml_.body_region_codes(body, 150)               # the boots mask the feet only (region 150)
    hid = {i for i, c in enumerate(code) if abs(c - 150) <= 2.5}
    bmx.verts.ensure_lookup_table()
    bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if all(v.index in hid for v in f.verts)], context="FACES")
    bmx.to_mesh(vis.data)
    bmx.free()
    cnt = {}
    for p in vis.data.polygons:
        for ek in p.edge_keys:
            cnt[ek] = cnt.get(ek, 0) + 1
    edge = {p.index for p in vis.data.polygons if any(cnt[ek] == 1 for ek in p.edge_keys)}
    pieces = {"cards": bpy.data.objects["HO_BootFurCards"], "roll": bpy.data.objects["HO_BootFur"],
              "pompom_cards": None}

    def evaluated(o, dg):
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        m.calc_loop_triangles()
        V = [o.matrix_world @ v.co for v in m.vertices]
        T = [tuple(t.vertices) for t in m.loop_triangles]
        P = [t.polygon_index for t in m.loop_triangles]
        e.to_mesh_clear()
        return V, T, P
    cards = pieces["cards"]
    ctag = [d.value for d in cards.data.attributes["HO_Region"].data]
    rtag = [d.value for d in pieces["roll"].data.attributes["HO_Region"].data]
    cuff_v = {v for p in cards.data.polygons if ctag[p.index] == 98 for v in p.vertices}
    roll_v = {v for p in pieces["roll"].data.polygons if rtag[p.index] == 90 for v in p.vertices}
    skel = anim_poses.Skeleton("HUM_F")
    saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
             for pb in rig.pose.bones}
    pp = rig.data.pose_position
    out, frames = {}, {}
    try:
        rig.data.pose_position = "POSE"
        for label, tag, rname, path in anim_poses.loop_files("HUM_F"):
            anim = anim_poses.Animation(path)
            res = {"cuff_cards_mm": 0.0, "pom_cards_mm": 0.0, "roll_mm": 0.0, "card_verts_inside": 0, "frame_s": None,
                   "knee_L_max": 0.0, "by_boot": {b_: {"cuff_cards_mm": 0.0, "roll_mm": 0.0} for b_ in ("left", "right")}}
            best_knee = (-1, 0.0)
            for k in range(16):
                t = anim.length * k / 16
                anim_poses.apply(rig, anim_poses.world_deltas(skel, anim, t))
                bpy.context.view_layer.update()
                knee = anim_poses.knee_bend(anim_poses.world_pose(skel, anim, t), "L")
                if knee > best_knee[0]:
                    best_knee = (knee, t)
                dg = bpy.context.evaluated_depsgraph_get()
                BV, BT, BP = evaluated(vis, dg)
                tree = BVHTree.FromPolygons(BV, BT, all_triangles=True)

                def depth(V, which, where=None):
                    worst, n = 0.0, 0
                    for i in which:
                        q, nrm, j, _ = tree.find_nearest(V[i], 0.06)
                        if q is None or BP[j] in edge:
                            continue
                        o = (V[i] - q).dot(nrm)
                        if o < -0.0015 and -o > 0.5 * (V[i] - q).length:
                            if -o > worst and where is not None:
                                where[:] = [i]
                            worst, n = max(worst, -o), n + 1
                    return worst * 1000, n
                CV, _, _ = evaluated(cards, dg)
                RV, _, _ = evaluated(pieces["roll"], dg)
                for b_, sgn in (("left", 1), ("right", -1)):
                    dcb, _ = depth(CV, {v for v in cuff_v if cards.data.vertices[v].co.x * sgn > 0})
                    drb, _ = depth(RV, {v for v in roll_v if pieces["roll"].data.vertices[v].co.x * sgn > 0})
                    bb = res["by_boot"][b_]
                    bb["cuff_cards_mm"] = round(max(bb["cuff_cards_mm"], dcb), 1)
                    bb["roll_mm"] = round(max(bb["roll_mm"], drb), 1)
                wh = []
                dc, nc = depth(CV, cuff_v, wh)
                if wh and dc > res["cuff_cards_mm"]:
                    res["deepest_card_vertex_rest_cm"] = [round(x * 100, 1) for x in cards.data.vertices[wh[0]].co]
                dp, npm = depth(CV, set(range(len(CV))) - cuff_v)
                dr, _ = depth(RV, roll_v)
                if dc > res["cuff_cards_mm"]:
                    res["cuff_cards_mm"], res["frame_s"] = dc, round(t, 2)
                res["pom_cards_mm"] = max(res["pom_cards_mm"], dp)
                res["roll_mm"] = max(res["roll_mm"], dr)
                res["card_verts_inside"] = max(res["card_verts_inside"], nc + npm)
            res["knee_L_max"] = round(best_knee[0], 1)
            for key in ("cuff_cards_mm", "pom_cards_mm", "roll_mm"):
                res[key] = round(res[key], 1)
            out[label] = res
            if tag == "sprint":
                frames[rname] = (round(best_knee[1], 3), round(best_knee[0], 1))
            print("OUT pose", label, res, flush=True)
    finally:
        for pb in rig.pose.bones:
            mode, q, loc, scl = saved[pb.name]
            pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, scl, mode
        rig.data.pose_position = pp
        bpy.data.objects.remove(vis, do_unlink=True)
    REVIEW.mkdir(parents=True, exist_ok=True)
    (REVIEW / "fur-cards-poses.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    (TRIAL / "tiles").mkdir(parents=True, exist_ok=True)
    (TRIAL / "tiles/pose_frames.json").write_text(json.dumps(frames) + "\n", encoding="utf-8")
    print("OUT sprint frames (time s, left knee deg)", frames)


if __name__ == "__main__" and "bpy" in sys.modules:
    blender_main()
