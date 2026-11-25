"""Y2K Street Outfit, stage 5: UVs for the sunglasses and waist chain (HUM_F; plan section 29).

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1 --python tools/uv_y2k_accessories.py
      -- [--save] [--report=<json>] [--layout=<json>] [--lenslayout=<json>] [--density=14] [--size=1024]
  python tools/uv_y2k_accessories.py --draw <layout.json> <out.png>

Run after tools/create_y2k_accessories.py and tools/skin_y2k_accessories.py. Changes the UV map and the face attribute
Y2K_UVGroup only.

- The pieces are pipes and discs whose grid the model script knows (rings by sides), so their UVs are laid out exactly from
  it, with no unwrapping: a pipe is a strip, length along u and around along v, each ring as wide as its circumference. Every
  strip is laid out in one piece, the rim in two halves and the arm in three (they are longer than the map). Caps and the
  pads' two faces are discs.
- The left half of the frame is laid out; the right shares it (uvlib.mirror_uvs).
- The chain repeats: the strip of its first two twists (16 rings, 16 mm) is every other two twists too, 43 times. 86 twists
  divide by two, so the closure is seamless. Nothing on a rope tells one twist from the next.
- The lenses take their own map (the glass set): front and back sheets and both lenses share one ellipse, planar. The back
  sheet's u is turned round, so its winding matches its own side's.
- Map: 1024 [mine]; the wire is 1.5 to 3.4 mm thick, so 14 texels a millimetre is 65 to 130 texels around it, and the strips fit the width (the rim's half is 67 mm).
"""
import json
import math
import sys
from pathlib import Path

GROUPS = ["rim", "bridge", "end", "arm", "padarm", "pad", "cap", "chain", "lens"]
GROUP_COLOURS = {"rim": (96, 140, 210), "bridge": (222, 96, 120), "end": (235, 190, 80), "arm": (110, 180, 130), "padarm": (170, 120, 210),
                 "pad": (90, 190, 200), "cap": (150, 150, 150), "chain": (214, 170, 70), "lens": (150, 100, 70)}

if "--draw" in sys.argv:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
    import uvdraw
    i = sys.argv.index("--draw")
    uvdraw.draw(sys.argv[i + 1], sys.argv[i + 2], GROUP_COLOURS)
    sys.exit(0)

import bpy  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SIZE = int(OPT.get("size", 1024))
MARGIN_PX = int(OPT.get("margin", 6))
D = float(OPT.get("density", 14))                                    # texels a millimetre, at density 1
LENS_SIZE, LENS_MARGIN = 512, 8
DENSITY = dict(rim=1.0, bridge=1.0, end=1.0, arm=1.0, padarm=.7, pad=1.0, cap=.5, chain=1.0)     # relative [mine]: caps sit inside other pieces
FRAME, LENSES, CHAIN = "Y2K_GlassesFrame", "Y2K_GlassesLenses", "Y2K_WaistChain"
REPORT = Path(OPT.get("report", ROOT / "projects/y2k-accessories/review/stage5-uv.json"))
TAG = dict(rim=80, bridge=81, knob=83, arm=84, tip=85, padarm=86, pad=87, lens=90, lens_back=91, chain=95)

# the left half's pieces in the model script's order: name, kind, (rings, sides[, closed[, caps]])
PIECES = [("rim", "pipe", (72, 10, True, (0, 0)), "rim"), ("bridge", "pipe", (13, 10, False, (1, 0)), "bridge"), ("joint", "pipe", (5, 10, False, (1, 1)), "bridge"),
          ("end", "pipe", (15, 14, False, (1, 1)), "end"), ("arm", "pipe", (64, 10, False, (1, 1)), "arm"), ("padarm", "pipe", (14, 8, False, (1, 1)), "padarm"),
          ("pad", "pad", (16, 8), "pad")]
SPLIT = {"rim": 36, "arm": 21}                                       # rings a strip


def faces_of(kind, spec):
    if kind == "pad":
        n, m = spec
        return n + n * (m - 2) + n
    n, sides, closed, caps = spec
    return (n if closed else n - 1) * sides + sides * sum(caps)


NF = sum(faces_of(k, s) for _, k, s, _ in PIECES)
frame, lenses, chain = (bpy.data.objects[n] for n in (FRAME, LENSES, CHAIN))
assert len(frame.data.polygons) == 2 * NF, (len(frame.data.polygons), 2 * NF)
for o in (frame, lenses, chain):
    assert o.matrix_world == o.matrix_world.Identity(4), "the script reads local coordinates as world"
    assert o.data.uv_layers.active is not None


def attribute(me, name):
    a = me.attributes.get(name) or me.attributes.new(name, "INT", "FACE")
    return a


class Laid:
    """A strip or disc to place: for each of its faces the corners' (mesh loop, (x, y) in mm); moved by the packer."""

    def __init__(self, group, piece):
        self.group, self.piece, self.loops, self.faces = group, piece, {}, []

    def put(self, loop, x, y):
        self.loops[loop] = (x, y)

    def bounds(self):
        P = np.array(list(self.loops.values()))
        return P.min(0), P.max(0)


def corners(me, fi):
    p = me.polygons[fi]
    return [(li, me.loops[li].vertex_index) for li in p.loop_indices]


def pipe_strips(me, f0, v0, n, sides, closed, caps, name, group, out, split=None):
    """UV strips of one pipe whose quads are faces f0.., whose vertices start at v0: rings of `sides`, strip length from the
    path's own arc length, each ring's row as wide as its circumference. Returns the number of faces used."""
    rings = n if closed else n - 1
    P = np.array([tuple(v.co) for v in me.vertices])
    cen = np.array([P[v0 + r * sides:v0 + (r + 1) * sides].mean(0) for r in range(n)])
    per = np.array([sum(np.linalg.norm(P[v0 + r * sides + k] - P[v0 + r * sides + (k + 1) % sides]) for k in range(sides)) for r in range(n)])
    s = [0.0]
    for r in range(rings):
        s.append(s[-1] + np.linalg.norm(cen[(r + 1) % n] - cen[r]))
    split = split or rings
    for a in range(0, rings, split):
        b = min(rings, a + split)
        part = Laid(group, name)
        for r in range(a, b):
            for k in range(sides):
                fi = f0 + r * sides + k
                part.faces.append(fi)
                for li, vi in corners(me, fi):
                    local = vi - v0
                    row, col = divmod(local, sides)
                    if closed and r == rings - 1 and row == 0:
                        row = n                                        # the wrap of a closed tube
                    if k == sides - 1 and col == 0:
                        col = sides                                    # and of the section
                    w = per[row % n] if row < n else per[0]
                    part.put(li, s[row] * 1000, (col - sides / 2) / sides * w * 1000)
        out.append(part)
    used = rings * sides
    for end in (0, 1):
        if not caps[end]:
            continue
        fs = range(f0 + used, f0 + used + sides)
        part = Laid("cap", name + "-cap")
        r_c = np.linalg.norm(P[v0 + (0 if end == 0 else n - 1) * sides] - cen[0 if end == 0 else n - 1])
        for fi in fs:
            part.faces.append(fi)
            rim = [vi for _, vi in corners(me, fi) if vi < v0 + n * sides and (vi - v0) // sides == (0 if end == 0 else n - 1)]
            for li, vi in corners(me, fi):
                if vi in rim:
                    col = (vi - v0) % sides
                    a = math.tau * col / sides
                    part.put(li, r_c * 1100 * math.cos(a), r_c * 1100 * math.sin(a))
                else:
                    part.put(li, 0.0, 0.0)
        out.append(part)
        used += sides
    return used


def pad_discs(me, f0, v0, np_, mp, group, out):
    """The pad's two halves as discs, each ring at the distance its meridian really has."""
    P = np.array([tuple(v.co) for v in me.vertices])
    # verts: v0 pole, rings 1..mp-1 of np_, pole
    nv = 1 + (mp - 1) * np_ + 1
    ring = lambda m: P[v0 + 1 + (m - 1) * np_:v0 + 1 + m * np_]      # noqa: E731
    mid = [P[v0]] + [ring(m) for m in range(1, mp)] + [P[v0 + nv - 1]]
    dist = [0.0]
    for m in range(1, mp + 1):
        a = mid[m - 1] if m == 1 else ring(m - 1).mean(0)
        dist.append(0.0)
    # meridian lengths, the mean over the columns
    L = np.zeros(mp + 1)
    for m in range(1, mp + 1):
        hi = ring(m) if m < mp else np.repeat(P[v0 + nv - 1][None], np_, 0)
        lo = ring(m - 1) if m > 1 else np.repeat(P[v0][None], np_, 0)
        L[m] = L[m - 1] + np.linalg.norm(hi - lo, axis=1).mean()
    half = mp // 2
    for which in (0, 1):                                              # 0 the half round the first pole, 1 the other
        part = Laid(group, "pad")
        rows = range(0, half) if which == 0 else range(half, mp)
        cfaces = []
        for m in rows:
            if m == 0:
                cfaces += [(f0 + k, m) for k in range(np_)]
            elif m == mp - 1:
                cfaces += [(f0 + np_ + np_ * (mp - 2) + k, m) for k in range(np_)]
            else:
                cfaces += [(f0 + np_ + np_ * (m - 1) + k, m) for k in range(np_)]
        # ring m's radius: the meridian's length from this half's pole; its shape the pad's own (an ellipse)
        eq = ring(half).copy()
        c0 = eq.mean(0)
        u_ax = eq[0] - c0
        for fi, m in cfaces:
            part.faces.append(fi)
            for li, vi in corners(me, fi):
                loc = vi - v0
                if loc == 0:
                    rm, k = 0, 0
                elif loc == nv - 1:
                    rm, k = mp, 0
                else:
                    rm, k = divmod(loc - 1, np_)
                    rm += 1
                k = k if not (rm in (0, mp)) else 0
                t = math.tau * k / np_
                dist_m = L[rm] if which == 0 else L[mp] - L[rm]
                rx = np.linalg.norm(eq[0] - c0) / max(np.linalg.norm(eq[np_ // 4] - c0), 1e-9)
                scale = dist_m / (L[half] if which == 0 else L[mp] - L[half])
                R1, R2 = np.linalg.norm(eq[0] - c0) * 1000, np.linalg.norm(eq[np_ // 4] - c0) * 1000
                ext = (L[half] if which == 0 else L[mp] - L[half]) * 1000
                part.put(li, R1 * scale * math.cos(t) * 1.0, R2 * scale * math.sin(t) * 1.0)
        out.append(part)
    return 2 * np_ + np_ * (mp - 2)


# ------------------------------------------------------------------------------------------------ the frame's left half
laid = []
me = frame.data
V = np.array([tuple(v.co) for v in me.vertices])
f0 = v0 = 0
group_of = {}
for name, kind, spec, group in PIECES:
    if kind == "pipe":
        n, sides, closed, caps = spec
        before = len(laid)
        used = pipe_strips(me, f0, v0, n, sides, closed, caps, name, group, laid, SPLIT.get(name))
        nv = n * sides + sum(caps)
    else:
        n, m = spec
        before = len(laid)
        used = pad_discs(me, f0, v0, n, m, group, laid)
        nv = 1 + (m - 1) * n + 1
    f0 += used
    v0 += nv
assert f0 == NF, (f0, NF)
NV_LEFT = v0

# a strip is laid out face by face, so its winding is whatever its tube's is: turn it so that every left island is positive
uvf = me.uv_layers.active.data


def signed(part, mesh):
    total = 0.0
    for fi in part.faces:
        pts = [part.loops[li] for li, _ in corners(mesh, fi)]
        total += 0.5 * sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))
    return total


for part in laid:
    if signed(part, me) < 0:
        part.loops = {li: (x, -y) for li, (x, y) in part.loops.items()}

# ------------------------------------------------------------------------------------------------ the chain's unit
cm = chain.data
SIDES = 12
assert len(cm.polygons) % SIDES == 0
RINGS = len(cm.polygons) // SIDES
UNIT = 16
assert RINGS % UNIT == 0, f"{RINGS} rings don't divide by the {UNIT}-ring unit"
CV = np.array([tuple(v.co) for v in cm.vertices]).reshape(-1, SIDES, 3)
cen = CV.mean(1)
per = np.array([sum(np.linalg.norm(CV[r, k] - CV[r, (k + 1) % SIDES]) for k in range(SIDES)) for r in range(UNIT + 1)]).mean()
step = np.linalg.norm(np.roll(cen, -1, 0) - cen, axis=1).mean()
unit = Laid("chain", "chain")
for r in range(UNIT):
    for k in range(SIDES):
        fi = r * SIDES + k
        unit.faces.append(fi)
        for li, vi in corners(cm, fi):
            row, col = divmod(vi, SIDES)
            if k == SIDES - 1 and col == 0:
                col = SIDES
            unit.put(li, row * step * 1000, col / SIDES * per * 1000)
if signed(unit, cm) < 0:
    unit.loops = {li: (x, -y) for li, (x, y) in unit.loops.items()}
    unit_flipped = True
else:
    unit_flipped = False
laid.append(unit)

# ------------------------------------------------------------------------------------------------ packing: shelves
margin = MARGIN_PX
for part in laid:
    part.scale = D * DENSITY[part.group]
    lo, hi = part.bounds()
    part.origin = lo
    part.w, part.h = (hi - lo) * part.scale
order = sorted(laid, key=lambda p: (-p.h, -p.w))
x, y, shelf = margin, margin, 0.0
for part in order:
    w, h = math.ceil(part.w) + margin, math.ceil(part.h) + margin
    if x + w > SIZE:
        x, y, shelf = margin, y + shelf, 0.0
    part.at = (x, y)
    x += w
    shelf = max(shelf, h)
    assert y + shelf <= SIZE + margin, f"the pieces don't fit {SIZE} at {D} texels a mm (needs {y + shelf:.0f})"
print("OUT pack: %d pieces, %d of %d rows used, at %.1f texels a mm" % (len(laid), y + shelf, SIZE, D))
for part in laid:
    for li, (px, py) in part.loops.items():
        u = (part.at[0] + (px - part.origin[0]) * part.scale) / SIZE
        v = (part.at[1] + (py - part.origin[1]) * part.scale) / SIZE
        (cm if part is unit else me).uv_layers.active.data[li].uv = (u, v)

# the chain's other units copy the first
for i in range(len(cm.polygons)):
    r, k = divmod(i, SIDES)
    r %= UNIT
    if i // SIDES < UNIT:
        continue
    for (li, vi), (lj, _) in zip(corners(cm, i), corners(cm, r * SIDES + k)):
        cm.uv_layers.active.data[li].uv = cm.uv_layers.active.data[lj].uv

# ------------------------------------------------------------------------------------------------ groups, the mirror, the lens
group_frame = {fi: p.group for p in laid if p is not unit for fi in p.faces}
assert len(group_frame) == NF
fallback, right = ul.mirror_uvs(frame, NF, group_frame)
assert fallback == 0, "right-hand faces didn't follow the left ones"
for fi, g in right.items():
    group_frame[fi] = g
g_attr = attribute(me, "Y2K_UVGroup")
g_attr.data.foreach_set("value", [GROUPS.index(group_frame[i]) for i in range(len(me.polygons))])
attribute(cm, "Y2K_UVGroup").data.foreach_set("value", [GROUPS.index("chain")] * len(cm.polygons))

lm = lenses.data
tags = np.zeros(len(lm.polygons), int)
lm.attributes["Y2K_Region"].data.foreach_get("value", tags)
NL = len(lm.polygons) // 2
assert NL * 2 == len(lm.polygons)
LV = np.array([tuple(v.co) for v in lm.vertices])
left = LV[[vi for fi in range(NL) for _, vi in corners(lm, fi)]]
cx, cz = left[:, 0].mean(), left[:, 2].mean()
hx, hz = np.abs(left[:, 0] - cx).max(), np.abs(left[:, 2] - cz).max()
half = LENS_SIZE / 2 - LENS_MARGIN
k_px = min(half / (hx * 1000), half / (hz * 1000))                 # both axes alike, the ellipse the wider way
for fi in range(len(lm.polygons)):
    for li, vi in corners(lm, fi):
        xx = abs(LV[vi][0]) if fi >= NL else LV[vi][0]
        sgn = 1 if LV[vi][0] >= 0 else -1
        u0 = (sgn * LV[vi][0] - cx) * 1000 * k_px / LENS_SIZE      # the right lens is the left one mirrored
        v0_ = (LV[vi][2] - cz) * 1000 * k_px / LENS_SIZE
        if tags[fi] == TAG["lens_back"]:
            u0 = -u0
        lm.uv_layers.active.data[li].uv = (.5 + u0, .5 + v0_)
# winding: the front sheet of the left lens must be positive, whichever way the corners run
def wind(fi):
    p = [lm.uv_layers.active.data[li].uv for li in lm.polygons[fi].loop_indices]
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))


sign_front = np.sign(wind(0))
for fi in range(len(lm.polygons)):
    if sign_front < 0:
        for li in lm.polygons[fi].loop_indices:
            q = lm.uv_layers.active.data[li].uv
            q.x = 1 - q.x
attribute(lm, "Y2K_UVGroup").data.foreach_set("value", [GROUPS.index("lens")] * len(lm.polygons))

# ------------------------------------------------------------------------------------------------ the gate
rep, layout = ul.uv_report([frame, chain], {FRAME: NF, CHAIN: UNIT * SIDES}, {FRAME: group_frame, CHAIN: {i: "chain" for i in range(len(cm.polygons))}},
                           SIZE, MARGIN_PX, DENSITY, info={FRAME: {"left_faces": NF}, CHAIN: {"unit_faces": UNIT * SIDES, "repeats": RINGS // UNIT}},
                           label=lambda n: {FRAME: "frame", CHAIN: "chain"}[n])
lrep, llayout = ul.uv_report([lenses], {LENSES: NL // 2}, {LENSES: {i: "lens" for i in range(len(lm.polygons))}}, LENS_SIZE, LENS_MARGIN, {"lens": 1.0}, label=lambda n: "lens")
# the back sheet of the left lens sits on the front one on purpose: the report's left is the front only (its faces 0..NL/2-1)
print("OUT report", json.dumps({k: rep[k] for k in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left", "flipped_right",
                                                     "loops_outside_0_1", "stretched_islands")}))
print("OUT groups", json.dumps(rep["groups"]))
print("OUT lens", json.dumps({k: lrep[k] for k in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left", "flipped_right",
                                                  "loops_outside_0_1", "stretched_islands")}), json.dumps(lrep["groups"]))
GATE = ("left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left", "loops_outside_0_1")
bad = any(r[k] for r in (rep, lrep) for k in GATE) or rep["flipped_right"]         # the lens's sheets lie on each other, so its "right" is not its mirror
winds = {}
for o, side in ((frame, lambda c: c.x > 0), (chain, lambda c: True), (lenses, lambda c: c.x > 0)):        # as the exporter sees them
    winds[o.name] = ul.uv_winding(o, side)
print("OUT winding against its side", winds)
print("OUT gate", "FAIL" if bad or any(winds.values()) else "pass")
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(frame_and_chain=rep, lens=lrep), indent=1) + "\n", encoding="utf-8", newline="\n")
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if "lenslayout" in OPT:
    Path(OPT["lenslayout"]).write_text(json.dumps(llayout), encoding="utf-8")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
