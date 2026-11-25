"""Y2K Street Outfit, sunglasses and waist chain, test build (projects/y2k/review/stage1-plan.md §26.4 step 1): crude pieces. RETIRED: replaced by create_y2k_accessories.py; kept as the record of build 1.0.0.6.

Not the item's art. It is only to learn in game whether Larian's monocle glass (Base_Glass_Simple, the builder's
glass_suffix) draws as see-through glass on an equipped item, blended or dithered, whether a one-sided lens disappears from
behind, how an Underwear-slot item sits with the tee and jeans, and how one pair of glasses sits on different heads.

- Glasses: plain ovals on the median of the 31 heads (plan §26.2): eye line z 1.7174, lens plane 16 mm in front of the
  eyes. Lens 50 x 32 mm, centres +-34.5 mm, 9 mm under the eye line, frame 139 mm wide [sheet, 0.206 mm a pixel in the
  face tile]. Wire 1.6 mm. Temples straight to 1.738 m over the ears [mine]. Rigid, Head_M 1.0.
- The two lenses differ on purpose. Wearer's left: one sheet, flat alpha 0.65, roughness 0.15. Wearer's right: a front and
  a back sheet, alpha 0.90 at the top to 0.30 at the bottom, roughness 0.5 as on Larian's monocle.
- Chain: a plain 2.4 mm tube round the hips, 30 mm over the jeans' waistband in front, 45 at the sides, 40 behind, weights
  from the body under it.
- Flat maps: frame Metal_Primary, chain Metal_Secondary (256), glass 256.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/create_y2k_accessories_test.py -- [--export] [--save-as=<blend>]
The workbench is never saved. --export overwrites the project's mesh and textures: don't run it on the real item.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
PROJECT = ROOT / "projects/y2k-accessories"
MODULE = "Y2KAccessories"
COLL = "Y2K_AccessoriesTest"
EYE = Vector((0.0312, 0.0863, 1.7174))       # the median eye's front [measured on 31 heads]
PLANE, LX, LZ, HW, HH = EYE.y + .016, .0345, EYE.z - .009, .025, .016
WIRE, CHAIN_R = .0008, .0012
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]


def catmull(pts, n):
    """A smooth open curve through the points, n samples at even arc length."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        for k in range(24):
            t = k / 24
            a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2])
    return resample(out, n)


def resample(pts, n, closed=False):
    P = np.array([tuple(p) for p in pts] + ([tuple(pts[0])] if closed else []))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    q = np.linspace(0, s[-1], n + (1 if closed else 0))
    return [Vector(p) for p in np.stack([np.interp(q, s, P[:, k]) for k in range(3)], 1)[:n]]


def pipe(path, r, sides, closed):
    """A round tube along the path (parallel-transport frames, closed without a twist), with one UV block (u, v 0..1)."""
    n = len(path)
    T = [(path[(i + 1) % n] - path[i - 1]).normalized() if closed or 0 < i < n - 1
         else (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized() for i in range(n)]
    side = T[0].orthogonal().normalized()
    frames = []
    for i in range(n):
        side = (side - T[i] * side.dot(T[i])).normalized()
        frames.append((side.copy(), T[i].cross(side)))
    twist = 0.0
    if closed:
        s = (side - T[0] * side.dot(T[0])).normalized()
        a, b = frames[0]
        twist = math.atan2(s.dot(b), s.dot(a))
    V, F, UV = [], [], []
    for i, (a, b) in enumerate(frames):
        for k in range(sides):
            t = math.tau * k / sides - (twist * i / n if closed else 0)
            V.append(path[i] + (a * math.cos(t) + b * math.sin(t)) * r)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(sides):
            k1 = (k + 1) % sides
            F.append((i * sides + k, i * sides + k1, j * sides + k1, j * sides + k))
            UV.append([(k / sides, i / n), ((k + 1) / sides, i / n), ((k + 1) / sides, (i + 1) / n), (k / sides, (i + 1) / n)])
    if not closed:
        for i, sign in ((0, -1), (n - 1, 1)):
            V.append(path[i] + T[i] * (sign * r * .6))
            for k in range(sides):
                k1 = (k + 1) % sides
                f = (i * sides + k, i * sides + k1, len(V) - 1)
                F.append(f if sign > 0 else f[::-1])
                UV.append([(.5, .5)] * 3)
    return V, F, UV


def build(name, chunks, block, weights):
    """chunks: (verts, faces, uvs); block: the piece's UV rectangle; weights(v) -> dict."""
    V, F, U = [], [], []
    for v, f, u in chunks:
        F += [tuple(i + len(V) for i in q) for q in f]
        V += v
        U += u
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], F)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    u0, v0, u1, v1 = block
    for p, q in zip(me.polygons, U):
        p.use_smooth = True
        for li, (u, v) in zip(p.loop_indices, q):
            uv.data[li].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    me.materials.append(mat)
    sl.bind(obj, rig, [weights(v) for v in V])
    return obj


coll = bpy.data.collections.new(COLL)
bpy.context.scene.collection.children.link(coll)
mat = bpy.data.materials.new("Y2K_AccessoriesTest")
HEAD = lambda v: {"Head_M": 1.0}   # noqa: E731


# --- glasses ---------------------------------------------------------------------------------------------------
def on_lens(sx, u, w):
    """A point of the lens surface: u across (outward), w up, metres from the lens centre. Wrapped round the face
    (6 degrees), leaning 8 degrees (the bottom nearer the face), 88 mm base curve: [mine]."""
    y = -(u * u + w * w) / (2 * .088) - u * math.tan(math.radians(6)) + w * math.tan(math.radians(8))
    return Vector((sx * (LX + u), PLANE + y, LZ + w))


frame, lenses = [], {}
for sx in (1, -1):
    rim = [on_lens(sx, HW * math.cos(t), HH * math.sin(t)) for t in np.linspace(0, math.tau, 48, endpoint=False)]
    frame.append(pipe(rim, WIRE, 8, True))
    outer = on_lens(sx, HW, 0)
    hinge = Vector((sx * .0695, outer.y - .004, LZ + .003))
    frame.append(pipe(catmull([outer, Vector((sx * .0655, outer.y - .0005, LZ + .0015)), hinge], 8), WIRE * 1.4, 8, False))
    frame.append(pipe(catmull([hinge, Vector((sx * .0725, .040, 1.7240)), Vector((sx * .0730, .010, 1.7345)),
                               Vector((sx * .0725, -.010, 1.7340)), Vector((sx * .0700, -.028, 1.7180))], 24), WIRE, 8, False))
    inner = on_lens(sx, -HW, -.004)
    pad = Vector((sx * .0080, inner.y - .006, LZ - .0055))
    frame.append(pipe(catmull([inner, inner + Vector((0, -.004, -.001)), pad], 6), WIRE * .6, 6, False))
    frame.append(pipe([pad + Vector((0, 0, .0035)), pad, pad - Vector((0, 0, .0035))], .0018, 8, False))
    # the lens: a fan of rings a little inside the wire's middle; V up, U outward, each lens its own half of the map
    R, S = 6, 32
    V = [on_lens(sx, 0, 0)]
    W = [(0.0, 0.0)]
    for r in range(1, R + 1):
        for s in range(S):
            t = math.tau * s / S
            u, w = HW * r / R * math.cos(t), HH * r / R * math.sin(t)
            V.append(on_lens(sx, u, w))
            W.append((u, w))
    F = [(0, 1 + s, 1 + (s + 1) % S) for s in range(S)]
    F += [(1 + (r - 1) * S + s, 1 + r * S + s, 1 + r * S + (s + 1) % S, 1 + (r - 1) * S + (s + 1) % S) for r in range(1, R) for s in range(S)]
    front = []
    for f in F:
        n = ml.newell(V, f)
        front.append(f if n.y > 0 else f[::-1])
    half = .52 if sx > 0 else .02                          # wearer's left: the right half of the map
    uvs = lambda fs: [[(half + .46 * (W[i][0] / HW * .5 + .5), .02 + .96 * (W[i][1] / HH * .5 + .5)) for i in f] for f in fs]   # noqa: E731
    chunks = [(V, front, uvs(front))]
    if sx < 0:                                             # the wearer's right lens also has a back sheet
        back = [f[::-1] for f in front]
        chunks.append(([v + Vector((0, -.0006, 0)) for v in V], back, uvs(back)))
    lenses[sx] = chunks
bridge = [on_lens(-1, -HW * .94, HH * .34), Vector((-.0055, PLANE + .0035, LZ + .0085)), Vector((.0055, PLANE + .0035, LZ + .0085)),
          on_lens(1, -HW * .94, HH * .34)]
frame.append(pipe(catmull(bridge, 14), WIRE, 8, False))

# --- chain -----------------------------------------------------------------------------------------------------
BV, BF = ml.world_mesh(body)
bt = ml.tree(BV, BF)
wb = np.array([bpy.data.objects["Y2K_Waistband"].matrix_world @ v.co for v in bpy.data.objects["Y2K_Waistband"].data.vertices])
wang = np.arctan2(wb[:, 1] - .005, wb[:, 0])
N = 360
angles = np.linspace(0, math.tau, N, endpoint=False)
top = np.array([wb[np.abs((wang - a + math.pi) % math.tau - math.pi) < .06, 2].max() for a in angles])
k = np.exp(-.5 * (np.arange(-40, 41) / 14) ** 2)
top = np.convolve(np.concatenate([top[-40:], top, top[:40]]), k / k.sum(), "valid")
rise = np.where(np.sin(angles) > 0, .030 + .015 * (1 - np.sin(angles)), .045 + .005 * np.sin(angles))
ring = []
for a, z in zip(angles, top + rise):
    d = Vector((math.cos(a), math.sin(a), 0))
    o = Vector((0, .005, z))
    hit = bt.ray_cast(o + d * .25, -d, .25)[0]
    ring.append((hit - o).length)
path = [Vector((0, .005, z)) + Vector((math.cos(a), math.sin(a), 0)) * (r + CHAIN_R + .0008) for a, z, r in zip(angles, top + rise, ring)]
src = sl.SkinSource(body)
chain = pipe(resample(path, 320, True), CHAIN_R, 8, True)
fr = build(f"HUM_F_ARM_{MODULE}_Frame", frame, (.02, .02, .48, .98), HEAD)
ch = build(f"HUM_F_ARM_{MODULE}_Chain", [chain], (.52, .02, .98, .98), lambda v: sl.finish(src.weights_at(v)))
ln = build(f"HUM_F_ARM_{MODULE}_Lens", lenses[1] + lenses[-1], (0, 0, 1, 1), HEAD)
for o in (fr, ch, ln):
    bt2 = [bt.find_nearest(o.matrix_world @ v.co) for v in o.data.vertices]
    print(f"OUT {o.name}: {len(o.data.vertices)} vertices, {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangles, "
          f"nearest body {min(x[3] for x in bt2) * 1000:.2f} mm")
print("OUT chain length %.0f mm, z %.4f..%.4f" % (1000 * sum((Vector(path[i]) - Vector(path[i - 1])).length for i in range(N)),
                                                  min(p.z for p in path), max(p.z for p in path)))

# --- maps ------------------------------------------------------------------------------------------------------
if "--export" in ARGS:
    S = 256
    u = (np.arange(S) + .5) / S
    left = np.broadcast_to(u[None] < .5, (S, S))           # the atlas's left half: the frame, the chain on the right
    img = lambda *c: np.broadcast_to(np.array(c, np.float32), (S, S, 4)).copy()   # noqa: E731
    tex = PROJECT / "art/textures"
    tl.write_png(tex / "BM.png", img(.8, .8, .8, 1))
    tl.write_png(tex / "NM.png", img(0, .5, 1, .5))
    tl.write_png(tex / "PM.png", img(1, .28, 1, 1))
    m = img(*tl.CONES["Metal_Primary"], 1)
    m[~left] = (*tl.CONES["Metal_Secondary"], 1)
    tl.write_png(tex / "MSK.png", m)
    brown = np.array([.105, .058, .030], np.float32)       # linear: the builder stores BM.png as linear values
    g = img(*brown, .65)
    g[left, 3] = np.broadcast_to((.30 + .60 * u)[:, None], (S, S))[left]        # wearer's right: 0.30 at the bottom to 0.90 at the top
    tl.write_png(tex / "Glass_BM.png", g)
    tl.write_png(tex / "Glass_NM.png", img(0, .5, 1, .5))
    p = img(0, .15, 1, 1)
    p[left, 1] = .5
    tl.write_png(tex / "Glass_PM.png", p)
    (PROJECT / "art/material.json").write_text(json.dumps({
        "shader": "CHAR_BASE", "normal_encoding": "bg3-ag", "mask_slots": [], "glass_suffix": "_Lens",
        "colors": {"Metal_Primary": [.14, .13, .125], "Metal_Secondary": [.86, .62, .30]}}, indent=2) + "\n", encoding="utf-8")
    # --- GLB -------------------------------------------------------------------------------------------------------
    scene = bpy.data.scenes.new("Export_" + MODULE)
    for order, o in enumerate((fr, ch, ln), 1):
        o.data.ls_properties.export_order = order
        coll.objects.unlink(o)
        scene.collection.objects.link(o)
    scene.collection.objects.link(rig)
    bpy.context.window.scene = scene
    for o in scene.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = fr
    lp = scene.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"HUM_F_{MODULE}_Rig", False, 3
    out = PROJECT / "art/mesh/HUM_F.glb"
    out.parent.mkdir(parents=True, exist_ok=True)
    assert bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_materials="NONE", use_selection=True,
                                     use_active_scene=True, export_tangents=True, export_animations=False,
                                     export_vertex_color="NONE") == {"FINISHED"}
    print("OUT exported", out)
if "save-as" in OPT:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(OPT["save-as"]).resolve()), copy=True)
