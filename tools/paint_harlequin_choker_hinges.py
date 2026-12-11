"""Harlequin Choker 1.0.0.58: two hinges painted on the band (BM, NM, PM; MSK and the mesh unchanged).

The fresh-eyes review of 1.0.0.57 (projects/harlequin-choker/review/audit.md, Independent review 2): a rigid closed band
with only the back box clasp could not open to go round a neck. The user, 2026-12-11: "do a painted hinge and let's
leave it at that".

Where: one hinge at each side of the band, at its widest point (x = +-60.6 mm, z = +25.5 mm glTF, about 8 mm behind the
band's middle, 90 degrees round from the clasp). Why there: a rigid collar that closes at the back centre and carries a
pendant at the front centre is made by jewellers in three parts, a front arc and two back quarters hinged to it at the
sides: each back quarter swings out about its side hinge, the two ends part at the back by the full width of the neck,
and the front arc, the bail and the pendant never move. One hinge at the front would have to sit under the pendant's
bail (it cannot turn there) or just beside it (lopsided, and the pendant would swing with one half).

What: in the style and scale of the painted clasp (tools/texture_harlequin.py, "The choker's clasp, painted"): a barrel
knuckle KNUCKLE_W wide standing BARREL_H proud across the outer face and chamfers, three knuckles with fine seams
between them (they alternate between the two parts, as the Mulhorandi hinges the reviewer passed), a split either side
where each band end meets the barrel, through the whole band (outer face, inner face, rims), and the pin's end on the
top and bottom rims. Everything multiplies the maps' own values, so the aged-gold grime (texlib.aged_metal) runs on
across it. Painted per texel from 3D positions rasterised from the choker's own UVs (the 1024 atlas of
tools/split_harlequin_choker.py), gutters taking their nearest island texel's change, so island edges show no seam.
Sizes [mine], after the Mulhorandi knuckles (2.2 mm) and the clasp's split (0.22 mm wide, 0.18 mm deep).

  python -I tools/paint_harlequin_choker_hinges.py [--check]

Standalone it paints the maps that tools/split_harlequin_choker.py wrote (its PRE hashes), in both places: the Choker's
art/textures/{BM,NM,PM}.png and the Choker and Glove's art/textures/Choker_{BM,NM,PM}.png. It refuses maps that are
neither the split's nor already hinged. tools/split_harlequin_choker.py calls paint() before it writes, so a rerun of the
split gives the same maps. Writes projects/harlequin/review/bt1-1058/hinges.json.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import lodlib as ll  # noqa: E402
import texlib as tl  # noqa: E402

KNUCKLE_W = 2.2          # mm, the barrel's width
BARREL_H = 0.25          # mm it stands proud
SPLIT_GAP = 0.15         # mm from the barrel's edge to each split's middle
SPLIT_SIG, SPLIT_DEPTH, SPLIT_DARK = 0.25, 0.18, 0.65     # the clasp's split: 0.22, 0.18, 0.75 (0.25: one texel at 3.2 a mm)
KSEAM_SIG, KSEAM_DEPTH, KSEAM_DARK = 0.20, 0.10, 0.45     # the seams between the knuckles
PIN_R = 0.45             # mm, the pin's end on the rims
GUTTER = 8               # px, the split's gutters
PRE = {"BM": "4b395393f51c5231875c87bba3c34e4166522789c401ec02b9d0cd6ec98d21c8",   # tools/split_harlequin_choker.py's
       "NM": "367631922fd1b39f92ba5c152dc27ff9946f02ee6d9955db1eeb1fa30a9928ab",   # maps (1.0.0.57)
       "PM": "ef7e1360c04782ea9c4474f6bb363f7f4db3382e18e13c5ac17a4b530b1a8ac3"}


def band_mask(P, T):
    """The band: the choker's largest connected part (2,304 of 3,936 triangles)."""
    comp = ll.components(P, T)
    return comp == np.bincount(comp).argmax()


def paint(maps, P, N, UV, T):
    """maps: {"BM", "NM", "PM", ...} uint8 (S, S, 4), rows from the top (glTF v down the PNG). Returns (new maps, report).
    P, N, UV, T: the choker's close-up mesh in glTF space (y up, z to her back, x to her left)."""
    S = maps["BM"].shape[0]
    tri, bary = tl.raster(UV[T].astype(np.float64), S)                          # rows = glTF v * S: the PNG's rows
    idx = np.flatnonzero(tri >= 0)
    t_, w_ = tri[idx], bary[idx]
    Pt = (P[T[t_]] * w_[..., None]).sum(1)
    Nt = (N[T[t_]] * w_[..., None]).sum(1)
    Nt /= np.linalg.norm(Nt, axis=1, keepdims=True)
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    a3 = np.linalg.norm(np.cross(e1, e2), axis=1) / 2
    u1, u2 = (UV[T[:, 1]] - UV[T[:, 0]]) * S, (UV[T[:, 2]] - UV[T[:, 0]]) * S
    a2 = np.abs(u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]) / 2
    texel_m = np.sqrt(a3 / np.maximum(a2, 1e-12))[t_].astype(np.float32)
    on_band = band_mask(P, T)[t_]

    bv = np.unique(T[band_mask(P, T)])
    zc = (P[bv, 2].min() + P[bv, 2].max()) / 2
    n = len(idx)
    H = np.zeros(n, np.float32)
    tone = np.ones(n, np.float32)
    rough = np.zeros(n, np.float32)
    metal = np.ones(n, np.float32)
    rep = {}
    for side, name in ((1, "her_left"), (-1, "her_right")):
        widest = bv[np.argmax(side * P[bv, 0])]
        zh = float(P[widest, 2])                                                # the hinge's plane: z = zh
        sel = on_band & (side * Pt[:, 0] > 0.04)
        p, nn = Pt[sel], Nt[sel]
        d = (p[:, 2] - zh) * 1000.0                                             # mm along the band
        rad = np.stack([p[:, 0], np.zeros(len(p)), p[:, 2] - zc], 1)
        rad /= np.linalg.norm(rad, axis=1, keepdims=True)
        nr = (nn * rad).sum(1)
        outer, inner = nr > 0.85, nr < -0.85
        rim = np.abs(nn[:, 1]) > 0.95                                           # the flat top and bottom
        y = p[:, 1] * 1000.0
        near = outer & (np.abs(d) < 3)
        y0, y1 = float(y[near].min()), float(y[near].max())
        h = np.zeros(len(p), np.float32)
        t = np.ones(len(p), np.float32)
        r = np.zeros(len(p), np.float32)
        m = np.ones(len(p), np.float32)
        q = d / (KNUCKLE_W / 2)
        barrel = np.where((np.abs(q) < 1) & ~inner & ~rim, np.sqrt(np.clip(1 - q ** 2, 0, 1)), 0).astype(np.float32)
        h += BARREL_H * barrel
        t *= np.where(barrel > 0, 0.90 + 0.10 * barrel, 1)                     # the barrel's flanks a little darker
        split = np.zeros(len(p), np.float32)
        for c in (-1, 1):
            split = np.maximum(split, np.exp(-((d - c * (KNUCKLE_W / 2 + SPLIT_GAP)) / SPLIT_SIG) ** 2))
        h -= SPLIT_DEPTH * split
        t *= 1 - SPLIT_DARK * split
        r += 0.12 * split
        m *= 1 - 0.25 * split
        ks = np.zeros(len(p), np.float32)
        for k in (1, 2):                                                        # three knuckles: seams at the thirds
            ks = np.maximum(ks, np.exp(-((y - (y0 + k * (y1 - y0) / 3)) / KSEAM_SIG) ** 2))
        ks *= barrel > 0
        h -= KSEAM_DEPTH * ks
        t *= 1 - KSEAM_DARK * ks
        r += 0.08 * ks
        rr = np.hypot(p[:, 0], p[:, 2] - zc) * 1000.0                         # mm from the band's axis
        rad_mm = np.full(len(p), 1e3, np.float32)
        for top in (True, False):                                               # each rim: the pin at its middle
            this = rim & ((nn[:, 1] > 0) == top)
            if (this & (np.abs(d) < 1)).any():
                mid = 0.5 * (rr[this & (np.abs(d) < 1)].min() + rr[this & (np.abs(d) < 1)].max())
                rad_mm[this] = np.hypot(d[this], rr[this] - mid)
        pin = np.where(rim, np.exp(-(rad_mm / PIN_R) ** 4), 0).astype(np.float32)   # the pin's end, a disc in the rim
        ring = np.where(rim, np.exp(-((rad_mm - PIN_R) / 0.15) ** 2), 0).astype(np.float32)
        h += 0.05 * pin - 0.06 * ring
        t *= (1 - 0.35 * ring) * (1 + 0.10 * pin)
        H[sel] += h
        tone[sel] *= t
        rough[sel] += r - 0.04 * pin
        metal[sel] *= m
        rep[name] = dict(hinge_x_mm=round(float(P[widest, 0]) * 1000, 2), hinge_z_mm=round(zh * 1000, 2),
                         outer_face_y_mm=[round(y0, 2), round(y1, 2)], barrel_texels=int((barrel > 0).sum()),
                         split_texels=int((split > 0.5).sum()), knuckle_seam_texels=int((ks > 0.5).sum()),
                         pin_texels=int((pin > 0.5).sum()), px_per_mm=round(float(np.median(1e-3 / texel_m[sel][np.abs(d) < 3])), 2))

    nrm = tl.height_to_normal(S, idx, H, Pt.astype(np.float32), texel_m)       # (-du, -dv, 1): +columns, +PNG rows
    atlas = tl.Atlas(S, idx, GUTTER)
    sx, sy = nrm[:, 0] / nrm[:, 2], nrm[:, 1] / nrm[:, 2]
    full = atlas.full(np.stack([tone, rough, metal, sx, sy], 1), (1, 0, 1, 0, 0))
    ftone, frough, fmetal, fsx, fsy = (full[..., i] for i in range(5))
    changed = (np.abs(ftone - 1) > 1e-4) | (np.abs(frough) > 1e-4) | (np.abs(fmetal - 1) > 1e-4) | (np.abs(fsx) > 1e-4) | (np.abs(fsy) > 1e-4)

    out = {k: v.copy() for k, v in maps.items()}
    bm = maps["BM"].astype(np.float32)
    bm[..., :3] *= ftone[..., None]
    out["BM"][changed] = np.clip(np.round(bm[changed]), 0, 255).astype(np.uint8)
    pm = maps["PM"].astype(np.float32) / 255
    pm[..., 0] *= fmetal
    pm[..., 1] += frough
    out["PM"][changed, :2] = np.clip(np.round(pm[changed, :2] * 255), 0, 255).astype(np.uint8)
    nm = maps["NM"].astype(np.float32) / 255                                    # bg3-ag: x = 2A - 1, y = 2G - 1 down the PNG's rows, z = B
    x0, y0_, z0 = 2 * nm[..., 3] - 1, 2 * nm[..., 1] - 1, np.maximum(2 * nm[..., 2] - 1, 0.05)
    v = np.stack([x0 / z0 + fsx, y0_ / z0 + fsy, np.ones_like(x0)], -1)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    enc = np.stack([nm[..., 0], 0.5 + 0.5 * v[..., 1], 0.5 + 0.5 * v[..., 2], 0.5 + 0.5 * v[..., 0]], -1)
    out["NM"][changed] = np.clip(np.round(enc[changed] * 255), 0, 255).astype(np.uint8)
    rep["changed_texels"] = int(changed.sum())
    rep["tilt_deg_p99"] = round(float(np.percentile(np.degrees(np.arctan(np.hypot(sx, sy)))[np.abs(H) > 1e-4], 99)), 1)
    rep["sizes_mm"] = dict(knuckle_w=KNUCKLE_W, barrel_h=BARREL_H, split=[SPLIT_SIG, SPLIT_DEPTH], knuckle_seam=[KSEAM_SIG, KSEAM_DEPTH], pin_r=PIN_R)
    return out, rep


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


if __name__ == "__main__":
    OPT = {a[2:] for a in sys.argv[1:] if a.startswith("--")}
    CHOKER, COMBO = ROOT / "projects/harlequin-choker", ROOT / "projects/harlequin-choker-glove"
    targets = [(CHOKER / "art/textures", ""), (COMBO / "art/textures", "Choker_")]
    g, b = ll.read_glb(CHOKER / "art/mesh/HUM_F.glb")
    a = ll.mesh_arrays(g, b, g["meshes"][0])
    assert len(a["T"]) == 3936, len(a["T"])
    src = targets[0][0]
    pre = all(sha(src / f"{k}.png") == PRE[k] for k in PRE)
    maps = {k: np.array(Image.open(src / f"{k}.png").convert("RGBA")) for k in ("BM", "NM", "PM", "MSK")}
    if not pre:
        raise SystemExit("the Choker's maps are not tools/split_harlequin_choker.py's (already hinged, or changed since): "
                         "nothing written; rerun the split, or restore its maps, first")
    new, rep = paint(maps, a["POSITION"], a["NORMAL"], a["TEXCOORD_0"], a["T"])
    assert np.array_equal(new["MSK"], maps["MSK"])
    print(json.dumps(rep, indent=1))
    if "check" in OPT:
        sys.exit(0)
    for d, prefix in targets:
        for k in ("BM", "NM", "PM"):
            Image.fromarray(new[k], "RGBA").save(d / f"{prefix}{k}.png")
    rep["sha256"] = {k: sha(src / f"{k}.png") for k in ("BM", "NM", "PM", "MSK")}
    for d, prefix in targets:
        for k in ("BM", "NM", "PM", "MSK"):
            assert sha(d / f"{prefix}{k}.png") == rep["sha256"][k], (d, k)
    out = ROOT / "projects/harlequin/review/bt1-1058"
    out.mkdir(parents=True, exist_ok=True)
    (out / "hinges.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
