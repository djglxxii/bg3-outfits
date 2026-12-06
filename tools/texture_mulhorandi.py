"""Mulhorandi Priestess Outfit, stage 6: the maps, painted by script in each island's own coordinates.

The pieces' UVs come from the way each was built (mulhorandi_lib.ISL, SISL), so every island is a rectangle whose
texels know where they are on the piece in metres. Each island gets a tone, a roughness, a metal flag, a dye channel and
a height in metres; the normal map is the height's slope. What stands out in the mesh (bars, tiles, discs, beads) is
already geometry; here are the surface marks only: the chevrons pressed into the plates, the spiral on each belt disc,
the linen's weave and hems, hammered brass, veined stone.

One 2048 set for the five items worn on the body (written to each project), one 1024 set for the sandals, and
`reference/game/mulhorandi-priestess/colours.json` with each dye's colour, which the export writes into material.json.

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/texture_mulhorandi.py --
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
from mulhorandi_lib import ISL, SISL, TOP, LOW, SKIRT_V0  # noqa: E402
from texlib import CONES, lin, cone_weight, write_png, decal  # noqa: E402

DYES = {"Cloth_Primary": (.85, (.80, .70, .40)),     # the linen: (the map's base tone, the colour it should show, sRGB) [mine, off the source]
        "Cloth_Secondary": (.55, (.05, .42, .42)),   # the plates and the brief
        "Metal_Primary": (.88, (.83, .64, .24)),     # gold and brass
        "Metal_Secondary": (.56, (.50, .36, .16)),   # the belt's bronze
        "Custom_1": (.68, (.10, .62, .58)),          # turquoise
        "Custom_2": (.68, (.62, .20, .08))}          # carnelian
BADGE_DARK, BADGE_DEPTH = .40, .00017                # the pressed letters: darker by this share, pressed this deep (m) [Aerobics' keeper; the jeans' patch]
SKIRT_ALPHA = .75                                    # the user's pick (band 4 of the skirt test)
RNG = np.random.default_rng(7)


def noise(shape, cell):
    """Smooth noise in -1..1 with features about `cell` texels across (periodic)."""
    f = np.fft.rfft2(RNG.standard_normal(shape))
    ky, kx = np.meshgrid(np.fft.fftfreq(shape[0]), np.fft.rfftfreq(shape[1]), indexing="ij")
    f *= np.exp(-.5 * (2 * math.pi * cell / 2.5) ** 2 * (kx ** 2 + ky ** 2))
    n = np.fft.irfft2(f, shape)
    return n / max(np.abs(n).max(), 1e-9)


class Atlas:
    def __init__(self, size, isl):
        self.size, self.isl = size, isl
        self.tone = np.full((size, size), DYES["Metal_Primary"][0], np.float32)
        self.rough = np.full((size, size), .45, np.float32)
        self.metal = np.ones((size, size), np.float32)
        self.alpha = np.ones((size, size), np.float32)
        self.dye = np.tile(np.array(CONES["Metal_Primary"], np.float32), (size, size, 1))
        self.nrm = np.zeros((size, size, 2), np.float32)

    def rect(self, name, box=None):
        """The island's texels: its array slices and, per texel, (u, v) from 0 to 1 and (x, y) in metres."""
        u0, v0, u1, v1, closed, (wm, hm) = self.isl[name] if box is None else box
        S = self.size
        ys, xs = slice(int(v0 * S), int(math.ceil(v1 * S))), slice(int(u0 * S), int(math.ceil(u1 * S)))
        span = 1 + 1 / closed if closed else 1
        U = ((np.arange(xs.start, xs.stop) + .5) / S - u0) / (u1 - u0) * span
        V = ((np.arange(ys.start, ys.stop) + .5) / S - v0) / (v1 - v0)
        U, V = np.meshgrid(U, V)
        return (ys, xs), U, V, U * wm, V * hm, (wm * span / (xs.stop - xs.start), hm / (ys.stop - ys.start))

    def put(self, where, texel, dye, tone, rough, metal, height=None, alpha=None):
        self.tone[where], self.rough[where], self.metal[where] = tone, rough, metal
        self.dye[where] = CONES[dye]
        if alpha is not None:
            self.alpha[where] = alpha
        if height is not None:
            gy, gx = np.gradient(height, texel[1], texel[0])
            self.nrm[where] = np.stack([-gx, -gy], -1)

    def write(self, folders):
        n = np.dstack([self.nrm, np.ones(self.tone.shape)])
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        bm = np.dstack([self.tone] * 3 + [self.alpha])
        nm = np.dstack([np.zeros_like(self.tone), .5 - .5 * n[..., 1], np.ones_like(self.tone), .5 + .5 * n[..., 0]])   # bg3-ag: x in alpha, y in green, DirectX green
        pm = np.dstack([self.metal, self.rough, np.ones_like(self.tone), np.ones_like(self.tone)])
        msk = np.dstack([self.dye, np.ones_like(self.tone)])
        for folder in folders:
            folder.mkdir(parents=True, exist_ok=True)
            for name, a in (("BM", bm), ("NM", nm), ("PM", pm), ("MSK", msk)):
                write_png(folder / (name + ".png"), a.astype(np.float32))
        tilt = np.degrees(np.arccos(np.clip(n[..., 2], 0, 1)))
        return float(np.percentile(tilt, 99)), float(tilt.max())


def gold(A, name, mark=.004, depth=.00010, dye="Metal_Primary"):
    """Hammered metal: shallow dimples `mark` across."""
    w, U, V, X, Y, tx = A.rect(name)
    h = depth * noise(U.shape, mark / tx[0])
    A.put(w, tx, dye, DYES[dye][0] * (1 + .05 * noise(U.shape, .012 / tx[0])), .40 + .06 * noise(U.shape, 6), 1, h)


def stone(A, w, tx, shape, dye):
    veins = np.abs(noise(shape, .006 / tx[0]))
    A.put(w, tx, dye, DYES[dye][0] * (1 + .10 * noise(shape, .004 / tx[0])) * (1 - .35 * np.exp(-(veins / .06) ** 2)), .32, 0, .00004 * noise(shape, .002 / tx[0]))


HINGE_K, HINGE_DEPTH, HINGE_SEAM = .0013, .00035, .0003           # the painted hinge at each link end: knuckle width, its roundness, the seam between knuckles (m) [mine]


def hinges(A):
    """Hinges painted on the bandeau's links (the user, 2026-12-06: "these details are so tiny they aren't worth the
    triangles. I would paint them on instead"; the modelled test, 112 triangles a joint, is in the handbook). Each link
    face runs u 0 to 1 along the band; its forward end (u 1) carries the top and bottom knuckles and the next link's back
    end (u 0) the middle one, so across each gap they interleave as the hinge the reviewer passed. A knuckle is a barrel
    HINGE_K wide; where the other link's knuckle sits, the end is cut back (a notch); the seams between knuckles are dark,
    the pin glinting in them."""
    w, U, V, X, Y, tx = A.rect("link")
    wm, hm = A.isl["link"][5]
    third = hm / 3
    zone = np.full(U.shape, -1)                                   # which third of the height: 0 bottom, 1 middle, 2 top
    zone[:] = np.minimum((Y / third).astype(int), 2)
    h = np.zeros(U.shape)
    shade = np.ones(U.shape)
    for end_x, mine in ((wm - X, (0, 2)), (X, (1,))):              # distance from the forward end (top and bottom), from the back end (middle)
        inside = end_x < HINGE_K
        q = np.clip(end_x / HINGE_K, 0, 1)
        barrel = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1))
        own = np.isin(zone, mine)
        h += np.where(inside & own, HINGE_DEPTH * barrel, 0)
        h += np.where(inside & ~own, -HINGE_DEPTH * .6, 0)       # the notch the other link's knuckle sits in
        shade *= np.where(inside & ~own, .55, 1)
        shade *= np.where(inside & own, .85 + .15 * barrel, 1)
        for b in (third, 2 * third):                             # the seams between knuckles, the pin in them
            seam = inside & (np.abs(Y - b) < HINGE_SEAM / 2)
            shade *= np.where(seam, .45, 1)
            h += np.where(seam, -HINGE_DEPTH * .5, 0)
    A.tone[w] *= shade.astype(np.float32)
    gy, gx = np.gradient(h, tx[1], tx[0])
    A.nrm[w] += np.stack([-gx, -gy], -1).astype(np.float32)


def body_atlas():
    A = Atlas(2048, ISL)
    for name in ("crown_band", "cuff", "band", "link", "ring", "gold", "cord"):
        gold(A, name)
    hinges(A)
    gold(A, "plume", mark=.007, depth=.00022)                    # the source's blades are plainly hammered
    # the collar: the same zones and columns as the mesh (tools/create_mulhorandi_jewels.py: ZONES, TILES, SUB)
    w, U, V, X, Y, tx = A.rect("collar")
    col = U * 256
    tile, j = np.floor(col / 8).astype(int), col % 8
    gold(A, "collar")
    for row, (lo, hi), third in ((1, (.405, .635), 1), (2, (.675, .905), 2)):
        inlay = (V > lo) & (V < hi) & (j > .8) & (j < 6.2)
        for dye, sel in (("Custom_1", inlay & (tile % 3 != third)), ("Custom_2", inlay & (tile % 3 == third))):
            veins = np.abs(noise(U.shape, .006 / tx[0]))
            t = DYES[dye][0] * (1 + .10 * noise(U.shape, .004 / tx[0])) * (1 - .35 * np.exp(-(veins / .06) ** 2))
            ys, xs = w
            A.tone[ys, xs][sel], A.rough[ys, xs][sel], A.metal[ys, xs][sel] = t[sel], .32, 0
            A.dye[ys, xs][sel] = CONES[dye]
    # the counterweight's drop
    w, U, V, X, Y, tx = A.rect("drop")
    stone(A, w, tx, U.shape, "Custom_1")
    # a plate: three chevrons pressed in, pointing to the middle (x = 0 is the inner edge), and a pressed border
    w, U, V, X, Y, tx = A.rect("plate")
    mid, h = .0425, np.zeros(U.shape)
    for k in range(3):
        apex = .022 + .024 * k
        d = (np.abs(Y - mid) - 1.05 * (X - apex)) / math.hypot(1, 1.05)
        ok = (X > apex - .002) & (np.abs(Y - mid) < .030)
        h -= .0007 * np.exp(-(d / .0015) ** 2) * ok
    edge = np.minimum(np.minimum(X, .105 - X), np.minimum(Y, .085 - Y))
    h -= .0006 * np.exp(-((edge - .004) / .0009) ** 2)
    h += .00003 * noise(U.shape, .0015 / tx[0])
    A.put(w, tx, "Cloth_Secondary", DYES["Cloth_Secondary"][0] * (1 + 220 * h) * (1 + .04 * noise(U.shape, .01 / tx[0])), .50, 0, h)
    # a belt disc: one spiral groove, three turns
    w, U, V, X, Y, tx = A.rect("disc")
    r, th = np.hypot(U - .5, V - .5) * 2, np.arctan2(V - .5, U - .5)
    phase = (r * 3.4 - th / (2 * math.pi)) % 1
    h = -.00030 * np.exp(-((phase - .5) / .16) ** 2) * (r > .12) * (r < .86) + .00006 * noise(U.shape, .004 / tx[0])
    A.put(w, tx, "Metal_Secondary", DYES["Metal_Secondary"][0] * (1 + 350 * h), .48, 1, h)
    # the belt's back clasp: hammered bronze with the maker's badge pressed in (shared/badge/README.md)
    w, U, V, X, Y, tx = A.rect("plaque")
    crisp, soft = decal(ROOT / "shared/badge/badge-natural20.png", 40, (X - .035) * 1000, (Y - .015) * 1000, softness=(0.04, 0.13))
    h = .00004 * noise(U.shape, .004 / tx[0]) - BADGE_DEPTH * soft
    A.put(w, tx, "Metal_Secondary", DYES["Metal_Secondary"][0] * (1 + .05 * noise(U.shape, .012 / tx[0])) * (1 - BADGE_DARK * crisp), .46 + .14 * crisp, 1, h)
    A.put(A.rect("bronze")[0], tx, "Metal_Secondary", DYES["Metal_Secondary"][0], .48, 1)
    # the brief: a fine teal cloth
    w, U, V, X, Y, tx = A.rect("brief")
    h = .00006 * (np.cos(2 * math.pi * X / .0012) + np.cos(2 * math.pi * Y / .0012))
    A.put(w, tx, "Cloth_Secondary", DYES["Cloth_Secondary"][0] * (1 + 400 * h), .80, 0, h)
    # the skirt: open linen, a hem round every edge
    w, U, V, X, Y, tx = A.rect(None, (.02, SKIRT_V0, .98, .98, 0, (.93, TOP - .005 - LOW)))
    p = .0025
    weave = np.cos(2 * math.pi * X / p) * np.cos(2 * math.pi * Y / p)
    h = .00007 * (np.cos(2 * math.pi * X / p) + np.cos(2 * math.pi * Y / p)) + .0003 * noise(U.shape, .03 / tx[0])
    hem = np.minimum(np.minimum(X, .93 - X), np.minimum(Y, (TOP - .005 - LOW) - Y)) < .006
    h = h + .0004 * hem
    A.put(w, tx, "Cloth_Primary", DYES["Cloth_Primary"][0] * (1 + .10 * weave) * np.where(hem, .88, 1), .85, 0, h,
          alpha=np.where(hem, 1.0, np.clip(SKIRT_ALPHA + .10 * weave, 0, 1)))
    A.alpha[int((SKIRT_V0 - .015) * 2048):int(SKIRT_V0 * 2048)] = SKIRT_ALPHA
    A.dye[int((SKIRT_V0 - .015) * 2048):int(SKIRT_V0 * 2048)] = CONES["Cloth_Primary"]
    A.alpha[int(.215 * 2048):int(.275 * 2048), int(.86 * 2048):int(.995 * 2048)] = 0      # clear texels, as an alpha-tested shader needs
    return A


def sandal_atlas():
    A = Atlas(1024, SISL)
    for name in ("cord", "sband", "gold"):
        gold(A, name)
    w, U, V, X, Y, tx = A.rect("sole")                           # the sole's top: tooled leather in the gold's channel, a stitched line inside the rim
    edge = np.minimum(np.minimum(X, .106 - X), np.minimum(Y, .261 - Y))
    h = -.0004 * np.exp(-((edge - .006) / .0008) ** 2) + .00005 * noise(U.shape, .002 / tx[0])
    A.put(w, tx, "Metal_Secondary", DYES["Metal_Secondary"][0] * (1 + 300 * h), .65, 0, h)
    A.alpha[4:100, 1024 - 100:1024 - 4] = 0                        # the builder wants a visible share of clear texels (0.1% was refused)
    return A


body = body_atlas()
tilt = body.write([ROOT / "projects" / s / "art/textures" for s in ("mulhorandi-regalia", "mulhorandi-wrap", "mulhorandi-jewels", "mulhorandi-crown", "mulhorandi-crown-jewels")])
print(f"OUT body atlas 2048: normal tilt p99 {tilt[0]:.1f} deg, max {tilt[1]:.1f}; see-through share of the skirt strip {float((body.alpha[int(SKIRT_V0 * 2048):] < .99).mean()):.2f}")
sand = sandal_atlas()
tilt = sand.write([ROOT / "projects/mulhorandi-sandals/art/textures"])
print(f"OUT sandal atlas 1024: normal tilt p99 {tilt[0]:.1f} deg, max {tilt[1]:.1f}")
colours = {dye: [round(float(c), 4) for c in np.clip(lin(np.array(target)) / (lin(tone) * cone_weight(CONES[dye])), 0, 1)] for dye, (tone, target) in DYES.items()}
out = ROOT / "reference/game/mulhorandi-priestess/colours.json"
out.write_text(json.dumps(colours, indent=2) + "\n", encoding="utf-8")
print("OUT colours", colours)
