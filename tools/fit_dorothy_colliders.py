"""Fit Dorothy's cloth colliders to a body: tapered capsules down each arm and leg. Never saves the .blend.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/fit_dorothy_colliders.py -- [body=HUM_F] [pad=0] [limbs=arms,legs] [bulge_mm=]
      [out=projects/dorothy-outfit/art/cloth_collider.json]

Why (2026-11-19): on 1.0.0.9 the user saw the shoulder tails "clip inside the arms when the character moves
about". The game's cloth collides with bone capsules, and the HUM_F body's set has none on the arms
(docs/windows-workflow.md, "Cloth colliders"). Its leg capsules are 10-13 cm in radius, about 7 cm off the
skin at the knee, and whether they act on a mod's cloth was unknown. Dorothy's own set is therefore snug on
every limb a tail can meet, and it works the same whether it replaces the body's set or adds to it. (In game
the arm capsules work, 1.0.0.10; the thigh tails still stuck out in an upside-down L, and 1.0.0.11, without
the leg spheres, kept the L: the body's set adds to the visual's.)
- One sphere per joint (vanilla's form, the mummy HUM_F's arm capsules: shoulder, elbow, wrist), plus one at
  mid-thigh in place of the hip joint, which sits deep in the pelvis. Each sphere is named after its bone.
- The bones run off-centre in the limbs (the upper arm's bone is 20-28 mm under its outer skin, 45-50 mm
  from the inside), so a capsule on the bone line would stand out of one side. Each segment's centre line
  and radius are fitted instead: a least-squares circle through the skin in 10 slices across the segment,
  then a straight line through the slices' centres and radii, read at the spheres. A joint two segments
  share takes the mean of both.
- pad [mine, default 0 mm] adds to every radius. The fitted circle stands out of the flatter sides of a limb
  and sits inside the fuller ones, so the preview (tools/preview_dorothy_cloth.py) checks that the tails
  clear it at rest. Dorothy's art/cloth_collider.json uses pad=3, which the user approved after the preview:
  with no pad the shoulder tails still sank up to 4 mm into a raised arm; with 3 mm they cleared it.
- limbs [default arms,legs]: which capsules to write. Dorothy ships the arms only since 1.0.0.11
  (`pad=3 limbs=arms`): the HUM_F body's leg capsules act on a mod's cloth whatever the visual's own set says,
  so thigh-hugging tails can't be cloth (docs/validation.md). tools/bake_dorothy_thigh_tails.py drops the
  thigh tails against the legs (`pad=3 limbs=legs`) to shape them.
- body [default HUM_F]: the body in the open scene (`<body>_NKD_Body_A_Mesh`), whose glTF under
  reference/game/bodies/ gives the game's bone frames. Body Type 3 (2026-11-20) runs on dorothy-fs.blend with
  body=HUM_FS; its skeleton has no Shoulder_Twist bones, which the upper arm's skin owners then just lack.
  The gnome (GNO_F, 2026-11-21) runs on dorothy-gno.blend, the halfling (HFL_F, 2026-11-22) on dorothy-hfl.blend,
  the dwarf (DWR_F, 2026-11-23) on dorothy-dwr.blend.
- bulge_mm [default off]: grow a sphere until no skin in the end tenth of a capsule it ends stands further
  out of the capsule than this. Body Type 3's deltoid stood 11.6 mm out of its fitted shoulder sphere (Body
  Type 1's 5.5), and in the cloth preview the raised arm took the shoulder tails 4.7 mm in (stage E,
  2026-11-20). Dorothy's sets use bulge_mm=8 (art/cloth_collider.json) [mine: the smallest growth that cleared
  Body Type 3's raised arm in the preview, +3.6 mm]. Body Type 1's arm set meets it as fitted (its 5.5 mm
  shipped and keeps the tails out in game, 1.0.0.10), and so does the gnome's (her deltoid stands 4.2 mm out,
  gnome plan stage E). The halfling's stands 6.6 mm out and meets it as fitted too. In the preview her raised arm
  then takes the shoulder tails 3.0 mm in (4 vertices); bulge_mm=3 (+3.6 mm) clears it but flares the tails'
  ends at rest (halfling plan stage E).
  The dwarf's deltoid stands about 11.6 / 11.9 mm out, as Body Type 3's, so the rule grows her shoulder spheres
  3.6 / 3.9 mm (71.4 -> 75.0 mm). As fitted, her raised arm takes the tails 3.8 mm in (25 vertices); grown, it
  clears (dwarf plan stage E).
- out: written as the builder reads it, {"bodies": {body: {"spheres": [...]}}}. An existing file keeps its
  other bodies, so one file serves every body; its pad and limbs must then match.
Writes the spheres in the game's bone frames (tools/cloth_colliders.py), for the builder.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(r"C:\src\Outfits\tools")))
import cloth_colliders as cc  # noqa: E402

ROOT = Path(r"C:\src\Outfits")
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
PAD = float(opts.get("pad", 0)) / 1000
OUT = ROOT / opts.get("out", "projects/dorothy-outfit/art/cloth_collider.json")
LIMBS = opts.get("limbs", "arms,legs").split(",")
BULGE = float(opts["bulge_mm"]) / 1000 if "bulge_mm" in opts else None
assert set(LIMBS) <= {"arms", "legs"} and LIMBS, LIMBS
BODY_TYPE = opts.get("body", "HUM_F")
BODY_GLTF = ROOT / f"reference/game/bodies/{BODY_TYPE}/{BODY_TYPE}_NKD_Body_A.gltf"

rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{BODY_TYPE}_NKD_Body_A_Mesh"]
B = rig.data.bones
bones = cc.gltf_bones(BODY_GLTF)
for n in ("Shoulder_L", "Hip_L", "Wrist_R"):
    gap = cc.distance(cc.to_blender([bones[n][i][3] for i in range(3)]), rig.matrix_world @ B[n].head_local)
    assert gap < 1e-4, (n, gap)          # the glTF skeleton and the scene's armature agree

groups = {g.index: g.name for g in body.vertex_groups}
V = np.array([body.matrix_world @ v.co for v in body.data.vertices])
dom = np.array([groups[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in body.data.vertices])


def joint(name):
    return np.array(rig.matrix_world @ B[name].head_local)


def segment(a, b, owners, t_range):
    """Least-squares centre line and radius of the skin between joints a and b: (centre(t), radius(t))."""
    p, q = joint(a), joint(b)
    axis = q - p
    length = np.linalg.norm(axis)
    axis /= length
    u = np.cross(axis, [0.0, 0.0, 1.0] if abs(axis[2]) < 0.9 else [0.0, 1.0, 0.0])
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    rel = V[np.isin(dom, owners)] - p
    t = rel @ axis / length
    ts, cs, rs = [], [], []
    for lo in np.linspace(*t_range, 11)[:-1]:
        hi = lo + (t_range[1] - t_range[0]) / 10
        m = (t >= lo) & (t < hi)
        if m.sum() < 8:
            continue
        x, y = rel[m] @ u, rel[m] @ v
        # Kasa fit: x^2 + y^2 = 2 cx x + 2 cy y + k
        A = np.column_stack([2 * x, 2 * y, np.ones_like(x)])
        (cx, cy, k), *_ = np.linalg.lstsq(A, x * x + y * y, rcond=None)
        ts.append(t[m].mean())
        cs.append((cx, cy))
        rs.append(np.sqrt(k + cx * cx + cy * cy))
    ts, cs, rs = np.array(ts), np.array(cs), np.array(rs)
    # A slice that holds only part of the limb's ring fits a wider circle (Body Type 3's forearm, 2026-11-20: one
    # slice of 67 mm among 49-53, which fattened the elbow sphere by 8 mm). Slices further off the radius line
    # than 4 mm and 3x the median residual [mine] are dropped and the lines fitted again; Body Type 1 has none.
    res = np.abs(rs - np.polyval(np.polyfit(ts, rs, 1), ts))
    keep = res <= max(0.004, 3 * np.median(res))
    dropped = [round(float(r) * 1000, 1) for r in rs[~keep]]
    ts, cs, rs = ts[keep], cs[keep], rs[keep]
    fit_c = [np.polyfit(ts, cs[:, i], 1) for i in range(2)]
    fit_r = np.polyfit(ts, rs, 1)

    def at(tt):
        c = p + axis * length * tt + u * np.polyval(fit_c[0], tt) + v * np.polyval(fit_c[1], tt)
        return c, float(np.polyval(fit_r, tt))

    residual = float(np.sqrt(np.mean((rs - np.polyval(fit_r, ts)) ** 2)))
    return at, dict(slices=len(ts), radius_mm=[round(float(r) * 1000, 1) for r in rs],
                    radius_line_residual_mm=round(residual * 1000, 1), **({"dropped_mm": dropped} if dropped else {}))


def bulge(centre, radius, segs):
    """Grow spheres until no owned skin in a capsule's end tenth stands more than BULGE out of it: {name: mm}."""
    grown = {}
    for _ in range(10):
        worst = {}
        for a, b, owners in segs:
            if a not in centre or b not in centre:
                continue
            c1, c2 = centre[a], centre[b]
            ax = c2 - c1
            L = np.linalg.norm(ax)
            rel = V[np.isin(dom, owners)] - c1
            t = rel @ ax / (L * L)
            d = np.linalg.norm(rel - np.outer(t, ax), axis=1) - (radius[a] + (radius[b] - radius[a]) * t)
            for name, m in ((a, (t >= 0) & (t < 0.1)), (b, (t > 0.9) & (t <= 1))):
                if m.any():
                    worst[name] = max(worst.get(name, -1.0), float(d[m].max()))
        grow = {n: w - BULGE for n, w in worst.items() if w > BULGE + 1e-4}
        if not grow:
            break
        for n, g in grow.items():
            radius[n] += g
            grown[n] = grown.get(n, 0.0) + g
    return {n: round(g * 1000, 1) for n, g in grown.items()}


spheres, report = [], {}
for s in ("L", "R"):
    OWN = {"up": [f"Shoulder_{s}", f"Shoulder_{s}_Twist_01", f"Shoulder_{s}_Twist_02", f"Shoulder_Twist_{s}"],
           "fore": [f"Elbow_{s}", f"Elbow_Twist_{s}"], "thigh": [f"Hip_{s}", f"Hip_{s}_Twist_01", f"Hip_{s}_Twist_02"],
           "shin": [f"Knee_{s}"]}
    up = segment(f"Shoulder_{s}", f"Elbow_{s}", OWN["up"], (0.08, 0.95))
    fore = segment(f"Elbow_{s}", f"Wrist_{s}", OWN["fore"], (0.05, 0.92))
    thigh = segment(f"Hip_{s}", f"Knee_{s}", OWN["thigh"], (0.35, 0.95))
    shin = segment(f"Knee_{s}", f"Ankle_{s}", OWN["shin"], (0.05, 0.9))
    report.update({f"upper_arm_{s}": up[1], f"forearm_{s}": fore[1], f"thigh_{s}": thigh[1], f"shin_{s}": shin[1]})
    mid = 0.4                                   # the thigh's upper sphere: 40% down from the hip joint [mine]
    points = {}
    if "arms" in LIMBS:
        points.update({
            f"Shoulder_{s}": up[0](0.0),
            f"Elbow_{s}": tuple(np.mean([x, y], axis=0) for x, y in zip(up[0](1.0), fore[0](0.0))),
            f"Wrist_{s}": fore[0](1.0),
        })
    if "legs" in LIMBS:
        points.update({
            f"Hip_{s}_Twist_01": thigh[0](mid),
            f"Knee_{s}": tuple(np.mean([x, y], axis=0) for x, y in zip(thigh[0](1.0), shin[0](0.0))),
            f"Ankle_{s}": shin[0](1.0),
        })
    links = {f"Elbow_{s}": [f"Shoulder_{s}"], f"Wrist_{s}": [f"Elbow_{s}"],
             f"Knee_{s}": [f"Hip_{s}_Twist_01"], f"Ankle_{s}": [f"Knee_{s}"]}
    radius = {name: float(r) + PAD for name, (c, r) in points.items()}
    if BULGE is not None:
        report[f"bulge_grown_mm_{s}"] = bulge(
            {name: np.array(c, dtype=float) for name, (c, r) in points.items()}, radius,
            [(f"Shoulder_{s}", f"Elbow_{s}", OWN["up"]), (f"Elbow_{s}", f"Wrist_{s}", OWN["fore"]),
             (f"Hip_{s}_Twist_01", f"Knee_{s}", OWN["thigh"]), (f"Knee_{s}", f"Ankle_{s}", OWN["shin"])])
    for name, (c, r) in points.items():
        game = cc.to_game([float(x) for x in c])
        spheres.append({"name": name, "bone": name,
                        "position": [round(x, 6) for x in cc.local_position(name, game, bones)],
                        "radius": round(radius[name], 4), "links": links.get(name, [])})

doc = {
    "comment": f"Dorothy's cloth colliders ({', '.join(LIMBS)}), fitted to each body's NKD_Body_A by "
               "tools/fit_dorothy_colliders.py; positions in the game's bone frames (tools/cloth_colliders.py). "
               "The arm capsules keep the shoulder tails out of the arms in game (1.0.0.10); the HUM_F body's own "
               "leg capsules act on a mod's cloth too (1.0.0.11, docs/validation.md).",
    "pad_mm": PAD * 1000,
    **({"bulge_mm": BULGE * 1000} if BULGE is not None else {}),
    "limbs": LIMBS,
    "bodies": {},
}
if OUT.exists():                        # keep the other bodies' sets: one file serves every body
    old = json.loads(OUT.read_text(encoding="utf-8"))
    others = {k: v for k, v in old.get("bodies", {}).items() if k != BODY_TYPE}
    if others:
        assert (old.get("pad_mm"), old.get("limbs"), old.get("bulge_mm")) == (doc["pad_mm"], LIMBS, doc.get("bulge_mm")),             f"{OUT} holds {sorted(others)} with pad {old.get('pad_mm')} mm, limbs {old.get('limbs')}, bulge {old.get('bulge_mm')}"
    doc["comment"] = old.get("comment", doc["comment"])
    doc["bodies"] = old.get("bodies", {})
doc["bodies"][BODY_TYPE] = {"spheres": spheres}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes((json.dumps(doc, indent=1) + "\n").encode("utf-8"))
for sp in spheres:
    c = cc.to_blender(cc.centre(sp, bones))
    print(f"OUT {sp['name']:<18} r={sp['radius'] * 1000:5.1f} mm at {[round(x, 3) for x in c]} links {sp['links']}")
print("OUT fit", json.dumps(report))
print("OUT wrote", OUT)
