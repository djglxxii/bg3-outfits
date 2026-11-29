"""Mosh Pit Wraps and Glove, stage 3 step 1: the two narrow thigh tapes and the right crossed wrap (HUM_F, underwear
slot, projects/mosh-pit-wraps; plan 4.3, 5.2, 6).

What the references give, and what this script takes (heights h over the bare sole, cm; z = h - 6.8 mm):
- Right narrow tape 1.6 cm wide, left 1.3, both 0.8 mm thick [spec]. Each makes one pass with a hidden overlap at the
  rear inner thigh [spec]: modelled as a closed ring, its seam there.
- Right crossed wrap: one 4.8 cm strip in two passes, 1.2 mm thick [spec]. The upward-running pass (high at the inner
  thigh) lies over the other where they cross [spec; image 11].
- Where they sit: the turnaround (image 03), not the spec's heights. The spec read them off diagram 01's front view,
  and diagram 01 puts them up to 5 cm lower than the turnaround draws them, as it did the pocket bags (the user, of the
  bags: "make them match closer to the reference model"). Each piece is a ring whose centre line is
  z(phi) = c + a cos(phi) + b sin(phi) (+ d cos 2 phi when its four heights need it), fitted to the turnaround's front
  and back views: the tapes' mid-lines column by column (rms 0.15 and 0.25 cm); the wrap's passes to the views' top
  and bottom outlines, robustly (mean error 0.57 cm), each pass's span widened by its slope. Centre heights:
                   outer  front  inner  back
    right tape     86.8   86.2   85.0   85.6     spec 88.9, 86.9, 84.9, 86.9
    left tape      81.2   80.0   80.7   81.8     spec 81.4, 79.4, 77.5, 79.4: the turnaround's is level side to side
    wrap, over     75.2   77.4   80.0   77.8     spec 71.7, -, 77.6, -
    wrap, under    77.1   74.6   71.8   74.3     spec 73.6, -, 66.6, -
  The passes' centre lines cross 56 degrees in front of the outer side and 47 behind it; their outlines cross across
  the front of the thigh, the X of image 11 and the turnaround.
  Shown beside the spec's heights and the turnaround (review/stage3a-thighs-vs-turnaround.png), the user picked the
  fit, 2026-11-28: "Let's go with B".
- 2 mm off the skin [plan 5.2]; the pass over sits 0.3 mm off the pass under, 2.7 mm across the overlap [spec "~0.25
  cm across the overlap"; 0.3 mm is the least that clears the triangles, ml.limb_band].

Method: meshlib's bands round a limb (ml.limb_band): rays from a vertical axis through the thigh find the skin at
96 angles round it and every 1.5 mm up it; the inner face is that field plus the gap, smoothed without dropping below
it; a stadium section is swept round. Phi is 0 at the outer side and 90 degrees at the front, on both legs. Seams sit
at the rear inner thigh (225 degrees).

Objects (collection MP_Wraps, material MP_Wraps, face attribute MP_Region):
  MP_ThighTapes  right tape 80, left tape 81
  MP_CrossWrap   pass under 82, pass over 83

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_thigh_wraps.py -- [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = ml.MM
H0 = 6.8 * MM                                   # the bare sole under z 0 (diagram heights are over it)
COLL, MAT, ATTR = "MP_Wraps", "MP_Wraps", "MP_Region"
REGIONS = dict(tape_r=80, tape_l=81, wrap_under=82, wrap_over=83)
REPORT = ROOT / "projects/mosh-pit-wraps/review/stage3a-thighs.json"
GAP = 2.0 * MM                                  # plan 5.2
N = 96                                          # segments round each band: 5 mm on the thigh [mine]
SEAM = math.radians(225)                        # the rear inner thigh [spec: the tapes' hidden overlap]
z_of = lambda h_cm: h_cm * 10 * MM - H0        # noqa: E731


def ring(outer, front, inner, back):
    """A ring's centre line through its centre heights (cm) at the outer side, front, inner side and back:
    z(phi) = c + a cos(phi) + b sin(phi) + d cos(2 phi), phi 0 outer, 90 degrees front (d = 0 for a flat ring)."""
    o, f, i, k = (z_of(v) for v in (outer, front, inner, back))
    a, b = (o - i) / 2, (f - k) / 2
    c, d = (o + i + f + k) / 4, ((o + i) - (f + k)) / 4
    return lambda phi: c + a * math.cos(phi) + b * math.sin(phi) + d * math.cos(2 * phi)


TAPE_R_W, TAPE_L_W, TAPE_T = 16 * MM, 13 * MM, 0.8 * MM
WRAP_W, WRAP_T = 48 * MM, 1.2 * MM
# centre heights (cm), fitted to the turnaround: outer, front, inner, back
FIT = dict(tape_r=(86.8, 86.2, 85.0, 85.6), tape_l=(81.2, 80.0, 80.7, 81.8),
           over=(75.2, 77.4, 80.0, 77.8), under=(77.1, 74.6, 71.8, 74.3))

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BODY_V, BODY_F = ml.world_mesh(body, triangles=True)
BODY_TREE = ml.tree(BODY_V, BODY_F)


def thigh_axis(side):
    """A vertical axis through the thigh: the mean centre of its sections' hulls from z 0.64 to 0.86 (side -1 her
    right, +1 her left)."""
    secs = ml.BodySections(body)
    cs = []
    for z in np.arange(0.64, 0.861, 0.02):
        p = secs.section(z)
        p = p[p[:, 0] * side > 0.012]                # this leg only: clear of the midline
        cs.append(ml.poly_centroid(ml.hull2d(p[:, :2])))
    c = np.mean(cs, axis=0)
    return (float(c[0]), float(c[1]), 0.0), np.array(cs)


def band(side, centre, width, thick, tag, rows, over=None):
    origin, _ = thigh_axis(side)
    return ml.limb_band(BODY_TREE, origin, (0, 0, 1), (side, 0, 0), (0, 1, 0), centre, width, thick, GAP, n=N,
                        rows=rows, arc=2, over=over, tag=tag, phi0=SEAM)


axis_r, secs_r = thigh_axis(-1)
axis_l, secs_l = thigh_axis(1)
tape_r = band(-1, ring(*FIT["tape_r"]), TAPE_R_W, TAPE_T, REGIONS["tape_r"], rows=4)
tape_l = band(1, ring(*FIT["tape_l"]), TAPE_L_W, TAPE_T, REGIONS["tape_l"], rows=4)
under = band(-1, ring(*FIT["under"]), WRAP_W, WRAP_T, REGIONS["wrap_under"], rows=10)
over = band(-1, ring(*FIT["over"]), WRAP_W, WRAP_T, REGIONS["wrap_over"], rows=10, over=under)

tapes = ml.Part()
tapes.extend(tape_r["part"])
tapes.extend(tape_l["part"])
wrap = ml.Part()
wrap.extend(under["part"])
wrap.extend(over["part"])
tris = {}
for name, part in (("MP_ThighTapes", tapes), ("MP_CrossWrap", wrap)):
    _, tris[name] = ml.make_object(name, part, COLL, MAT, tag_attr=ATTR)


# ------------------------------------------------------------------------------------------------ checks
def crossing_angles(a, b):
    """Angles (degrees, phi) where two bands' centre lines cross."""
    d = a["c"] - b["c"]
    out = []
    for i in range(len(d)):
        j = (i + 1) % len(d)
        if d[i] == 0 or d[i] * d[j] < 0:
            f = d[i] / (d[i] - d[j])
            out.append(round(math.degrees(a["phis"][i] + f * (a["phis"][j] - a["phis"][i])) % 360, 1))
    return sorted(out)


def side_heights(b):
    """Centre-line heights over the bare sole (cm) at the outer side, front, inner side and back."""
    out = {}
    for name, deg in (("outer", 0), ("front", 90), ("inner", 180), ("back", 270)):
        phi = math.radians(deg)
        k = int(round(((phi - SEAM) % (2 * math.pi)) / (2 * math.pi / N))) % N
        out[name] = round((b["c"][k] + H0) / MM / 10, 2)
    return out


def offsets(obj_name):
    """The pieces' signed offsets from the skin (mm): smallest, and how many vertices are inside."""
    obj = bpy.data.objects[obj_name]
    V, _ = ml.world_mesh(obj)
    off = ml.skin_offsets(V, BODY_TREE)
    return round(float(off.min()), 2), int((off < 0).sum())


meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ("MP_ThighTapes", "MP_CrossWrap")}
own, pairs = ml.crossings(meshes)
top = [o.name for o in bpy.data.collections["MP_Top"].all_objects if o.type == "MESH"]
boots = [o.name for o in bpy.data.collections["MP_Boots"].all_objects if o.type == "MESH"]
others = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in top + boots}
_, with_others = ml.crossings({**meshes, **others}, against=top + boots)
with_others = {f"{a}|{b}": n for (a, b), n in with_others.items() if a in meshes}
report = {
    "stage": "3a (thigh tapes and crossed wrap)",
    "axes_xy_m": {"right": [round(v, 4) for v in axis_r[:2]], "left": [round(v, 4) for v in axis_l[:2]],
                  "section_centres_spread_mm": {"right": round(float(np.ptp(secs_r, axis=0).max() / MM), 1),
                                                "left": round(float(np.ptp(secs_l, axis=0).max() / MM), 1)}},
    "gap_mm": GAP / MM,
    "centre_heights_cm": {"tape_r": side_heights(tape_r), "tape_l": side_heights(tape_l),
                          "wrap_under": side_heights(under), "wrap_over": side_heights(over)},
    "wrap_crossings_deg": crossing_angles(over, under),
    "axial_span_mm": {k: [round(float(b["width"] * b["stretch"].min() / MM), 1),
                          round(float(b["width"] * b["stretch"].max() / MM), 1)]
                      for k, b in (("tape_r", tape_r), ("tape_l", tape_l), ("wrap_under", under), ("wrap_over", over))},
    "skin_offset_min_mm": {n: offsets(n)[0] for n in meshes},
    "vertices_inside_skin": {n: offsets(n)[1] for n in meshes},
    "crossings": {"self": own, "between": {f"{a}|{b}": n for (a, b), n in pairs.items()},
                  "with_top_and_boots": with_others},
    "triangles": tris,
}
print("OUT", json.dumps(report))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved the workbench")
