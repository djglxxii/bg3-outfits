"""Mosh Pit Wraps and Glove, stage 3 step 3: the striped wrap on the left arm (HUM_F, underwear slot,
projects/mosh-pit-wraps; plan 4.3, 5.2, 6). Runs after create_mosh_pit_forearm_strap.py (saved).

What the references give, and what this script takes:
- Two thin cloth strips, nearly black and dirty ivory, wound together round the arm from the low upper arm, past the
  elbow, to under the bracer: 8 dark and 7 ivory crossings, the last dark one partly under the bracer, each 1.6-2.2 cm
  of arm, no skin between them, the overlaps toward the outside and slightly raised, the ends tucked under [spec item
  7; images 10, 18]. 1.2 mm thick [spec].
- Where, along the arm (the turnaround's left arm straightened, fingertip to fingertip, as for the strap): the top 13 cm
  above the elbow joint; crossings every 2.0 cm (a 4 cm pitch: 13 crossings over 26 cm); the bracer's top 13.2 cm below
  the joint. The bottom 15.7 cm below the joint, under the bracer [spec: "about two thirds elbow to wrist"].
- The crossings lie level in the turnaround's front, back and outer views and in image 18's front; image 18's side view
  slants them. A wound strip has to rise somewhere, so each turn's rise gathers on the arm's inner side, at the edge
  the front and back views see (silhouette_in), out of both [mine: weight exp(kappa cos), kappa 4: the front gets 0.09
  of an even helix's slope, the inner side 4.8]. Kappa 2 (0.65 at the front) tilted the front's bands about 10 degrees;
  kappa 6 is steep enough there that the strips cross. Shown A (kappa 2) and B (kappa 4), the user, 2026-11-28: "I
  can't tell much of a difference. You choose which you feel makes sense"; B [mine: it matches the turnaround].
- The top is one level dark turn 2.2 cm wide [the turnaround's top dark band] over the strips' ends: a wrap is finished
  with a level turn, and it keeps the top edge level and dark all round, as image 10 draws it. Below it at the front the
  ivory strip shows its full width [the turnaround].
- Each strip 2.4 cm wide, 2.0 showing and 0.4 lapped under the next crossing [mine; 2.0 from the turnaround]; at
  least 2 mm lapped over the elbow's back, where the surface runs longer than the arm's centre (limb_wrap min_lap). 2 mm
  off the skin [plan 5.2]; each crossing's lower edge 0.3 mm over the one below, ramping down over up to 5 mm [mine].
- 48 sections a turn and 6 rows across a strip [mine]: 27,684 triangles, against 36,900 at 64 a turn with no difference
  in the close views (2026-11-28); 4 rows cross where the strips slant.

Method: a frame along the arm's centre curve through the elbow (ml.limb_axis: the skin's section centroids, smoothed),
and the strips wound in it (ml.limb_wrap: a radius field off the skin, the strips as helices of true width, each
crossing lifted over the one below). The level top turn is a band in the same frame lying over them (ml.limb_band,
`under`). t runs along the arm from the elbow joint, positive toward the shoulder.

Objects (collection MP_Wraps, material MP_Wraps, face attribute MP_Region):
  MP_ArmWrap  dark strip 89, ivory strip 90, top turn 91

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_arm_wrap.py -- [--kappa=4] [--n=48] [--rows=6] [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = ml.MM
COLL, MAT, ATTR = "MP_Wraps", "MP_Wraps", "MP_Region"
REGIONS = dict(dark=89, ivory=90, top=91)
REPORT = ROOT / "projects/mosh-pit-wraps/review/stage3c-arm-wrap.json"

# ------------------------------------------------------------------------------------------------ design
T_TOP, T_BOT = 130 * MM, -157 * MM              # along the arm from the elbow joint [turnaround]; [spec]
PITCH = 40 * MM                                 # one turn of both strips [turnaround]
STRIP_W, STRIP_T = 24 * MM, 1.2 * MM            # [mine: 20 showing + 4 lapped]; [spec]
RING_W, RING_T = 22 * MM, 1.2 * MM              # the level top turn [turnaround]; [spec]
CLIP_TOP = T_TOP - 8 * MM                       # the strips end under the top turn [mine]
GAP, OVER_GAP, RAMP = 2.0 * MM, 0.3 * MM, 5 * MM
KAPPA = float(OPT.get("kappa", 4.0))
N, ROWS = int(OPT.get("n", 48)), int(OPT.get("rows", 6))   # sections a turn, rows across a strip [mine]

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
J = {b: rig.matrix_world @ rig.data.bones[b].head_local for b in ("Wrist_L", "Elbow_L", "Shoulder_L")}
BODY_V, BODY_F = ml.world_mesh(body, triangles=True)
BODY_TREE = ml.tree(BODY_V, BODY_F)
FRAME, AXIS_INFO = ml.limb_axis(BODY_TREE, (J["Wrist_L"], J["Elbow_L"], J["Shoulder_L"]), T_BOT - 45 * MM,
                                T_TOP + 45 * MM, zero=1)


def phi_of(direction, t):
    """The frame's angle of a world direction at t."""
    o, e0, e1 = FRAME(t)
    d = Vector(direction)
    return math.atan2(d.dot(e1), d.dot(e0))


def silhouette_in(t):
    """The arm's inner edge as the front and back views see it: square to the arm and to the line of sight (y), on the
    body's side. The turnaround draws the crossings level in both views, so the turns rise here, out of both."""
    o, e0, e1 = FRAME(t)
    s = e0.cross(e1).cross(Vector((0, 1, 0)))
    return s if s.x < 0 else -s


PHI_IN = phi_of(silhouette_in(0.0), 0.0)        # where each turn rises
PHI_FRONT = phi_of((0, 1, 0), T_TOP - 30 * MM)
STRIPS = [dict(width=STRIP_W, thick=STRIP_T, tag=REGIONS["dark"]), dict(width=STRIP_W, thick=STRIP_T, tag=REGIONS["ivory"])]
# the ivory strip's crossing just under the top turn at the front: its upper edge 4 mm under the turn's lower edge
ANCHOR = (PHI_FRONT, T_TOP - RING_W + 4 * MM - STRIP_W / 2, 1)

wrap = ml.limb_wrap(BODY_TREE, FRAME, T_BOT, CLIP_TOP, STRIPS, PITCH, GAP, ANCHOR, rise_at=PHI_IN, kappa=KAPPA, n=N,
                    rows=ROWS, over_gap=OVER_GAP, ramp=RAMP, phi0=PHI_IN)
ring = ml.limb_band(BODY_TREE, None, None, None, None, lambda phi: T_TOP - RING_W / 2, RING_W, RING_T, GAP, n=N,
                    rows=ROWS, arc=2, over_gap=OVER_GAP, tag=REGIONS["top"], phi0=PHI_IN, frame=FRAME,
                    under=wrap["outer"])
part = ml.Part()
for p in wrap["parts"] + [ring["part"]]:
    part.extend(p)
print("OUT tidy unused vertices, flat triangles:", ml.tidy(part))
_, tris = ml.make_object("MP_ArmWrap", part, COLL, MAT, tag_attr=ATTR)

# ================================================================================================ checks
pieces = {}
for name, p in (("dark", wrap["parts"][0]), ("ivory", wrap["parts"][1]), ("top", ring["part"])):
    pieces[name] = (list(p.verts), ml.any_tris(p.faces)[0])
own, pairs = ml.crossings(pieces)
mesh = {"MP_ArmWrap": ml.world_mesh(bpy.data.objects["MP_ArmWrap"], triangles=True)}
obj_own, _ = ml.crossings(mesh)
others = [o.name for c in ("MP_Top", "MP_Wraps") for o in bpy.data.collections[c].all_objects
          if o.type == "MESH" and o.name != "MP_ArmWrap"]
_, with_others = ml.crossings({**mesh, **{n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in others}},
                              against=others)
with_others = {f"{a}|{b}": v for (a, b), v in with_others.items() if a == "MP_ArmWrap"}
V = [Vector(v) for v in mesh["MP_ArmWrap"][0]]
off = ml.skin_offsets(V, BODY_TREE)


def front_sequence():
    """The crossings at the front from the top down: (colour, lower edge, visible top), cm along the arm."""
    i_f = int(round(((PHI_FRONT - PHI_IN) % (2 * math.pi)) / (2 * math.pi / N))) % N
    phi_f = wrap["phis"][i_f]
    rows_ = []
    for k, name in enumerate(("dark", "ivory")):
        for ph, c, wid, lift in wrap["samples"][k]:
            if abs(((ph - phi_f + math.pi) % (2 * math.pi)) - math.pi) < 1e-6:
                rows_.append((name, c - wid / 2, c + wid / 2))
    rows_.sort(key=lambda r: -r[1])
    out, top_visible = [("top turn", T_TOP - RING_W, T_TOP)], T_TOP - RING_W
    for name, lo, hi in rows_:
        vis_hi = min(hi, top_visible)
        if vis_hi - lo > 1 * MM:
            out.append((name, lo, vis_hi))
        top_visible = min(top_visible, lo)
    return [(n, round(lo / MM / 10, 2), round(hi / MM / 10, 2), round((hi - lo) / MM, 1)) for n, lo, hi in out]


seq = front_sequence()
report = {
    "stage": "3c (left striped wrap)",
    "span_along_arm_cm": [round(T_BOT / MM / 10, 1), round(T_TOP / MM / 10, 1)],
    "pitch_mm": PITCH / MM, "strip_width_mm": STRIP_W / MM, "kappa": KAPPA, "sections_a_turn": N, "rows": ROWS,
    "phi_inner_deg": round(math.degrees(PHI_IN), 1), "phi_front_deg": round(math.degrees(PHI_FRONT), 1),
    "front_from_top": seq,
    "front_counts": {c: sum(1 for s in seq if s[0].startswith(c) and s[3] > 5) for c in ("dark", "ivory", "top")},
    "base_min_gap_mm": round(wrap["min_gap_mm"], 2), "top_turn_min_gap_mm": round(ring["min_gap_mm"], 2),
    "skin_offset_min_mm": round(float(off.min()), 2), "vertices_inside_skin": int((off < 0).sum()),
    "crossings": {"pieces_self": own, "pieces_between": {f"{a}|{b}": v for (a, b), v in pairs.items()},
                  "object_self": obj_own, "with_top_and_wraps": with_others},
    "triangles": tris,
}
print("OUT", json.dumps(report))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved the workbench")
