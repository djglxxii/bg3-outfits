"""Aerobics Instructor Outfit, stage 4: skin weights for the leotard item's pieces (HUM_F).

Run after create_aerobics_leotard.py and create_aerobics_belt.py, which rebuild their pieces and so drop the
weights:

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/skin_aerobics_leotard.py -- [--save]

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib; tools/skin_dorothy_outfit.py is the
model. Kinds:
- AER_Leotard lies on the skin and copies the body's weights at the nearest allowed skin point: never a triangle
  the arm bones mostly move (the straps and armholes read the shoulder top and ribcage, not the upper arm). Its
  turned edges (rim 3, facing 4) copy the leotard's own shell (shell 1, band 2) at the nearest point, as
  Dorothy's facings do: read off the skin, a facing slides against the shell over it in bends.
  SMOOTH lists where the shell bridges a crease and folds with the body's narrow blend there.
- AER_Belt follows the leotard (nearest point), as Dorothy's belt followed her shorts (shipped).
- AER_Buckle and AER_Slider are rigid on the belt's weights at their centre, and the belt under each blends to
  those weights (RIGID_BLEND).
Each vertex keeps at most four influences, weights under 0.01 dropped, normalized (skinlib.finish).
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
# --only=AER_Slider[,...]: weight only those pieces; their sources keep the weights they were saved with
ONLY = next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--only=")), None)
RIG = "Armature"
BODY = "HUM_F_NKD_Body_A_Mesh"
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")

# Laplacian smoothing of the copied body weights where the leotard bridges a crease (Primal Furs and Dorothy
# lesson: smooth a fitted shell only there): piece: (vertex test on rest position, iterations, factor).
def _leotard_smooth(p):
    """Where the shell bridges a crease. Without smoothing (2026-11-22) the back V over the seat cleft folded on
    itself in pelvis-twist (28 pairs), leg-back-25 (32) and through the run loop (up to 48), at x 0, y -0.08 to
    -0.10, z 0.96. Trials, all with the run loop every 0.1 s:
    - Dorothy's shorts zones (seat y < -0.03, crotch |x| < 0.04, groin): the seat cleared, but the gusset's edges
      left the inner thigh, which came through in stride (60 pairs, 0.7 mm) and the run (up to 72, 1.3 mm);
    - the seat alone: the edges stay on the thigh, but the back gusset folded where the zone ended (y -0.03), in
      stride (11) and the run (up to 35);
    - "seat-ext", the seat reaching forward over the back gusset to y -0.012, where its edges follow the crotch's
      ridge rather than the thigh's crease: the fold is gone; left are the gusset's edge touching the inner thigh by
      0.1-0.5 mm in stride, leg-side-35 and two run frames, and the front gusset's turned edge (facing and rim 1 mm
      under the band) crossing the band in three run frames (6-27 pairs). A thin centre strip at the front gusset
      as well (|x| < 8 mm) changed nothing.
    [zones mine]"""
    zones = {"seat": p.z < 1.03 and p.y < -0.03,
             "crotch": p.z < 0.99 and abs(p.x) < 0.04,
             "crotch-narrow": p.z < 0.97 and abs(p.x) < 0.015,
             "groin": p.z < 1.01 and p.y > 0 and abs(p.x) < 0.06,
             "seat-ext": p.z < 1.03 and p.y < -0.012,
             "crotch-mid": p.z < 0.97 and abs(p.x) < 0.008}
    return any(zones[z] for z in ZONES)


# --zones=a,b: trials of the smoothing zones above.
ZONES = next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--zones=")), ["seat-ext"])
SMOOTH = {"AER_Leotard": (_leotard_smooth, 10, 0.5)}
# The front panel is not smoothed. The user saw "odd lumpiness in the abdominal area" in the run-0.80 review render
# (2026-11-22). It was Blender's shading: the render recomputed the posed normals from the bent faces, and those
# differed from the game's skinned normals by up to 33 deg (p95 10). Drawn with the game's normals, the panel and the
# vanilla body both shade smoothly. A Gaussian smoothing of the front's weights (12-30 mm) reduced the lumps by 12%
# at best. Evidence: .claude/skills/bg3-outfit-blender/references/skinning.md, "Test in poses".
# Trims copy the piece's own shell: piece: (trim region tags, shell region tags) (create_aerobics_leotard.py REGION).
TRIM_FOLLOWS_SHELL = {"AER_Leotard": ({3, 4}, {1, 2})}

# name: (kind, source). Order matters: a piece's source is bound before it.
PIECES = {
    "AER_Leotard": ("body", None),
    "AER_Belt": ("follow", ["AER_Leotard"]),
    "AER_Buckle": ("rigid", "AER_Belt"),
    "AER_Slider": ("follow", ["AER_Belt", "AER_Leotard"]),
}
# Rigid parts on the belt move as one, on the belt's weights at their centre, and the belt under them takes the same
# weights (skinning.md: rigid parts that touch need the same weights): fully within the first |x| of the part's
# centre, the belt's own from the second, on the part's side (front y > 0, back y < 0). Each following the belt per
# vertex, the buckle's frame and panel (0.38 mm apart) crossed in bend-forward-36 and the run (8-10 pairs), and the
# slider touched the belt in bend-back-24 (12) (first run, 2026-11-22). The buckle spans |x| 11 mm, the slider 10
# [blend widths mine].
RIGID_BLEND = {"AER_Buckle": (0.012, 0.022), "AER_Slider": (0.011, 0.020)}

rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
BW = sl.vertex_weights(body)
BV = sl.world_verts(body)


def share(i, bones):
    return sum(x for b, x in BW[i].items() if b.startswith(bones))


SKIN = sl.SkinSource(body, lambda tri, c: max(share(i, ARM_BONES) for i in tri.vertices) < 0.5, BW, BV)


class Union:
    """Nearest point over several bound pieces: their weights there, and the distance."""

    def __init__(self, names):
        self.parts = [sl.SkinSource(bpy.data.objects[n], weights=results.get(n)) for n in names]

    def nearest(self, p):
        best = None
        for s in self.parts:
            q, _, k, d = s.tree.find_nearest(p)
            if best is None or d < best[0]:
                best = (d, sl.interp(q, s.tris[k], s.verts, s.weights))
        return best


def smooth_weights(obj, weights, test, iters, alpha):
    """Laplacian smoothing over the mesh's edges for the vertices whose rest position passes test."""
    V = sl.world_verts(obj)
    nb = [[] for _ in V]
    for e in obj.data.edges:
        a, b = e.vertices
        nb[a].append(b)
        nb[b].append(a)
    sel = [i for i, p in enumerate(V) if test(p) and nb[i]]
    w = list(weights)
    for _ in range(iters):
        new = {}
        for i in sel:
            avg = {}
            for j in nb[i]:
                sl.add(avg, w[j], 1.0 / len(nb[i]))
            new[i] = sl.add(sl.add({}, w[i], 1.0 - alpha), avg, alpha)
        for i, x in new.items():
            w[i] = x
    print(f"OUT {obj.name}: {len(sel)} vertices smoothed ({iters} passes)")
    return [sl.finish(x) for x in w]


def region_verts(obj, tags):
    tag = obj.data.attributes["AER_Region"]
    out = set()
    for poly, t in zip(obj.data.polygons, tag.data):
        if t.value in tags:
            out |= set(poly.vertices)
    return out


def trim_follows_shell(obj, weights, trim_tags, shell_tags):
    """Vertices only on trim faces copy the shell faces' weights at the nearest shell point."""
    V = sl.world_verts(obj)
    shell = region_verts(obj, shell_tags)
    trim = region_verts(obj, trim_tags) - shell
    tag = obj.data.attributes["AER_Region"]
    src = sl.SkinSource(obj, keep=lambda t, c: tag.data[t.polygon_index].value in shell_tags, weights=weights, verts=V)
    out = list(weights)
    for i in trim:
        out[i] = sl.finish(src.weights_at(V[i]))
    print(f"OUT {obj.name}: {len(trim)} trim vertices follow the shell")
    return out


if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
results = {}
for name, (kind, src) in PIECES.items():
    if ONLY and name not in ONLY:
        continue
    obj = bpy.data.objects[name]
    V = sl.world_verts(obj)
    if kind == "body":
        w = [sl.finish(SKIN.weights_at(p)) for p in V]
        if name in SMOOTH:
            w = smooth_weights(obj, w, *SMOOTH[name])
        if name in TRIM_FOLLOWS_SHELL:
            w = trim_follows_shell(obj, w, *TRIM_FOLLOWS_SHELL[name])
    elif kind == "follow":
        u = Union(src)
        w = [sl.finish(u.nearest(p)[1]) for p in V]
    else:                                        # rigid on the belt; the belt under it blends to its weights
        centre = sum(V, Vector()) / len(V)
        wc = sl.finish(Union([src]).nearest(centre)[1])
        w = [dict(wc) for _ in V]
        under = bpy.data.objects[src]
        UV_ = sl.world_verts(under)
        d0, d1 = RIGID_BLEND[name]
        wu, blended = list(results[src]), 0
        for i, q in enumerate(UV_):
            if q.y * centre.y <= 0:
                continue
            t = sl.smooth((abs(q.x - centre.x) - d0) / (d1 - d0))
            if t < 1:
                wu[i] = sl.finish(sl.add(sl.add({}, wc, 1.0 - t), wu[i], t))
                blended += 1
        results[src] = wu
        sl.bind(under, rig, wu)
        print(f"OUT {name}: rigid on {src}'s weights at its centre {({b: round(x, 3) for b, x in wc.items()})}; "
              f"{blended} {src} vertices blended to them")
    results[name] = w
    sl.bind(obj, rig, w)
    print("OUT", sl.summary(obj, w)[:300])

if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
