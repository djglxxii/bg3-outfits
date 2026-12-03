"""Pop Princess Outfit: the skirt's block-out posed in the game's loops (stage 2, before the plan's numbers).

The approved pack's outline (projects/pop-princess/reference/pack/skirt-outline.json, tools/refpack_outline.py) as a
smooth bell from the waistband to the hem, eased off the body where the body is wider, skinned as the Sock Hop skirt is
(.claude/skills/bg3-outfit-blender/references/cloth.md §3: the skin's weights over the held part with the thighs' share
given to the pelvis; below it the pelvis, with a share of the thighs at the hem). The held edge per column is where the
shape clears the body's own cloth colliders. The free part is rigid here: in game it is simulated and driven toward this
skinned shape, so what this shows is the shape the cloth is pulled to, not the cloth itself.

Each loop is sampled at 30 frames a second (long idles at most 90 samples, evenly). Per loop it prints:
- hands: how deep the hands' vertices sit inside the skirt's outline (the cloth must move off them, or covers them);
- legs: how far the body (no arms) stands out through the skirt, the held and the free part apart;
- seat: of the skin behind and under the hips that a thong leaves bare (z 0.86-1.08, behind the hip joints), the share
  not covered by the skirt seen from behind at the game's camera pitch (40 degrees down) [mine], level, and from 20
  degrees below.
It renders the worst frames to a sheet. The workbench is not changed or saved.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/pop_princess_skirt_blockout.py -- [--out=projects/pop-princess/review/skirt-blockout]
  python tools/tile_sheet.py projects/pop-princess/review/skirt-blockout.json projects/pop-princess/review/skirt-blockout-sheet.png
      [--hem=0.850] [--legs=0.30] [--narrow=0] [--loops=all] [--baseline=1]

--baseline=1 runs every measure on the Sock Hop skirt too (its proxy, the outside the game simulates; passed in game,
docs/validation.md), so each number has one the user has seen in game beside it.

--narrow=<mm> takes that much off the half-width at hand height (z 0.86-0.98, at the sides only), for an A/B.
The outline below z 0.88 is held at the rows just above it (the pictures' hem curls under there) [mine].
Coordinates are Blender's (x her left, y front, z up, metres) unless a name says glTF.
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
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import pop_princess_lib as pl  # noqa: E402
from cloth_cover import accessor  # noqa: E402
from pop_princess_lib import BF, BPg, BV, BW, G, NAMES, NI, arm, hand, skel, skin  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
OUT = ROOT / OPT.get("out", "projects/pop-princess/review/skirt-blockout")
pl.HEM = HEM = float(OPT.get("hem", pl.HEM))
TOPZ = pl.TOPZ
LEGS = float(OPT.get("legs", 0.30))         # thighs' share at the hem: Sock Hop's B, passed in game [example]
NARROW = float(OPT.get("narrow", 0)) / 1000
COLS = 72                                   # columns round [mine]
LOOPS = [("HUM_F", "IDLE_Still_Peace_01"), ("HUM_F", "LOCO_Walk_F_Peace_01"), ("HUM_F", "LOCO_Run_F_Peace_01"),
         ("HUM_F", "LOCO_Sprint_F_Combat_01"), ("HUM_F", "LOCO_Sneak_F_Combat_01"), ("HUM_F", "STAT_Sneak_Combat_01_Loop"),
         ("ELF_F", "IDLE_Still_Peace_01"), ("ELF_F", "LOCO_Walk_F_Peace_01"), ("ELF_F", "LOCO_Run_F_Peace_01"),
         ("ELF_F", "LOCO_Sprint_F_Combat_01")]
if OPT.get("loops", "all") != "all":
    LOOPS = [l for l in LOOPS if any(k in l[1] for k in OPT["loops"].split(","))]
# skin a thong leaves bare: behind the hip joints, buttocks and the backs of the upper thighs [mine]
hipy = (G @ skel.bind["Hip_L"][:3, 3])[1]
seat = (~arm) & (BV[:, 2] > 0.86) & (BV[:, 2] < 1.08) & (BV[:, 1] < hipy) & (np.abs(BV[:, 0]) < 0.18)
print(f"OUT body {len(BV)} vertices, {arm.sum()} arm, {hand.sum()} hand, {seat.sum()} seat; hip joint y {hipy:.3f}")
print(f"OUT outline: right view shifted {pl.SHIFT * 1000:.1f} mm; widest {2 * pl.half.max() * 100:.1f} cm at z "
      f"{pl.Z[pl.half.argmax()]:.3f}, deepest {(pl.yf - pl.yb).max() * 100:.1f} cm at z {pl.Z[(pl.yf - pl.yb).argmax()]:.3f}")

ang = 2 * np.pi * np.arange(COLS) / COLS
zs = np.round(np.arange(TOPZ, HEM - 1e-6, -0.01), 4)
if zs[-1] > HEM + 1e-4:
    zs = np.r_[zs, HEM]
SP = np.array([pl.section(z, a, NARROW) for z in zs for a in ang])
nr = len(zs)
SF = [(i * COLS + k, i * COLS + (k + 1) % COLS, (i + 1) * COLS + (k + 1) % COLS, (i + 1) * COLS + k)
      for i in range(nr - 1) for k in range(COLS)]
a, b, c = SP[SF[0][0]], SP[SF[0][1]], SP[SF[0][2]]           # winding: the first face's normal away from the axis
if np.cross(b - a, c - a) @ np.r_[a[:2] - [0, pl.centre_y(a[2])], 0] < 0:
    SF = [f[::-1] for f in SF]
edge = pl.held_edge(ang, NARROW)
held_rows = np.array([z > e - 0.02 for z in zs for e in edge])     # held: above the edge, plus the two 10 mm rings
print(f"OUT held edge: front {edge[COLS // 4]:.3f}, rear {edge[3 * COLS // 4]:.3f}, sides {edge[0]:.3f}/{edge[COLS // 2]:.3f}, "
      f"range {edge.min():.3f}..{edge.max():.3f}")
SW = pl.weights(SP, np.tile(edge, nr), LEGS)
SPg = SP @ G                                                       # Blender -> glTF
OURS = dict(P=SPg, W=SW, F=SF, held=held_rows)


def glb_skirt(path, name):
    """A shipped skirt (its proxy: the outside the game simulates) as the baseline: positions (glTF), dense weights on
    the body's bones, faces, and held = COLOR_0 red under a half."""
    b = path.read_bytes()
    n = int.from_bytes(b[12:16], "little")
    gg, rr = json.loads(b[20:20 + n]), b[28 + n:]
    m = next(m for m in gg["meshes"] if m["name"] == name)
    pr = m["primitives"][0]
    A = pr["attributes"]
    P = accessor(gg, rr, A["POSITION"]).astype(float)
    J = accessor(gg, rr, A["JOINTS_0"]).astype(int)
    W = accessor(gg, rr, A["WEIGHTS_0"]).astype(float)
    W /= W.sum(1, keepdims=True)
    red = accessor(gg, rr, A["COLOR_0"])[:, 0].astype(float)
    red /= max(1.0, red.max())
    nd = next(x for x in gg["nodes"] if x.get("mesh") == gg["meshes"].index(m))
    names = [gg["nodes"][j]["name"] for j in gg["skins"][nd.get("skin", 0)]["joints"]]
    Wd = np.zeros((len(P), len(NAMES)))
    for k in range(4):
        np.add.at(Wd, (np.arange(len(P)), [NI[names[j]] for j in J[:, k]]), W[:, k])
    F = [tuple(f) for f in accessor(gg, rr, pr["indices"]).astype(int).reshape(-1, 3)]
    Pb = P @ G.T
    print(f"OUT baseline {name}: {len(P)} vertices, z {Pb[:, 2].min():.3f}..{Pb[:, 2].max():.3f}, width "
          f"{np.ptp(Pb[:, 0]) * 100:.1f} cm, depth {np.ptp(Pb[:, 1]) * 100:.1f} cm, {int((red < .5).sum())} held")
    return dict(P=P, W=Wd, F=F, held=red < 0.5)


SKIRTS = {"ours": OURS}
if OPT.get("baseline", "1") == "1":
    SKIRTS["Sock Hop"] = glb_skirt(ROOT / "projects/sock-hop-dress/art/mesh/HUM_F.glb", "HUM_F_ARM_SockHopDress_Skirt_Proxy")

# --- the loops ----------------------------------------------------------------------------------------------------------
cam_dirs = {"40 down": Vector((0, -math.cos(math.radians(40)), math.sin(math.radians(40)))),
            "level": Vector((0, -1, 0)), "20 up": Vector((0, -math.cos(math.radians(20)), -math.sin(math.radians(20))))}


def anim_file(rig, loop):
    for d in ("reference/game/anims", "reference/game/anims-bulk/dae"):
        p = ROOT / d / f"{rig}_Rig_DFLT_{loop}.dae"
        if p.is_file():
            return p
    return None


def measure(deltas, sk):
    Bp = skin(BPg, BW, deltas) @ G.T
    Sp = skin(sk["P"], sk["W"], deltas) @ G.T
    SFk = sk["F"]
    T = BVHTree.FromPolygons([tuple(v) for v in Sp], SFk)
    root = G @ (deltas["Root_M"] @ skel.bind["Root_M"])[:3, 3]
    res = {"hand": 0.0, "hand_n": 0, "held": 0.0, "free": 0.0, "free_n": 0, "held_n": 0}
    lo, hi = Sp[:, 2].min() - 0.01, Sp[:, 2].max()
    for i in np.flatnonzero(((~arm) | hand) & (Bp[:, 2] > lo) & (Bp[:, 2] < hi)):
        p = Bp[i]
        u = np.r_[p[:2] - root[:2], 0]
        L = np.linalg.norm(u)
        if L < 1e-4:
            continue
        u /= L
        out = T.ray_cast(Vector(p), Vector(u), 1.0)
        if hand[i]:
            if out[0] is not None:
                dep = out[3]
                res["hand"] = max(res["hand"], dep)
                res["hand_n"] += dep > 0.005
            continue
        if out[0] is None:                                         # nothing outside it: through the skirt, or below the hem
            back = T.ray_cast(Vector(p), Vector(-u), L)
            if back[0] is not None:
                key = "held" if sk["held"][list(SFk[back[2]])].mean() > 0.5 else "free"
                res[key] = max(res[key], back[3])
                res[key + "_n"] += back[3] > 0.005
    sv = np.flatnonzero(seat)
    for name, d in cam_dirs.items():
        bare = sum(T.ray_cast(Vector(Bp[i]), d, 2.0)[0] is None for i in sv)
        res["seat " + name] = bare / len(sv)
    return res, Bp, Sp


results, worst = {}, {}
for rig, loop in LOOPS:
    path = anim_file(rig, loop)
    if path is None:
        print(f"OUT {rig} {loop}: no animation file")
        continue
    an = ap.Animation(path)
    times = np.arange(0, an.length + 1e-9, 1 / 30)
    if len(times) > 90:
        times = np.linspace(0, an.length, 90)
    deltas = [ap.world_deltas(skel, an, t) for t in times]
    for sname, sk in reversed(list(SKIRTS.items())):
        rs = [measure(d, sk)[0] for d in deltas]
        key = f"{rig} {loop}" + ("" if sname == "ours" else f" [{sname}]")
        agg = {"frames": len(rs), "hand_mm": max(r["hand"] for r in rs) * 1000,
               "hand_frames": sum(r["hand_n"] > 0 for r in rs),
               "held_mm": max(r["held"] for r in rs) * 1000, "held_frames": sum(r["held_n"] > 0 for r in rs),
               "free_mm": max(r["free"] for r in rs) * 1000, "free_frames": sum(r["free_n"] > 0 for r in rs)}
        for name in cam_dirs:
            agg["seat " + name] = max(r["seat " + name] for r in rs) * 100
        results[key] = agg
        pick = {"hand": int(np.argmax([r["hand"] for r in rs])), "legs": int(np.argmax([r["free"] + r["held"] for r in rs])),
                "seat": int(np.argmax([r["seat 40 down"] for r in rs]))}
        worst[key] = {k: (float(times[i]), path) for k, i in pick.items()}
        print(f"OUT {key}: {len(rs)} frames; hands up to {agg['hand_mm']:.0f} mm inside ({agg['hand_frames']} frames > 5 mm); "
              f"body through the held part {agg['held_mm']:.0f} mm ({agg['held_frames']}), the free part {agg['free_mm']:.0f} mm "
              f"({agg['free_frames']}); seat bare: 40 down {agg['seat 40 down']:.0f}%, level {agg['seat level']:.0f}%, "
              f"20 up {agg['seat 20 up']:.0f}%")
rest, _, _ = measure({n: np.eye(4) for n in NAMES}, OURS)
print(f"OUT rest: hands {rest['hand'] * 1000:.0f} mm inside; seat bare 40 down {rest['seat 40 down'] * 100:.0f}%, "
      f"level {rest['seat level'] * 100:.0f}%, 20 up {rest['seat 20 up'] * 100:.0f}%")

# --- the sheet ----------------------------------------------------------------------------------------------------------
scene = bpy.context.scene
for o in scene.objects:
    o.hide_render = True


def obj(name, V, F, rgba):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


bo = obj("bo_body", BV, BF, (0.62, 0.62, 0.62, 1))
so = obj("bo_skirt", SP, SF, (0.97, 0.80, 0.88, 1))
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity = "STUDIO", "MATERIAL", True
sh.show_backface_culling = False
scene.world = scene.world or bpy.data.worlds.new("w")
scene.world.use_nodes = False
scene.world.color = (1, 1, 1)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 400, 520
scene.render.image_settings.file_format = "PNG"
cd = bpy.data.cameras.new("bo_cam")
cd.type = "ORTHO"
cd.ortho_scale = 1.15
cam = bpy.data.objects.new("bo_cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
OUT.parent.mkdir(parents=True, exist_ok=True)
TILES = OUT.parent / "build-blockout"                              # staging: tools/tile_sheet.py makes the sheet from it
TILES.mkdir(exist_ok=True)
tiles = []


def shot(label, deltas, view):
    Bp, Sp = skin(BPg, BW, deltas) @ G.T, skin(SPg, SW, deltas) @ G.T
    bo.data.vertices.foreach_set("co", Bp.astype(np.float32).ravel())
    so.data.vertices.foreach_set("co", Sp.astype(np.float32).ravel())
    bo.data.update()
    so.data.update()
    root = G @ (deltas["Root_M"] @ skel.bind["Root_M"])[:3, 3]
    d = {"front": Vector((0, 1, 0.12)), "side": Vector((1, 0, 0.12)), "back": Vector((0, -1, 0.12)),
         "behind above": Vector((0, -math.cos(math.radians(40)), math.sin(math.radians(40))))}[view].normalized()
    c = Sp.mean(0)
    t = Vector((c[0], c[1], c[2] - 0.05))
    cam.location = t + d * 4
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    path = TILES / f"{len(tiles):02d}.png"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    tiles.append((label, path))


ident = {n: np.eye(4) for n in NAMES}
shot("rest, front", ident, "front")
shot("rest, side", ident, "side")
for key, view, what in (("HUM_F IDLE_Still_Peace_01", "front", "hand"), ("HUM_F LOCO_Walk_F_Peace_01", "front", "hand"),
                        ("HUM_F LOCO_Run_F_Peace_01", "side", "legs"), ("HUM_F LOCO_Sprint_F_Combat_01", "side", "legs"),
                        ("HUM_F STAT_Sneak_Combat_01_Loop", "behind above", "seat"),
                        ("HUM_F LOCO_Sneak_F_Combat_01", "side", "seat"), ("ELF_F LOCO_Run_F_Peace_01", "side", "legs")):
    if key in worst:
        t, path = worst[key][what]
        short = {"IDLE_Still": "idle", "LOCO_Walk": "walk", "LOCO_Run": "run", "LOCO_Sprint": "sprint", "LOCO_Sneak": "sneak walk",
                 "STAT_Sneak": "sneak crouch"}
        name = next(v for k, v in short.items() if k in key)
        shot(f"{key.split()[0]} {name}, worst {what} frame ({t:.2f} s), {view}", ap.world_deltas(skel, ap.Animation(path), t), view)
(OUT.parent / (OUT.name + ".json")).write_text(json.dumps({"hem": HEM, "legs": LEGS, "narrow_mm": NARROW * 1000,
    "held_edge": {"front": float(edge[COLS // 4]), "rear": float(edge[3 * COLS // 4]), "min": float(edge.min()),
                  "max": float(edge.max())},
    "rest": {k: float(v) for k, v in rest.items()}, "loops": results,
    "tiles": [(lab, str(p.relative_to(ROOT))) for lab, p in tiles]}, indent=1), encoding="utf-8")
print("OUT tiles", json.dumps([(lab, str(p)) for lab, p in tiles]))
