"""Fit Dorothy's cloth colliders to the HUM_F body: tapered capsules down each arm and leg. Never saves.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/fit_dorothy_colliders.py -- [pad=0] [limbs=arms,legs]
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
assert set(LIMBS) <= {"arms", "legs"} and LIMBS, LIMBS
BODY_GLTF = ROOT / "reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf"

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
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
    fit_c = [np.polyfit(ts, cs[:, i], 1) for i in range(2)]
    fit_r = np.polyfit(ts, rs, 1)

    def at(tt):
        c = p + axis * length * tt + u * np.polyval(fit_c[0], tt) + v * np.polyval(fit_c[1], tt)
        return c, float(np.polyval(fit_r, tt))

    residual = float(np.sqrt(np.mean((rs - np.polyval(fit_r, ts)) ** 2)))
    return at, dict(slices=len(ts), radius_mm=[round(float(r) * 1000, 1) for r in rs],
                    radius_line_residual_mm=round(residual * 1000, 1))


spheres, report = [], {}
for s in ("L", "R"):
    up = segment(f"Shoulder_{s}", f"Elbow_{s}",
                 [f"Shoulder_{s}", f"Shoulder_{s}_Twist_01", f"Shoulder_{s}_Twist_02", f"Shoulder_Twist_{s}"], (0.08, 0.95))
    fore = segment(f"Elbow_{s}", f"Wrist_{s}", [f"Elbow_{s}", f"Elbow_Twist_{s}"], (0.05, 0.92))
    thigh = segment(f"Hip_{s}", f"Knee_{s}", [f"Hip_{s}", f"Hip_{s}_Twist_01", f"Hip_{s}_Twist_02"], (0.35, 0.95))
    shin = segment(f"Knee_{s}", f"Ankle_{s}", [f"Knee_{s}"], (0.05, 0.9))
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
    for name, (c, r) in points.items():
        game = cc.to_game([float(x) for x in c])
        spheres.append({"name": name, "bone": name,
                        "position": [round(x, 6) for x in cc.local_position(name, game, bones)],
                        "radius": round(float(r) + PAD, 4), "links": links.get(name, [])})

doc = {
    "comment": f"Dorothy's cloth colliders ({', '.join(LIMBS)}), fitted to HUM_F_NKD_Body_A by "
               "tools/fit_dorothy_colliders.py; positions in the game's bone frames (tools/cloth_colliders.py). "
               "The arm capsules keep the shoulder tails out of the arms in game (1.0.0.10); the HUM_F body's own "
               "leg capsules act on a mod's cloth too (1.0.0.11, docs/validation.md).",
    "pad_mm": PAD * 1000,
    "limbs": LIMBS,
    "bodies": {"HUM_F": {"spheres": spheres}},
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes((json.dumps(doc, indent=1) + "\n").encode("utf-8"))
for sp in spheres:
    c = cc.to_blender(cc.centre(sp, bones))
    print(f"OUT {sp['name']:<18} r={sp['radius'] * 1000:5.1f} mm at {[round(x, 3) for x in c]} links {sp['links']}")
print("OUT fit", json.dumps(report))
print("OUT wrote", OUT)
