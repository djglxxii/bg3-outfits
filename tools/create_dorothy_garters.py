"""Dorothy clothes v2, stage 3a: garter straps with a slider and a clip on the stocking's lace welt.

New in the redo (review/stage1-redo-plan.md, approved 2026-11-18; v1 built a strap and a flat tab inside
create_dorothy_shorts.py). The turnaround's front view and the photo show one white elastic strap per leg
on the front of the thigh, from under the shorts' frill to the stocking top, a little toward the outer side
(art/source/reference/turnaround-landmarks.json). Sizes are [prelim] until the user approves the review.

Objects (collection DOR_Garment), left leg first, then the right built in a mirrored frame with the same
face order (uvlib.mirror_uvs):
  DOR_Garters          elastic strap: 1.5 mm off the skin, up under the shorts, rising over the welt's top
                       edge, then folded over the clip's top bar (Cloth_Secondary)
  DOR_GarterHardware   the clip plate on the welt with its button, and a slider on the strap (Metal_Primary)
Region tags (DOR_Region): strap 1; plate 2, button 3, slider 4.
Since the v3 fold pass (2026-11-19) the clip rides the welt's pulled-up peak: welt_lift() measures it on the
stocking, so run create_dorothy_stockings.py first.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_garters.py -- [--save]
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = 0.001

PHI = math.radians(170)     # 180 front, 90 outer side: 10 deg toward the outer side [prelim: front view, both
                            # legs 2.5-3 px outer of the thigh's centre]
STRAP_W = 14 * MM           # [prelim] front view 3.5 px (15 mm), photo 10-12 mm
STRAP_T = 0.8 * MM          # elastic [mine]
STRAP_N = 1.5 * MM          # off the skin, as v1 (under the frill's hidden top 2.5 and the shorts' 5)
Z_STRAP_TOP = 0.968         # hidden under the shorts (front hem about 0.962 [prelim]); 0.975 put the end cap
                            # across the first row at the hip crease [mine]
Z_RISE = (0.805, 0.786)     # the strap leaves the skin to pass over the welt's top edge (0.778)
Z_EDGE = 0.7772             # just under the stocking's top ring: the edge's radius
ON_STOCKING = 0.9 * MM      # strap over the welt and the plate, before settling
# The plate sits wholly on the welt, its top 1.5 mm under the stocking's top ring (0.778).
PLATE = dict(top=0.7765, bottom=0.7555, w=15 * MM, t=0.9 * MM, lift=0.35 * MM, round_r=6.5 * MM)  # [mine]
FOLD = 0.7690               # the strap's folded end, over the plate's top part
BUTTON = dict(z=0.7615, r=3.4 * MM, profile=[(0.95, 0.5), (0.7, 1.15), (0.0, 1.45)], sides=16)
SLIDER = dict(z=0.848, h=9 * MM, w=18 * MM, t=0.9 * MM)
REGION_STRAP, REGION_PLATE, REGION_BUTTON, REGION_SLIDER = 1, 2, 3, 4
BK, X = Vector((0, -1, 0)), Vector((1, 0, 0))

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
stock = bpy.data.objects["DOR_Stockings"]
assert stock.get("dor_v2"), "build the v2 stockings first"
rig = bpy.data.objects["Armature"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
b_tree = BVHTree.FromPolygons(BV, BF, all_triangles=True)
SV, SF = ml.world_mesh(stock)
s_tree, _ = ml.tree_any(SV, SF)

# Since 2026-11-19 the clip pulls the welt's top up into a peak (create_dorothy_stockings.py CLIP_PEAK): the
# plate, button, fold and the strap's rise over the edge move up with it, by the stocking's own top at PHI.
Z_WELT_TOP = 0.778          # the stocking's top ring away from the clip


def archive_v1(name):
    obj = bpy.data.objects.get(name)
    if obj is None or obj.get("dor_v2"):
        return False
    coll = bpy.data.collections.get("DOR_Garment_v1") or bpy.data.collections.new("DOR_Garment_v1")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    mw = obj.matrix_world.copy()
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    for m in [m for m in obj.modifiers if m.type == "ARMATURE"]:
        obj.modifiers.remove(m)
    obj.parent = None
    obj.matrix_world = mw
    obj.name = obj.data.name = "v1_" + name
    obj.hide_render = obj.hide_viewport = True
    return True


archived = archive_v1("DOR_Garters")


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def axis_at(z, side):
    sfx = "_L" if side > 0 else "_R"
    hip, knee = joint("Hip" + sfx), joint("Knee" + sfx)
    a = hip.lerp(knee, (hip.z - z) / (hip.z - knee.z))
    a.z = z
    return a


def outer_hit(tree, a, d, maxd=0.25):
    """The outermost surface along d from a, and its outward normal."""
    best, origin, left = None, a.copy(), maxd
    while left > 0:
        hit, nrm, _, dist = tree.ray_cast(origin, d, left)
        if hit is None:
            break
        best = (hit, nrm if nrm.dot(d) > 0 else -nrm)
        left -= dist + 1e-5
        origin = hit + d * 1e-5
    return best


def direction(phi, side):
    return BK * math.cos(phi) + X * (side * math.sin(phi))


def welt_lift():
    """How far the stocking's top edge rises at the clip: its highest vertex within 3 deg of PHI (left leg)."""
    a = axis_at(0.78, 1)
    best = Z_WELT_TOP
    for v in SV:
        if v.x <= 0 or v.z < 0.75:
            continue
        ang = math.atan2(v.x - a.x, -(v.y - a.y))
        if abs(math.remainder(ang - PHI, math.tau)) < math.radians(3):
            best = max(best, v.z)
    return best - Z_WELT_TOP


LIFT = welt_lift()
Z_RISE = (Z_RISE[0] + LIFT, Z_RISE[1] + LIFT)
Z_EDGE += LIFT
PLATE["top"] += LIFT
PLATE["bottom"] += LIFT
FOLD += LIFT
BUTTON["z"] += LIFT


def section(z, side, width, n_across, mode):
    """(point, normal) across the strap at height z, inner edge to outer edge. mode 'skin' lies STRAP_N off
    the body; 'stocking' on the stocking; between Z_RISE the strap blends from one to the other."""
    a = axis_at(z, side)
    r = (outer_hit(b_tree, a, direction(PHI, side))[0] - a).length
    out = []
    for k in range(n_across):
        f = k / (n_across - 1) - 0.5
        d = direction(PHI + f * width / r, side)
        hb, nb = outer_hit(b_tree, a, d)
        pb = hb + nb * STRAP_N
        if mode == "skin":
            out.append((pb, nb))
            continue
        if mode == "stocking":
            hs = outer_hit(s_tree, a, d)
            out.append((hs[0] + hs[1] * ON_STOCKING, hs[1]))
            continue
        # Rising to pass over the welt's top edge: out to the edge's radius (read just under the top) by
        # Z_RISE[1], so no face crosses the edge.
        a_e = axis_at(Z_EDGE, side)
        he = outer_hit(s_tree, a_e, d)
        r_edge = (he[0] - a_e).length + ON_STOCKING
        s = ml.smoothstep(Z_RISE[0], Z_RISE[1], z)
        rb = (pb - a).length
        p = a + d * max(rb, rb + (r_edge - rb) * s)
        out.append((p, nb.lerp(he[1], s).normalized()))
    return out


def build(side):
    """Strap, plate, button and slider for one leg (side-local: x mirrored on the right)."""
    strap, hw = ml.Part(), ml.Part()
    # Plate: a 'strap' 15 mm wide on the welt with a rounded bottom (sections narrow to the bottom).
    zs = [PLATE["top"] - (PLATE["top"] - PLATE["bottom"]) * i / 10 for i in range(11)]
    secs = []
    for z in zs:
        below = z - PLATE["bottom"]
        w = PLATE["w"] if below >= PLATE["round_r"] else 2 * math.sqrt(max(
            0.0, PLATE["round_r"] ** 2 - (PLATE["round_r"] - below) ** 2)) * PLATE["w"] / (2 * PLATE["round_r"])
        w = max(w, 3 * MM)
        secs.append([(p + n * (PLATE["lift"] - ON_STOCKING), n) for p, n in section(z, side, w, 5, "stocking")])
    pv, pf, plate_lift, plate_top = ml.lay_strap(secs, [s_tree], PLATE["t"], lift=0.0)
    hw.add(pv, pf, [REGION_PLATE] * len(pf))
    plate_tree, _ = ml.tree_any(pv, pf)
    # Button: a dome on the plate's lower part.
    a = axis_at(BUTTON["z"], side)
    hit = outer_hit(plate_tree, a, direction(PHI, side))
    bv, bf, _, _ = ml.dome([plate_tree], hit[0], hit[1], BUTTON["r"], BUTTON["sides"], BUTTON["profile"],
                           handed=side)
    hw.add(bv, bf, [REGION_BUTTON] * len(bf))
    # Strap: from under the shorts down over the welt's top edge, folded over the plate's top.
    zs = [Z_STRAP_TOP - (Z_STRAP_TOP - 0.81 - LIFT) * i / 14 for i in range(15)]
    zs += [z + LIFT for z in (0.800, 0.794, 0.789, 0.785, 0.7815, 0.779, 0.7765, 0.774, 0.7715)] + [FOLD]
    secs = []
    for z in zs:
        mode = "skin" if z > Z_RISE[0] else ("rise" if z > PLATE["top"] else "stocking")
        secs.append(section(z, side, STRAP_W, 5, mode))
    sv, sf, strap_lift, strap_top = ml.lay_strap(secs, [s_tree, plate_tree, b_tree], STRAP_T, lift=0.0)
    strap.add(sv, sf, [REGION_STRAP] * len(sf))
    strap_tree, _ = ml.tree_any(sv, sf)
    # Slider: a small plate on the strap.
    zs = [SLIDER["z"] + SLIDER["h"] / 2 - SLIDER["h"] * i / 4 for i in range(5)]
    secs = []
    for z in zs:
        sec = section(z, side, SLIDER["w"], 5, "skin")
        secs.append([(p + n * STRAP_T, n) for p, n in sec])
    lv, lf, slider_lift, _ = ml.lay_strap(secs, [strap_tree, b_tree], SLIDER["t"])
    hw.add(lv, lf, [REGION_SLIDER] * len(lf))
    return strap, hw, dict(plate_lift=plate_lift, strap_lift=strap_lift, slider_lift=slider_lift)


# The right leg is built with side = -1 (directions mirrored). strap_n and dome orient every face outward,
# so its faces come out reversed relative to the left's, as uvlib.mirror_uvs expects (checked below).
left_strap, left_hw, info_l = build(1)
right_strap, right_hw, info_r = build(-1)
straps, hws = ml.Part(), ml.Part()
for p in (left_strap, right_strap):
    straps.extend(p)
for p in (left_hw, right_hw):
    hws.extend(p)


def check_mirror(part, n_left, name):
    bad = []
    for f in range(n_left):
        a, b = ml.newell(part.verts, part.faces[f]), ml.newell(part.verts, part.faces[f + n_left])
        if a.length > 1e-14 and b.length > 1e-14 and Vector((-b.x, b.y, b.z)).dot(a) <= 0:
            bad.append(f)
    regions = sorted({part.tags[f] for f in bad})
    assert len(part.faces) == 2 * n_left and not bad, \
        f"{name}: {len(bad)} right faces don't mirror the left (regions {regions}, faces {bad[:12]})"


check_mirror(straps, len(left_strap.faces), "strap")
check_mirror(hws, len(left_hw.faces), "hardware")

o1, t1 = ml.make_object("DOR_Garters", straps, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region")
o2, t2 = ml.make_object("DOR_GarterHardware", hws, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region",
                        sharp_angle=40)
o1["dor_v2"] = o2["dor_v2"] = True
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True)
          for n in ("DOR_Garters", "DOR_GarterHardware", "DOR_Stockings", "DOR_StockingBows")}
own, pairs = ml.crossings(meshes)
v1 = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ("DOR_Shorts", "DOR_ShortsLace")
      if bpy.data.objects.get(n)}
_, v1_pairs = ml.crossings({**{n: meshes[n] for n in ("DOR_Garters", "DOR_GarterHardware")}, **v1},
                           against=list(v1))
offs = ml.skin_offsets([v for v in meshes["DOR_Garters"][0] if v.z > Z_RISE[0]], b_tree)
print("OUT v1 archived" if archived else "OUT v1 already archived")
print(f"OUT tris strap {t1} hardware {t2}; lifts L {info_l} R {info_r}; clip raised {LIFT / MM:.1f} mm with the welt")
print(f"OUT self crossings {own}; pairs {pairs or 'none'}")
print(f"OUT strap on skin, offset mm min {offs.min():.2f} max {offs.max():.2f}")
print(f"OUT against the v1 shorts and frill (rebuilt at 3b): {v1_pairs or 'none'}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
