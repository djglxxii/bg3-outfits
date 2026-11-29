"""Aerobics Instructor Outfit, stage 3b: the belt, its slide buckle and the back slider (HUM_F).

Plan: projects/aerobics/review/stage1-plan.md (agreed 2026-11-22): a purple vinyl belt at the natural waist, a
rectangular slide buckle at the centre front and a second slider at the centre back (Q8), all Cloth_Secondary
(Q6), the belt at least 1 mm off the leotard with a 1 mm cinch into it, the hardware 0.25 mm off the belt.

From the user's turnaround (projects/aerobics-leotard/art/source/reference/):
- the band is level, z 1.190-1.215 in the front view and 1.190-1.217 in the back view (turnaround-landmarks.json)
- the belt detail panel: pebbled vinyl; a rounded-rectangle frame 1.2x the band's height and 0.64x as wide as it
  is tall, and inside its opening the belt's own pebbled face, raised (the end passing over the centre bar). The
  breakdown reads 0.77 wide/tall and the front view about 0.87 (5 px at 4.956 mm/px), so the frame here is
  22 x 31.5 mm. The front view puts its lower edge at y 197.5 (z 1.178), 2 px under the band; the detail panel
  and the 45 and 315 degree views show it centred on the band, as a frame the belt runs through must be. Centred.
- the back view (and 135 and 225): a keeper loop round the band at the centre back, about 4 px (21 mm) across
  and 6 px (32 mm) tall, so a strip wrapped round the band's section

The belt is taut: each edge ring is the convex hull of the leotard at that height (both halves mirrored into one
symmetric hull), BELT_GAP outside, and its width is a straight line pushed out wherever the leotard bulges between
the edges (Dorothy's belt, tools/create_dorothy_hardware.py). The leotard is cinched 1 mm under the band by its own
generator (create_aerobics_leotard.py, BELT_Z and CINCH), so build it first. Section: a rounded rectangle.

The buckle is rigid: a flat frame in the belt's tangent plane at the centre front, its side bars over the belt and
its top and bottom bars just past the band's edges, and a panel inside the opening (the belt's end) that follows
the belt. The slider wraps the band at the centre back: over its face, round its edges and back to the leotard,
its ends LIFT off it.

Face order, left first (uvlib.mirror_uvs): the belt's left half (front centre to back centre), then its mirror.
Buckle and slider are unique. Objects in the AER_Leotard collection (the leotard item), material AER_Leotard,
face attribute AER_Region: belt 1; buckle frame 1, panel 2; slider 1, its outer face over the band 2 (the badge).

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      [--python tools/create_aerobics_leotard.py] --python tools/create_aerobics_belt.py -- [--save]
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
# --only=AER_Slider[,...]: replace only those objects; the others keep their UVs and weights (the keeper widened
# for the badge, 2026-11-29: the belt and buckle come out identical, so they are left as saved)
ONLY = next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--only=")), None)
MM = 0.001
REVIEW = ROOT / "projects/aerobics/review/stage3b-belt.json"

# --- belt -----------------------------------------------------------------------------------------
BELT_Z = (1.190, 1.215)  # [measured; plan] the leotard's cinch uses the same band
BELT_T = 2.0 * MM        # vinyl [mine]
BELT_GAP = 1.25 * MM     # off the leotard, along the ring (gate: >= 1 mm along the normal; 1.1 gave 0.95 where the
                         # waist flares 30 deg toward the hips)
CHAMFER = 0.6 * MM       # the section's rounded corners [mine]
N_BELT = 96              # stations round the waist (about 7 mm apart)
NS = 360                 # dense samples on each half ring

# --- buckle: the frame's outer half extents (along the belt, up), bar width, thickness, outer corner radius.
# The opening's half height (15.75 - 3) clears the band's 12.5 by 0.25 [frame size measured, see above; bar,
# thickness and corners mine].
FRAME = dict(hu=11.0 * MM, hv=15.75 * MM, bar=3.0 * MM, thick=2.0 * MM, rc=3.5 * MM, corner_steps=4,
             gap=0.25 * MM)
PANEL = dict(hu=7.6 * MM, thick=1.0 * MM, gap=0.25 * MM, stations=7)   # the belt's end in the opening [mine]
# --- slider: a strip round the band [thickness, corner and lift mine]. The sheet's keeper is about 21 mm wide (20 until
# 1.0.0.26); the user widened it to carry the maker's badge (2026-11-29: "update the rear of the belt to have the
# djgLXXII signature brand ... widen the plastic buckle thing"): the badge is 57 x 23.5 mm (shared/badge), so 60 [mine].
# Across its width it has ACROSS spans and follows the belt's curve round the back (1.1 mm off a straight line at
# 28 mm from the middle, 2.8 at 40: a flat plate would stand off the belt at its ends).
KEEPER = dict(width=60 * MM, thick=2.0 * MM, gap=0.25 * MM, ri=0.6 * MM, lift=0.35 * MM, steps=4, run=4 * MM,
              across=12)

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
leo_obj = bpy.data.objects["AER_Leotard"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
bvh = BVHTree.FromPolygons(BV, BF, all_triangles=True)
LV, LF = ml.world_mesh(leo_obj)
l_any, _ = ml.tree_any(LV, LF)       # every split of every face: the belt and hardware clear them all


def mirror(v):
    return Vector((-v.x, v.y, v.z))


_axis = {}


def waist_axis(z):
    """Halfway between the leotard's front and back on the midline."""
    key = round(z, 4)
    if key not in _axis:
        f, _ = ml.from_outside(l_any, Vector((0, 0, key)), Vector((0, 1, 0)))
        b, _ = ml.from_outside(l_any, Vector((0, 0, key)), Vector((0, -1, 0)))
        _axis[key] = 0.5 * (f.y + b.y)
    return Vector((0.0, _axis[key], z))


def leo_r(psi, z):
    """Horizontal distance from the waist axis to the leotard's outer surface, the larger of the two sides."""
    a = waist_axis(z)
    out = 0.0
    for s in (1, -1):
        d = ml.pdir(s * psi)
        loc, _ = ml.from_outside(l_any, a, d)
        out = max(out, (loc - a).dot(d))
    return out


PS = np.linspace(0.0, math.pi, NS + 1)          # left half: back (0) .. front (pi)


def edge_ring(z):
    """The belt's edge at height z follows the convex hull of the leotard there (both halves, mirrored into one
    symmetric hull), BELT_GAP outside."""
    a = waist_axis(z)
    pts = []
    for psi in PS:
        for s in (1, -1):
            loc, _ = ml.from_outside(l_any, a, ml.pdir(s * psi))
            pts += [(loc.x, loc.y), (-loc.x, loc.y)]
    hull = ml.hull2d(pts)
    out = []
    for psi in PS:
        d = ml.pdir(psi)
        out.append(ml.ray_poly((a.x, a.y), (d.x, d.y), hull) + BELT_GAP)
    return np.array(out)


RT, RB = edge_ring(BELT_Z[1]), edge_ring(BELT_Z[0])
pushes = []
for k, psi in enumerate(PS):
    d = ml.pdir(psi)
    T3 = waist_axis(BELT_Z[1]) + d * RT[k]
    B3 = waist_axis(BELT_Z[0]) + d * RB[k]
    need = 0.0
    for f in (0.2, 0.4, 0.6, 0.8):         # the width is straight: clear the leotard between the edges
        L = T3 + (B3 - T3) * f
        need = max(need, leo_r(psi, L.z) + BELT_GAP - (L - waist_axis(L.z)).dot(d))
    RT[k] += need
    RB[k] += need
    pushes.append(need)

T_L = [waist_axis(BELT_Z[1]) + ml.pdir(p) * r for p, r in zip(PS, RT)]
B_L = [waist_axis(BELT_Z[0]) + ml.pdir(p) * r for p, r in zip(PS, RB)]
# Signed arc length sigma along the belt from the front centre: + toward the wearer's left (+x).
order = list(range(NS, -1, -1))                  # front .. back
TA = np.array([tuple(T_L[k]) for k in order])
BA = np.array([tuple(B_L[k]) for k in order])
SIG = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff((TA + BA) / 2, axis=0), axis=1))])
L_HALF = float(SIG[-1])


def lerp3(arr, s):
    return Vector([float(np.interp(s, SIG, arr[:, c])) for c in range(3)])


def frame(sig):
    """Belt at sigma: inner top and bottom corners, outward face normal n, width direction w (up), and t, the
    direction of increasing sigma. Negative sigma mirrors the left half."""
    s = min(abs(sig), L_HALF)
    T, B = lerp3(TA, s), lerp3(BA, s)
    e = 0.5 * MM
    s0, s1 = max(s - e, 0.0), min(s + e, L_HALF)
    t = ((lerp3(TA, s1) + lerp3(BA, s1)) - (lerp3(TA, s0) + lerp3(BA, s0))).normalized()
    w = (T - B).normalized()
    n = t.cross(w).normalized()
    a = waist_axis(T.z)
    if n.dot(Vector((T.x, T.y - a.y, 0.0))) < 0:
        n = -n
    if sig < 0:
        return mirror(T), mirror(B), mirror(n), mirror(w), -mirror(t)
    return T, B, n, w, t


def section(mid_in, n, w, width, thick):
    """A rounded-rectangle section: 8 points round it from the inner face (on mid_in), across w, out along n."""
    hw = width / 2
    ch = min(CHAMFER, 0.3 * thick, 0.3 * width)
    pts = ((-hw + ch, 0.0), (hw - ch, 0.0), (hw, ch), (hw, thick - ch), (hw - ch, thick), (-hw + ch, thick),
           (-hw, thick - ch), (-hw, ch))
    return [mid_in + w * a + n * b for a, b in pts], mid_in + n * (thick / 2)


def sweep(sections, caps=False, closed=False):
    """Faces between consecutive sections (each 8 points and a centre), outward; caps close open ends."""
    V, F = [], []
    m = len(sections[0][0])
    for pts, _ in sections:
        V += pts
    ns = len(sections)
    for s in range(ns if closed else ns - 1):
        s1 = (s + 1) % ns
        cen = (sections[s][1] + sections[s1][1]) / 2
        for k in range(m):
            k1 = (k + 1) % m
            q = [s * m + k, s * m + k1, s1 * m + k1, s1 * m + k]
            F.append(ml.orient(V, q, sum((V[i] for i in q), Vector()) / 4 - cen))
    if caps and not closed:
        for s, inner in ((0, 1), (ns - 1, ns - 2)):
            F.append(ml.orient(V, [s * m + k for k in range(m)], sections[s][1] - sections[inner][1]))
    return V, F


# =============================================================================== belt
DS = L_HALF / (N_BELT // 2)
half = ml.Part()
hv, hf = sweep([section((T + B) / 2, n, w, (T - B).length, BELT_T)
                for T, B, n, w, t in (frame(k * DS) for k in range(N_BELT // 2 + 1))])
half.add(hv, hf, [1] * len(hf))
belt = ml.pair(half)
n_belt_left = len(hf)

# =============================================================================== buckle
buckle = ml.Part()
T0, B0, n0, w0, t0 = frame(0.0)
C0 = (T0 + B0) / 2 + n0 * (BELT_T + FRAME["gap"])           # the frame's back face, at the front centre
hx, hy = FRAME["hu"] - FRAME["bar"] / 2, FRAME["hv"] - FRAME["bar"] / 2     # the bars' centre line
rcc = FRAME["rc"] - FRAME["bar"] / 2
frame_secs = []
for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
    for step in range(FRAME["corner_steps"] + 1):
        a = math.radians(a0 + 90 * step / FRAME["corner_steps"])
        m = t0 * math.cos(a) + w0 * math.sin(a)
        p = C0 + t0 * (cx * (hx - rcc)) + w0 * (cy * (hy - rcc)) + m * rcc
        frame_secs.append(section(p, n0, m, FRAME["bar"], FRAME["thick"]))
fv, ff = sweep(frame_secs, closed=True)
buckle.add(fv, ff, [1] * len(ff))
panel_secs = []
for u in np.linspace(-PANEL["hu"], PANEL["hu"], PANEL["stations"]):
    T, B, n, w, t = frame(float(u))
    panel_secs.append(section((T + B) / 2 + n * (BELT_T + PANEL["gap"]), n, w, (T - B).length, PANEL["thick"]))
pv, pf = sweep(panel_secs, caps=True)
buckle.add(pv, pf, [2] * len(pf))

# =============================================================================== slider
Tk, Bk, nk, wk, tk = frame(L_HALF)
Mk = (Tk + Bk) / 2
hwk = (Tk - Bk).length / 2
g, ri, kt = KEEPER["gap"], KEEPER["ri"], KEEPER["thick"]
r_face = BELT_T + g                         # the strip's inner face over the belt's face
v_side = hwk + g                            # and beside its edges
path = []                                   # (r, v, m_r, m_v): inner-face point and outward direction, top end first
path.append((-BELT_GAP + KEEPER["lift"], v_side, 0.0, 1.0))
path.append((r_face - ri, v_side, 0.0, 1.0))
for s_ in range(1, KEEPER["steps"]):
    th = math.radians(90 - 90 * s_ / KEEPER["steps"])
    path.append((r_face - ri + ri * math.cos(th), v_side - ri + ri * math.sin(th), math.cos(th), math.sin(th)))
n_run = max(2, int(round(2 * (v_side - ri) / KEEPER["run"])))
for v in np.linspace(v_side - ri, -(v_side - ri), n_run + 1):
    path.append((r_face, float(v), 1.0, 0.0))
for s_ in range(1, KEEPER["steps"]):
    th = math.radians(-90 * s_ / KEEPER["steps"])
    path.append((r_face - ri + ri * math.cos(th), -(v_side - ri) + ri * math.sin(th), math.cos(th), math.sin(th)))
path.append((r_face - ri, -v_side, 0.0, -1.0))
path.append((-BELT_GAP + KEEPER["lift"], -v_side, 0.0, -1.0))


def strip_section(mid_in, n, w, width, thick, k):
    """section() with k spans along each long side (inner and outer), so the strip can bend across its width."""
    hw = width / 2
    ch = min(CHAMFER, 0.3 * thick, 0.3 * width)
    run = [(-hw + ch + (2 * hw - 2 * ch) * i / k) for i in range(k + 1)]
    pts = ([(a, 0.0) for a in run] + [(hw, ch), (hw, thick - ch)] + [(a, thick) for a in reversed(run)]
           + [(-hw, thick - ch), (-hw, ch)])
    return [mid_in + w * a + n * b for a, b in pts], mid_in + n * (thick / 2)


def on_belt(q):
    """Carry a point built in the back middle's frame onto the belt: its distance along tk becomes a distance along
    the belt (past the middle, the right half), its offsets along nk and wk are kept in the belt's frame there.
    Returns the point and the belt's outward normal under it."""
    rel = q - Mk
    a, b, c = rel.dot(tk), rel.dot(nk), rel.dot(wk)
    T, B, n, w, _ = frame(L_HALF + a if a <= 0 else -(L_HALF - a))
    return (T + B) / 2 + n * b + w * c, n


keeper_secs, keeper_normals = [], []
for r, v, mr, mv in path:
    m3 = (nk * mr + wk * mv).normalized()
    pts, cen = strip_section(Mk + nk * r + wk * v, m3, tk, KEEPER["width"], kt, KEEPER["across"])
    bent = [on_belt(q) for q in pts]
    keeper_secs.append(([q for q, _ in bent], on_belt(cen)[0]))
    keeper_normals.append([n for _, n in bent])
end_heights = []
for e in (0, len(keeper_secs) - 1):          # the ends stand LIFT off the leotard under them, each point along its normal
    pts, cen = keeper_secs[e]
    hs = []
    for q, n in zip(pts, keeper_normals[e]):
        loc, _ = ml.from_outside(l_any, q - n * 0.005, n, 0.02)
        hs.append((q - loc).dot(n) if loc is not None else 1.0)
    shift = KEEPER["lift"] - min(hs)
    keeper_secs[e] = ([q + n * shift for q, n in zip(pts, keeper_normals[e])], cen + nk * shift)
    end_heights.append(round(shift / MM, 2))
kv, kf = sweep(keeper_secs)
# Each end closed by a row of quads across the width, inner run to outer run: one 30-sided cap is fanned into long
# chords that cut through the bend into the leotard (52 crossings at the middle, 2026-11-29).
K_ = KEEPER["across"]
m_k = len(keeper_secs[0][0])
for s, inner in ((0, 1), (len(keeper_secs) - 1, len(keeper_secs) - 2)):
    o = s * m_k
    out = keeper_secs[s][1] - keeper_secs[inner][1]
    quads = [[i, i + 1, 2 * K_ + 2 - i, 2 * K_ + 3 - i] for i in range(K_)]
    quads += [[K_, K_ + 1, K_ + 2, K_ + 3], [2 * K_ + 3, 2 * K_ + 4, 2 * K_ + 5, 0]]
    for q in quads:
        kf.append(ml.orient(kv, [o + i for i in q], out))
# region 2: the outer face over the band's face, where the badge goes (the run between the two rounded corners)
face_first = 1 + KEEPER["steps"]                       # sections: top end, the corner's steps, then the face run
face_last = face_first + n_run                         # n_run spans down the face
outer = set(range(KEEPER["across"] + 3, 2 * KEEPER["across"] + 3))     # the outer long side's k spans
k_tags = []
for s in range(len(keeper_secs) - 1):
    for k in range(m_k):
        k_tags.append(2 if face_first <= s < face_last and k in outer else 1)
k_tags += [1] * 2 * (K_ + 2)                           # the two ends' quads
slider = ml.Part()
slider.add(kv, kf, k_tags)


# =============================================================================== objects and checks
def check_mirror(part, n_left, name):
    bad = []
    for f in range(n_left):
        a, b = ml.newell(part.verts, part.faces[f]), ml.newell(part.verts, part.faces[f + n_left])
        if a.length > 1e-14 and b.length > 1e-14 and Vector((-b.x, b.y, b.z)).dot(a) <= 0:
            bad.append(f)
    assert not bad, f"{name}: {len(bad)} right faces don't mirror the left (faces {bad[:12]})"


check_mirror(belt, n_belt_left, "belt")
NEW = {"AER_Belt": (belt, 50), "AER_Buckle": (buckle, 50), "AER_Slider": (slider, 50)}
tris = {}
for name, (part, sharp) in NEW.items():
    if ONLY and name not in ONLY:
        tris[name] = sum(len(f) - 2 for f in part.faces)
        continue
    obj, tris[name] = ml.make_object(name, part, "AER_Leotard", "AER_Leotard", tag_attr="AER_Region",
                                     sharp_angle=sharp)
    obj["aer_stage"] = "3b"

meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in list(NEW) + ["AER_Leotard"]}
own, pairs = ml.crossings({n: meshes[n] for n in NEW})
_, pairs2 = ml.crossings(meshes, against=["AER_Leotard"])
pairs.update({k: v for k, v in pairs2.items() if k[0] in NEW})
any_trees = {n: ml.tree_any(*ml.world_mesh(bpy.data.objects[n]))[0] for n in ("AER_Leotard", "AER_Belt")}


def clear(name, onto, verts=None):
    return round(ml.clearance(verts if verts is not None else meshes[name][0], any_trees[onto])[0], 2)


belt_v = meshes["AER_Belt"][0]
belt_skin = ml.skin_offsets(belt_v, bvh)
fz = [v.z for v in fv]
kz = [v.z for v in kv]
info = {
    "triangles": dict(tris, total=sum(tris.values())),
    "self_crossings": own,
    "crossing_pairs": {f"{a}/{b}": c for (a, b), c in pairs.items()},
    "clearance_mm": {"belt_leotard": clear("AER_Belt", "AER_Leotard"),
                     "buckle_frame_belt": clear("AER_Buckle", "AER_Belt", fv),
                     "buckle_panel_belt": clear("AER_Buckle", "AER_Belt", pv),
                     "buckle_leotard": clear("AER_Buckle", "AER_Leotard"),
                     "slider_belt": clear("AER_Slider", "AER_Belt"),
                     "slider_leotard": clear("AER_Slider", "AER_Leotard")},
    "belt": {"half_length_mm": round(L_HALF / MM, 1), "station_spacing_mm": round(DS / MM, 1),
             "pushed_samples": int(sum(p > 0 for p in pushes)), "push_max_mm": round(max(pushes) / MM, 2),
             "front_centre_z": [round(B0.z, 4), round(T0.z, 4)], "front_centre_y": round(((T0 + B0) / 2).y, 4),
             "back_centre_y": round(Mk.y, 4), "width_mm": round((T0 - B0).length / MM, 1),
             "skin_offset_mm": {"min": round(float(belt_skin.min()), 2), "median": round(float(np.median(belt_skin)), 2)}},
    "buckle": {"frame_mm": [round(2 * FRAME["hu"] / MM, 1), round(2 * FRAME["hv"] / MM, 1)],
               "frame_z": [round(min(fz), 4), round(max(fz), 4)], "panel_stations": PANEL["stations"]},
    "slider": {"z": [round(min(kz), 4), round(max(kz), 4)], "height_mm": round((max(kz) - min(kz)) / MM, 1),
               "width_mm": round(KEEPER["width"] / MM, 1), "end_shift_mm": end_heights},
}
REVIEW.parent.mkdir(parents=True, exist_ok=True)
REVIEW.write_text(json.dumps(info, indent=1), encoding="utf-8")
print(f"OUT tris {info['triangles']}")
print(f"OUT self crossings {own}; pairs {pairs or 'none'}")
print("OUT clearance mm", info["clearance_mm"])
print("OUT belt", info["belt"])
print("OUT buckle", info["buckle"])
print("OUT slider", info["slider"])
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
