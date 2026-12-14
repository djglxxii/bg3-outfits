"""Tangerine Tide bo staff: BM, NM (bg3-ag) and PM, drawn straight in texture space.

  python tools/texture_tangerine_tide_staff.py [--size=2048]

The UV layout is the one tools/create_tangerine_tide_staff.py writes: four columns side by side, column c holding the
arc length [c S/4, (c+1) S/4] of the staff's profile from the bottom tip, u running once round the staff. Each texel
is placed on the staff from that, so the maps are drawn at their real size:
  - the wood: the image-model swatch reference/game/tangerine-tide/refpack/out/swatch-wood.png (1024 px = about
    12 cm of planed hardwood, grain along the staff), its broad tone flattened and made to repeat; one swatch width
    goes once round the staff, and it repeats along it seamlessly, with a slow drift of tone;
  - the grip: a 4 mm leather cord wound in a close helix over the wrap the mesh raises, darker, with grooves
    between the turns and a few tight binding turns at each end [mine];
  - the ends: the domes slightly darker (end grain), and a little rubbing near the grip's edges.
Image-model swatch: discussed and approved with the staff (the user, 2026-12-14).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
args = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
SIZE = int(args.get("size", "2048"))
OUT = ROOT / "projects/tangerine-tide-staff/art/textures"
SWATCH = ROOT / "reference/game/tangerine-tide/refpack/out/swatch-wood.png"
LEATHER = ROOT / "reference/game/tangerine-tide/refpack/out/swatch-leather.png"
mesh = json.loads((ROOT / "projects/tangerine-tide-staff/review/staff-mesh.json").read_text(encoding="utf-8"))

# the profile, rebuilt exactly as the mesh script builds it
src = (ROOT / "tools/create_tangerine_tide_staff.py").read_text(encoding="utf-8")
ns = {"__file__": str(ROOT / "tools/create_tangerine_tide_staff.py")}
_argv, sys.argv = sys.argv, [sys.argv[0]]                    # the mesh script's own defaults
exec(src.split("# ---- UVs")[0], ns)
sys.argv = _argv
rings, s_of, S, GRIP, Z_BOT, Z_TOP = ns["rings"], np.array(ns["s"]), ns["S"], ns["GRIP"], ns["Z_BOT"], ns["Z_TOP"]
COLS = 4
zr = np.array([z for z, _ in rings]); rr = np.array([r for _, r in rings])

# ---- texel -> place on the staff ---------------------------------------------------------------------------------
col_w = SIZE // COLS
X, Y = np.meshgrid(np.arange(SIZE), np.arange(SIZE))
col = X // col_w
G = 8 / 512                                          # the mesh script's GUTTER: the texture runs on past it
uf = ((X % col_w + 0.5) / col_w - G) / (1 - 2 * G)   # 0..1 round the staff (beyond, it wraps on round)
vf = ((1 - (Y + 0.5) / SIZE) - G) / (1 - 2 * G)      # 0..1 along the column (beyond, the staff carries on)
arc = (col + vf) * S / COLS                          # metres from the bottom tip, along the profile
z = np.interp(arc, s_of, zr)
r = np.interp(arc, s_of, rr)
ang = uf * 2 * math.pi
arc_mm = arc * 1000
mm_u = 2 * math.pi * np.maximum(r, 0.004) * 1000 / (col_w * (1 - 2 * G))   # mm per texel round the staff
mm_v = S * 1000 / COLS / SIZE / (1 - 2 * G)                               # mm per texel along it


# ---- the wood swatch, flattened and made to repeat --------------------------------------------------------------
def blur(a, k):
    """Box blur, k texels each way, wrapping (the swatch repeats)."""
    out = a.copy()
    for axis in (0, 1):
        c = np.cumsum(np.concatenate([out.take(range(-k - 1, 0), axis), out, out.take(range(0, k), axis)], axis), axis)
        n = out.shape[axis]
        out = (c.take(range(2 * k + 1, 2 * k + 1 + n), axis) - c.take(range(0, n), axis)) / (2 * k + 1)
    return out


sw = np.asarray(Image.open(SWATCH).convert("RGB"), np.float32) / 255.0
lin = sw ** 2.2
low = blur(blur(lin, 96), 96)
flat = lin / (low + 1e-4) * lin.reshape(-1, 3).mean(0)      # broad left-to-right tone gone, grain kept
# repeat: blend with the swatch offset by half, through a mask that is 0 at the original's edges
h, w, _ = flat.shape
off = np.roll(np.roll(flat, h // 2, 0), w // 2, 1)
yy, xx = np.meshgrid(np.linspace(-1, 1, h), np.linspace(-1, 1, w), indexing="ij")
edge = np.clip(np.maximum(np.abs(xx), np.abs(yy)) * 1.25 - 0.25, 0, 1) ** 2
wood = flat * (1 - edge[..., None]) + off * edge[..., None]
SW_MM = 120.0                                                # the swatch's frame, mm
sw_px_mm = w / SW_MM


def sample(img, x, y):
    """Bilinear, wrapping."""
    hh, ww = img.shape[:2]
    x = np.mod(x, ww); y = np.mod(y, hh)
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int)
    fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    x1 = (x0 + 1) % ww; y1 = (y0 + 1) % hh
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x1] * fx * (1 - fy)
            + img[y1, x0] * (1 - fx) * fy + img[y1, x1] * fx * fy)


# round the staff: one swatch width (scaled to the circumference); along it: the swatch at its real size
circ_mm = 2 * math.pi * np.maximum(r, 0.004) * 1000
wx = uf * w                                                  # exactly once round, so it closes on itself
wy = arc_mm * sw_px_mm
col_rgb = sample(wood, wx, wy)
tone_var = 1 + 0.05 * np.sin(arc_mm / 310.0 * 2 * math.pi + 1.3) * np.sin(arc_mm / 870.0 * 2 * math.pi)
col_rgb *= tone_var[..., None]
# darker, as the user asked (2026-12-14: "make it a darker wood"): about half the swatch's light, a touch warmer [mine]
col_rgb *= np.array([0.50, 0.42, 0.38]) * float(args.get("dark", "1"))
lum = col_rgb.mean(-1)
H = 0.02 * (lum / lum.mean() - 1)                            # a whisper of grain relief, mm
rough = np.full(z.shape, 0.55, np.float32)                   # satin, handled wood [mine]

# ends: end grain darker on the domes
dome = np.clip((np.minimum(z - Z_BOT, Z_TOP - z) - 0.0) / ns["DOME"], 0, 1)
col_rgb *= (0.80 + 0.20 * dome)[..., None]

# ---- the grip: a leather cord wound in a close helix -------------------------------------------------------------
lt = np.asarray(Image.open(LEATHER).convert("L"), np.float32) / 255.0
lt = lt / blur(lt[..., None], 48)[..., 0]
CORD = 4.0                                                   # mm, the cord's width = the helix's pitch [mine]
in_grip = (z >= GRIP[0]) & (z <= GRIP[1])
zmm = (z - GRIP[0]) * 1000
phase = zmm / CORD + uf                                      # one turn per pitch: a helix
f = np.mod(phase, 1.0)
bind = (zmm < 9) | (zmm > (GRIP[1] - GRIP[0]) * 1000 - 9)     # two-three tight binding turns at each end
f = np.where(bind, np.mod(zmm / 3.0, 1.0), f)                # straight turns, closer
prof = np.sin(np.pi * f) ** 0.6                              # the round of each turn
groove = 1 - prof
leather = sample(lt[..., None], uf * lt.shape[1], zmm * 8.0)[..., 0]
cord_rgb = np.array([0.030, 0.020, 0.015]) * (0.85 + 0.15 * prof)[..., None] * (0.92 + 0.08 * leather)[..., None]
cord_rgb *= (1 - 0.45 * groove ** 2)[..., None]
col_rgb = np.where(in_grip[..., None], cord_rgb, col_rgb)
H = np.where(in_grip, 0.5 * prof + 0.03 * leather, H)
rough = np.where(in_grip, 0.72, rough)
# a little rubbing of the wood just outside the grip, where hands slide
near = np.clip(1 - np.minimum(np.abs(z - GRIP[0]), np.abs(z - GRIP[1])) / 0.06, 0, 1) * (~in_grip)
col_rgb *= (1 + 0.10 * near)[..., None]
rough = np.where(~in_grip, rough - 0.08 * near, rough)

# ---- normals from height, in mm, wrapping round each column and clamped along it -------------------------------
def column_grad(Hc, axis):
    if axis == 1:                                            # round the staff: wraps within the column
        return (np.roll(Hc, -1, 1) - np.roll(Hc, 1, 1)) / 2
    g = np.zeros_like(Hc)
    g[1:-1] = (Hc[2:] - Hc[:-2]) / 2
    return g

dHu = np.zeros_like(H); dHv = np.zeros_like(H)
for c in range(COLS):
    sl = np.s_[:, c * col_w:(c + 1) * col_w]
    dHu[sl] = column_grad(H[sl], 1)
    dHv[sl] = -column_grad(H[sl], 0)                         # rows run down; v up
nx = -dHu / mm_u
ny = -dHv / mm_v
nz = np.ones_like(H)
nl = np.sqrt(nx * nx + ny * ny + nz * nz)
nx, ny, nz = nx / nl, ny / nl, nz / nl

# ---- write -------------------------------------------------------------------------------------------------------
bm = np.clip(col_rgb, 0, 1) ** (1 / 2.2)
OUT.mkdir(parents=True, exist_ok=True)
Image.fromarray((bm * 255 + 0.5).astype(np.uint8), "RGB").save(OUT / "BM.png")
nm = np.stack([np.zeros_like(nx), 0.5 - 0.5 * ny, nz, 0.5 + 0.5 * nx], -1)      # bg3-ag, DirectX green
Image.fromarray((np.clip(nm, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(OUT / "NM.png")
pm = np.stack([np.zeros_like(rough), np.clip(rough, 0, 1), np.ones_like(rough)], -1)
Image.fromarray((pm * 255 + 0.5).astype(np.uint8), "RGB").save(OUT / "PM.png")
report = {"size": SIZE, "mm_per_texel_round_mid": round(float(2 * math.pi * 19.0 / col_w), 3),
          "mm_per_texel_along": round(float(mm_v), 3), "grip_texels": int(in_grip.sum()),
          "wood_mean_srgb": [round(float(v), 3) for v in bm[~in_grip].mean(0)],
          "cord_mean_srgb": [round(float(v), 3) for v in bm[in_grip].mean(0)]}
(ROOT / "projects/tangerine-tide-staff/review/staff-texture.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT", json.dumps(report))
