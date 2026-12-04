"""Pop Princess Peekaboo test (2026-12-03): UVs for the hiked-skirt test pieces, on the Peekaboo item's own atlas, so
the test items wear its maps unchanged (projects/pop-princess-clothes/art/textures).

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/uv_pop_princess_skirt_hike.py -- [--save]

Run after tools/create_pop_princess_skirt_hike.py and the weights (tools/skin_pop_princess_clothes.py --only=skirt).
- The skirts (PP_SkirtHike960, PP_SkirtHike990) are PP_Skirt's vertices and faces with the rows below the seam moved, so
  they take PP_Skirt's UVs and PP_UVGroup loop for loop. The pleats' paint is squeezed up the back by the hem's share of
  the length (printed per skirt); the waistband, the maker's badge and the front are as passed.
- The briefs (PP_BriefsHike): the faces PP_Briefs has take its UVs (matched by their corners' positions: the same Larian
  vertices); the restored back strip, which sinks into the cleft, is projected flat from behind (x across, z up: Larian's
  own UVs for it are mirrored at the centre line, so half of them wound the other way) and shrunk into the middle of the
  UVs of the thong's back beside its base, turned to their winding. It overlaps that white island on purpose
  (an overlap only warns at export).
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
GROUPS = ["front", "back", "sleeve", "band", "hem", "waistband", "pleats", "lining", "skirt_edge", "briefs"]  # uv_pop_princess_clothes.py
SKIRTS = ("PP_SkirtHike960", "PP_SkirtHike990")
SHRINK = 0.5                       # the strip's patch: at most this share of its neighbours' UV spread [mine]
REPORT = ROOT / "projects/pop-princess/review/stage5-skirt-hike-uv.json"
rep = {}


def uvs(me):
    a = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", a)
    return a.reshape(-1, 2)


def group_attr(me):
    return me.attributes.get("PP_UVGroup") or me.attributes.new("PP_UVGroup", "INT", "FACE")


# ---- the skirts: PP_Skirt's UVs, loop for loop
src = bpy.data.objects["PP_Skirt"].data
src_uv = uvs(src)
src_g = [0] * len(src.polygons)
src.attributes["PP_UVGroup"].data.foreach_get("value", src_g)
for name in SKIRTS:
    me = bpy.data.objects[name].data
    assert [tuple(p.vertices) for p in me.polygons] == [tuple(p.vertices) for p in src.polygons], f"{name}: not PP_Skirt's faces"
    me.uv_layers.active.data.foreach_set("uv", src_uv.ravel())
    group_attr(me).data.foreach_set("value", src_g)
    # how much the paint is squeezed: 3D length over UV length of the pleats at the centre back, against PP_Skirt
    P0 = np.array([tuple(v.co) for v in src.vertices])
    P1 = np.array([tuple(v.co) for v in me.vertices])
    back = [p.index for p in me.polygons if GROUPS[src_g[p.index]] == "pleats" and P0[list(p.vertices)].mean(0)[1] < -0.10
            and abs(P0[list(p.vertices)].mean(0)[0]) < 0.03]
    h0 = np.ptp(np.concatenate([P0[list(src.polygons[f].vertices), 2] for f in back]))
    h1 = np.ptp(np.concatenate([P1[list(me.polygons[f].vertices), 2] for f in back]))
    rep[name] = dict(faces=len(me.polygons), centre_back_squeeze=round(float(h1 / h0), 3))
    print(f"OUT {name}: PP_Skirt's UVs; at the centre back the pleats' paint is drawn over {h1 / h0:.2f} of its length")

# ---- the briefs
b0, b1 = bpy.data.objects["PP_Briefs"].data, bpy.data.objects["PP_BriefsHike"].data
uv0, uv1 = uvs(b0), uvs(b1)                   # uv1: Larian's own layout, as the create script kept it
g0 = [0] * len(b0.polygons)
b0.attributes["PP_UVGroup"].data.foreach_get("value", g0)
V0 = np.array([tuple(v.co) for v in b0.vertices])
V1 = np.array([tuple(v.co) for v in b1.vertices])


def key(V, p):
    return tuple(sorted(tuple(np.round(V[i], 5)) for i in p.vertices))


faces0 = {key(V0, p): p for p in b0.polygons}
new_uv = uv1.copy()
groups = [GROUPS.index("briefs")] * len(b1.polygons)
matched, strip = [], []
for p in b1.polygons:
    q = faces0.get(key(V1, p))
    if q is None:
        strip.append(p)
        continue
    matched.append(p)
    groups[p.index] = g0[q.index]
    at = {tuple(np.round(V0[b0.loops[li].vertex_index], 5)): li for li in q.loop_indices}
    for li in p.loop_indices:
        new_uv[li] = uv0[at[tuple(np.round(V1[b1.loops[li].vertex_index], 5))]]
assert len(matched) == len(b0.polygons), f"{len(matched)} of PP_Briefs' {len(b0.polygons)} faces found"


def signed(uv, p):
    a, b, c = (uv[li] for li in list(p.loop_indices)[:3])
    return (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])


s_loops = [li for p in strip for li in p.loop_indices]
base = V1[[b1.loops[li].vertex_index for li in s_loops]]
low = base[np.argmin(base[:, 2])]
near = sorted(matched, key=lambda p: np.linalg.norm(V1[list(p.vertices)].mean(0) - low))[:8]
n_loops = [li for p in near for li in p.loop_indices]
c = new_uv[n_loops].mean(0)
spread = np.ptp(new_uv[n_loops], axis=0).min()
L = base[:, [0, 2]].copy()                   # the strip seen from behind: x across, z up
cL = L.mean(0)
k = SHRINK * spread / max(np.ptp(L, axis=0).max(), 1e-9)
proj = uv1.copy()
proj[s_loops] = L
flip = np.sign(np.median([signed(new_uv, p) for p in matched])) != np.sign(np.median([signed(proj, p) for p in strip]))
for li, q in zip(s_loops, L):
    d = (q - cL) * k
    if flip:
        d[0] = -d[0]
    new_uv[li] = c + d
b1.uv_layers.active.data.foreach_set("uv", new_uv.ravel())
group_attr(b1).data.foreach_set("value", groups)
rep["PP_BriefsHike"] = dict(faces=len(b1.polygons), matched=len(matched), strip=len(strip), strip_scale=round(float(k), 3),
                            mirrored=bool(flip), patch_centre=[round(float(x), 4) for x in c])
print(f"OUT PP_BriefsHike: {len(matched)} faces with PP_Briefs' UVs, {len(strip)} strip faces in a patch at "
      f"({c[0]:.4f}, {c[1]:.4f}), {k:.3f} UV a metre, mirrored {flip}")

# ---- the gate: winding against the majority, folded islands
for name in (*SKIRTS, "PP_BriefsHike"):
    o = bpy.data.objects[name]
    w = ul.uv_winding(o, side=lambda cc: True)
    rep[name]["wound_against_majority"] = int(w)
    print(f"OUT {name}: {w} triangles wound against the majority")
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
