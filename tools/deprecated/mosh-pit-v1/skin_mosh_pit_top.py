"""Mosh Pit Outfit, stage 4 (started at the 3a gate): skin weights for the Crop Top and Cutoffs item's pieces (HUM_F).
The cutoffs, the belt (stage 3b), the crop top and its pins (stage 3c).

Run after tools/create_mosh_pit_belt.py (which runs the details and shell scripts, rebuilding the pieces and so
dropping their weights) or tools/create_mosh_pit_pins.py (which runs the top's), or on the saved workbench:

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/skin_mosh_pit_top.py -- [--save] [--zones=seat-ext,crotch,groin] [--buckle-blend=0.035,0.095]

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib; tools/skin_aerobics_leotard.py (a high-cut
leotard that passed in game) is the model. Kinds:
- MP_Cutoffs lies on the skin and copies the body's weights at the nearest skin point that the arm bones don't mostly
  move. It keeps the body's narrow blend at the front hip crease (skinning.md: smooth a fitted shell only where it
  bridges a crease); SMOOTH lists where it bridges one. Its turned edges (waist facing 4, hem lip 5) copy the outer
  shell (band 1, body 2, leg 3) at the nearest point, as the leotard's facings do.
- The details lying on it (pocket edges, coin pocket, fly, yoke, back pockets, belt loops) follow the shell at their
  nearest point. The pocket bags and the fringe run past the hem onto the thigh, where they lie 2-4 mm off the skin
  (create_mosh_pit_cutoffs_details.py), so past the shell they follow the skin of their own leg (SKILL.md: the skin
  where a trim runs past the piece's edge): shell and skin blend by how far the vertex lies past the shell along its
  surface, PAST. Distance straight off it doesn't count: the belt loops stand off the band and keep its weights.
  The first version gave each fringe column its hem top's weights and the bags the hem's below it (plan §8: skinned
  to what they hang from); in the game's walk and run the thigh came 16-19 mm through the fringe and 6-12 mm through
  the bags, while the shell itself stayed clear (stage3a-cutoffs-loops.json, 2026-11-27).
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
RIG = "Armature"
BODY = "HUM_F_NKD_Body_A_Mesh"
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")
SHELL = "MP_Cutoffs"
SHELL_TAGS, TRIM_TAGS = {1, 2, 3}, {4, 5}                 # create_mosh_pit_cutoffs.py REGION


def _zones(p):
    """Where the shell bridges a crease and the body's narrow blend would fold it: the seat over the cleft, reaching
    forward over the back of the crotch to y -0.012 ("seat-ext", the leotard's zone), and the crotch itself.
    [zones from the Aerobics leotard] The default, seat-ext and crotch, came from the 3a loop check (2026-11-27):
    seat-ext alone let the shell's crotch, whose neighbouring vertices copy opposite thighs, stretch 10-14 times in
    run, sprint and sit (the skin under it 3-6); adding the crotch brought it to 2-5 and took the folds out of idle
    and kneel; adding the groin put the skin 26 mm through the front in run. Tried and dropped: a hem that grips the
    thigh (the last 30 or 50 mm above it blended to the skin's weights 25 or 40 mm lower on the thigh), so the hem
    would ride on a lifted thigh: walk went from no skin through the shell to 12-14 mm, sit from 6.5 to 19-22, and
    the stretch doubled, while the fringe in kneel didn't change."""
    zones = {"seat": p.z < 1.03 and p.y < -0.03,
             "seat-ext": p.z < 1.03 and p.y < -0.012,
             "crotch": p.z < 0.99 and abs(p.x) < 0.04,
             "crotch-narrow": p.z < 0.97 and abs(p.x) < 0.015,
             "groin": p.z < 1.01 and p.y > 0 and abs(p.x) < 0.06}
    return any(zones[z] for z in ZONES)


ZONES = next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--zones=")), ["seat-ext", "crotch"])
ZONES = [z for z in ZONES if z]
SMOOTH = (_zones, 10, 0.5)
FOLLOW_SHELL = ["MP_PocketEdges", "MP_CoinPocket", "MP_Fly", "MP_Yoke", "MP_BackPockets", "MP_Loops", "MP_PocketBags",
                "MP_Fringe"]
PAST = (0.004, 0.012)       # m past the shell's edge, along it: all shell at 4 mm, all skin at 12 [mine]

rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
BW = sl.vertex_weights(body)
BV = sl.world_verts(body)


def share(i, bones):
    return sum(x for b, x in BW[i].items() if b.startswith(bones))


def skin_keep(side=0):
    return lambda tri, c: max(share(i, ARM_BONES) for i in tri.vertices) < 0.5 and c.x * side >= 0


SKIN = sl.SkinSource(body, skin_keep(), BW, BV)
SKIN_SIDE = {s: sl.SkinSource(body, skin_keep(s), BW, BV) for s in (-1, 1)}   # a leg's own skin, not the other thigh's


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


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
    print(f"OUT {obj.name}: {len(sel)} vertices smoothed ({iters} passes, zones {ZONES})")
    return [sl.finish(x) for x in w]


def region_verts(obj, tags):
    tag = obj.data.attributes["MP_Region"]
    out = set()
    for poly, t in zip(obj.data.polygons, tag.data):
        if t.value in tags:
            out |= set(poly.vertices)
    return out


if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
results = {}

shell = bpy.data.objects[SHELL]
V = sl.world_verts(shell)
w = [sl.finish(SKIN.weights_at(p)) for p in V]
if ZONES:
    w = smooth_weights(shell, w, *SMOOTH)
outer = region_verts(shell, SHELL_TAGS)
trim = region_verts(shell, TRIM_TAGS) - outer
tag = shell.data.attributes["MP_Region"]
src = sl.SkinSource(shell, keep=lambda t, c: tag.data[t.polygon_index].value in SHELL_TAGS, weights=w, verts=V)
for i in trim:
    w[i] = sl.finish(src.weights_at(V[i]))
print(f"OUT {SHELL}: {len(trim)} turned-edge vertices follow the outer shell")
results[SHELL] = w
sl.bind(shell, rig, w)
print("OUT", sl.summary(shell, w)[:300])

on_shell = sl.SkinSource(shell, keep=lambda t, c: tag.data[t.polygon_index].value in SHELL_TAGS, weights=w, verts=V)
for name in FOLLOW_SHELL:
    obj = bpy.data.objects[name]
    wn, past = [], 0
    for p in sl.world_verts(obj):
        q, nq, _, _ = on_shell.tree.find_nearest(p)
        d = p - q
        t = ss(*PAST, (d - nq * d.dot(nq)).length)
        x = sl.finish(on_shell.weights_at(p))
        if t > 0:
            past += 1
            x = sl.finish(sl.add(sl.add({}, x, 1 - t), SKIN_SIDE[1 if p.x >= 0 else -1].weights_at(p), t))
        wn.append(x)
    results[name] = wn
    sl.bind(obj, rig, wn)
    print(f"OUT {name}: {past} vertices past the shell take the skin's weights")
    print("OUT", sl.summary(obj, wn)[:200])

# ------------------------------------------------------------------ the belt (stage 3b, tools/create_mosh_pit_belt.py)
# The band follows the shorts under it at its nearest point (it lies 1.5 mm off them); the tail and its hole walls
# follow the band under them. The buckle is metal: one weight set, the band's at the buckle's centre, and the band and
# tail under it hand over to that set: all of it within BUCKLE_BLEND[0] of the centre (across), their own from
# BUCKLE_BLEND[1], at the front only (skinning.md, "Hand a rigid part over to the surface's own weights over a wide
# band": the Sock Hop buckle, 48 mm across, rigid to 26 mm and its own from 80 mm). This frame is 66 mm across, so
# both ends move out [mine]: 35 mm, 2 mm past the frame's side, and 95 mm, short of her left front loop's inner edge
# (x 90), where the tail is held.
if "MP_Belt" in bpy.data.objects:
    BUCKLE_BLEND = tuple(float(v) for v in next((a.split("=", 1)[1].split(",") for a in ARGS
                                                 if a.startswith("--buckle-blend=")), ("0.035", "0.095")))
    belt, buckle = bpy.data.objects["MP_Belt"], bpy.data.objects["MP_Buckle"]
    BTAG = belt.data.attributes["MP_Region"]
    VB = sl.world_verts(belt)
    band_v = region_verts(belt, {30})
    wb = [sl.finish(on_shell.weights_at(VB[i])) if i in band_v else {} for i in range(len(VB))]
    on_band = sl.SkinSource(belt, keep=lambda t, c: BTAG.data[t.polygon_index].value == 30, weights=wb, verts=VB)
    for i in range(len(VB)):
        if i not in band_v:
            wb[i] = sl.finish(on_band.weights_at(VB[i]))
    VK = sl.world_verts(buckle)
    centre = sum(VK, Vector()) / len(VK)
    W_BUCKLE = sl.finish(on_band.weights_at(centre))
    for i, q in enumerate(VB):
        t = ss(*BUCKLE_BLEND, abs(q.x - centre.x)) if q.y > 0 else 1.0
        if t < 1.0:
            wb[i] = sl.finish(sl.add(sl.add({}, wb[i], t), W_BUCKLE, 1 - t))
    results["MP_Belt"] = wb
    sl.bind(belt, rig, wb)
    print("OUT", sl.summary(belt, wb)[:300])
    results["MP_Buckle"] = [dict(W_BUCKLE) for _ in VK]
    sl.bind(buckle, rig, results["MP_Buckle"])
    print("OUT MP_Buckle rigid on", {b: round(x, 3) for b, x in W_BUCKLE.items()}, "blend", BUCKLE_BLEND)
    # The loops stay on the shorts' weights (FOLLOW_SHELL). Given the belt's where they lie over it, they crossed the
    # band no less at the centre back (that crossing was 0.4-0.8 mm into the loop, read as 11 mm by a plane metric) and
    # the shorts came 13.7 mm through the front loops in sneak against 5.0 (stage 3b, 2026-11-28).

# ------------------------------------------------------------------ the crop top and its pins (stage 3c)
# The top lies 4 mm off her torso as the Y2K tee does, which passed in game, and takes the tee's weights method
# (skinlib.fitted_top_weights, the tee's numbers): panels read skin the arm moves little, smoothed a little everywhere,
# more in the armpit and where it bridges (the cleavage, under the bust to the hem); its rims and facings follow the
# nearest panel vertex. No sleeves. Each pin is rigid: the top's weights averaged over the panel vertices under it
# (plan §6), so it tilts with the cloth under it.
NOT = ("Elbow", "Wrist", "Finger", "Thumb", "Cup", "Hip", "Knee")
TRIMS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--trims=")), "surface")
if "MP_CropTop" in bpy.data.objects:
    top = bpy.data.objects["MP_CropTop"]
    wt = sl.fitted_top_weights(top, body, "MP_Region", panel_tags=(40, 41), trims=TRIMS)
    results["MP_CropTop"] = wt
    sl.bind(top, rig, wt)
    print("OUT", sl.summary(top, wt)[:400])
    bad = [b for w in wt for b in w if b.startswith(NOT)]
    print("OUT MP_CropTop bones that should not be here:", sorted(set(bad)), len(bad))
    if "MP_Pins" in bpy.data.objects:
        pins = bpy.data.objects["MP_Pins"]
        VP = sl.world_verts(pins)
        parent = list(range(len(VP)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for poly in pins.data.polygons:
            vs = list(poly.vertices)
            for j in vs[1:]:
                parent[root(j)] = root(vs[0])
        islands = {}
        for i in range(len(VP)):
            islands.setdefault(root(i), []).append(i)
        VT = sl.world_verts(top)
        TTAG = top.data.attributes["MP_Region"]
        panel_v = sorted({i for poly, t in zip(top.data.polygons, TTAG.data) if t.value in (40, 41)
                          for i in poly.vertices})
        wp = [None] * len(VP)
        for ids in islands.values():
            c = sum((VP[i] for i in ids), Vector()) / len(ids)
            r = max((VP[i] - c).length for i in ids) + 0.002
            under = [i for i in panel_v if (VT[i] - c).length <= r]
            acc = {}
            for i in under:
                sl.add(acc, wt[i], 1.0 / len(under))
            w_pin = sl.finish(acc)
            for i in ids:
                wp[i] = dict(w_pin)
            print("OUT pin at (%.0f, %.0f, %.0f) mm, %d top vertices under it: %s" % (
                c.x * 1000, c.y * 1000, c.z * 1000, len(under), {b: round(x, 3) for b, x in w_pin.items()}))
        results["MP_Pins"] = wp
        sl.bind(pins, rig, wp)

if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
