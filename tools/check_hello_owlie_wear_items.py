"""Hello Owlie shorts, top and boots painted-wear trial (2026-12-11): texel checks of a trial map set against the
options-off maps.

  python tools/check_hello_owlie_wear_items.py --item=top|boots --trial=<dir> --base=<dir> --features=<wear_features.npz>
      [--art=<art/textures dir>] [--json=<out>]

Reports: sha256 of the four maps in each folder; MSK identical or not; per map the max texel difference on the baked
texels outside the worn groups (it must be 0), and per material inside and outside the groups (fur, pom-poms, shells,
cord, sole, metal, hearts, mascot art, fringe, the badge's lettering: each must be 0); the share of texels changed inside
the groups. features: tools/texture_hello_owlie.py --wear-prep's wear_features.npz (idx, wgrp, mat, badge). Pillow +
numpy, outside Blender."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
trial, base = Path(opt["trial"]), Path(opt["base"])
z = np.load(opt["features"])
idx, wgrp, mat = z["idx"], z["wgrp"], z["mat"]
badge = z["badge"] if "badge" in z else np.zeros(len(idx), bool)
rep = dict(item=opt["item"], sha256={}, maps={})


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


for d_, nm_ in ((trial, "trial"), (base, "base")) + (((Path(opt["art"]), "art"),) if "art" in opt else ()):
    rep["sha256"][nm_] = {k: sha(d_ / f"{k}.png")[:16] for k in ("BM", "NM", "PM", "MSK")}
rep["msk_identical_to_base"] = rep["sha256"]["trial"]["MSK"] == rep["sha256"]["base"]["MSK"]
worn = wgrp > 0
for k in ("BM", "NM", "PM", "MSK"):
    A = np.asarray(Image.open(trial / f"{k}.png")).astype(np.int16)
    Bm = np.asarray(Image.open(base / f"{k}.png")).astype(np.int16)
    A, Bm = (A[..., None] if A.ndim == 2 else A), (Bm[..., None] if Bm.ndim == 2 else Bm)
    full = np.abs(A - Bm).max(-1)[::-1]                          # texlib's atlas rows run from the bottom (load_png)
    d = full.ravel()[idx]
    r = dict(max_outside_groups=int(d[~worn].max()) if (~worn).any() else 0,
             changed_share_inside=round(float((d[worn] > 0).mean()), 3) if worn.any() else 0.0,
             max_inside=int(d[worn].max()) if worn.any() else 0,
             by_material={m: int(d[mat == m].max()) for m in sorted(set(mat.tolist())) if (mat == m).any()},
             badge_lettering_max=int(d[badge].max()) if badge.any() else None)
    # every pixel of the atlas (gutters too) outside a 30 px band round the worn texels
    near = np.zeros(full.shape, bool)
    near.ravel()[idx[worn]] = True
    for _ in range(30):
        n2 = near.copy()
        n2[1:] |= near[:-1]
        n2[:-1] |= near[1:]
        n2[:, 1:] |= near[:, :-1]
        n2[:, :-1] |= near[:, 1:]
        near = n2
    r["max_atlas_outside_30px_of_groups"] = int(full[~near].max())
    rep["maps"][k] = r
    print(k, json.dumps(r), flush=True)
print("sha256", json.dumps(rep["sha256"]), "MSK identical:", rep["msk_identical_to_base"])
if "json" in opt:
    Path(opt["json"]).write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
