"""Y2K Street Outfit: item-alone reference renders for the inventory icon art. Never saves.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/render_y2k_icon_refs.py -- [--item=tee|jeans|accessories] [--size=1024] [--samples=128] [--out=<dir>]

Each item is rendered on its own (no body) with iconref.py, textured with its stage-6 previews, which show the maps as
the builder stores them. The workbench is mirror-handed, so the pictures are flipped, as in game. They go to
projects/<slug>/review/icon-reference.png with a 64 px copy beside it (icon-reference-64.png); --out sends them elsewhere.
They are references for an image model (projects/y2k/icon-brief.md), not the icons.

The tee is drawn with the arms 20 degrees lower than at rest, so that its sleeves hang. The sunglasses and the waist
chain sit half a metre apart on the body, so they are shown as a set: the glasses standing on a table, the chain round
their front in two loops. The chain worn is a 246 x 184 mm ring, which leaves the 156 mm glasses small: its rings of
vertices are laid along a shorter double loop of the same length, as a chain is coiled; its links keep their size.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import iconref as ir  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
CACHE = ROOT / "reference/game/workbench"
rig = bpy.data.objects["Armature"]
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def pieces(*collections):
    return [o for c in collections for o in bpy.data.collections[c].objects if o.type == "MESH"]


def tee():
    objs = [ir.still(o, rig, sl.body_poses(rig)["arms-down-20"]) for o in pieces("Y2K_TeeItem")]
    ir.paint(objs, ir.preview_material("tee", CACHE / "build-y2k-tee-tex"))
    return objs, (.55, 1.0, .18)


def jeans():
    objs = [ir.still(o) for o in pieces("Y2K_JeansItem", "Y2K_Sneakers")]
    ir.paint(objs, ir.preview_material("jeans", CACHE / "build-y2k-tex"))
    return objs, (.55, 1.0, .18)


def box(objs):
    P = ir.points(objs)
    return P.min(0), P.max(0)


SIDES = 12                  # the chain's rings of vertices (tools/create_y2k_accessories.py, SECT12)


def coil(chain):
    """Lay the chain's rings of vertices along a double loop of the same length (mm below are mine): a first loop, then a
    wider one round it, crossing once with 4 mm between the strands' middles."""
    P = np.array([tuple(v.co) for v in chain.data.vertices])
    rings = P.reshape(-1, SIDES, 3)
    old = rings.mean(1)
    step = np.linalg.norm(np.roll(old, -1, 0) - old, axis=1)
    length, n = step.sum(), len(old)
    s = np.concatenate([[0], np.cumsum(step)[:-1]])
    u = np.linspace(0, 4 * math.pi, 4000, endpoint=False)
    ax, by, ecc = (float(x) for x in OPTS.get("coil", "60,40,9").split(","))

    def curve(k):
        return np.stack([k * (ax + ecc * np.cos(u / 2)) * np.cos(u), k * (by + ecc * np.cos(u / 2)) * np.sin(u), 2.0 * np.sin(u / 2) + 3.6], 1) / 1000
    k = 1.0
    for _ in range(30):
        C = curve(k)
        seg = np.linalg.norm(np.roll(C, -1, 0) - C, axis=1)
        k *= length / seg.sum()
    cum = np.concatenate([[0], np.cumsum(seg)])
    new = np.stack([np.interp(s, cum, np.append(C[:, d], C[0, d])) for d in range(3)], 1)

    def frames(line):
        T = np.roll(line, -1, 0) - np.roll(line, 1, 0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        a = np.array([0, 0, 1.0])
        out = []
        for i in range(n):
            a = a - T[i] * (a @ T[i])
            a /= np.linalg.norm(a)
            out.append((T[i], a, np.cross(T[i], a)))
        return np.array(out)
    F, G = frames(old), frames(new)
    local = np.einsum("rva,rka->rvk", rings - old[:, None], F)
    Q = np.einsum("rvk,rka->rva", local, G) + new[:, None]
    N = np.array([tuple(c.vector) for c in chain.data.corner_normals])
    ring_of = np.array([lp.vertex_index // SIDES for lp in chain.data.loops])
    N = np.einsum("lk,lka->la", np.einsum("la,lka->lk", N, F[ring_of]), G[ring_of])
    chain.data.vertices.foreach_set("co", Q.astype(np.float32).ravel())
    chain.data.normals_split_custom_set(N.tolist())
    Q = Q.reshape(-1, 3)
    ir.move([chain], Matrix.Translation(Vector((float(OPTS.get("cx", 0)), float(OPTS.get("cy", .035)), -float(Q[:, 2].min())))))
    print("OUT chain coiled: length %.0f mm, loops" % (length * 1000), [round(float(x) * 1000) for x in np.ptp(Q, axis=0)], "mm")


def accessories():
    src = bpy.data.objects
    frame, lens, chain = (ir.still(src["Y2K_" + n]) for n in ("GlassesFrame", "GlassesLenses", "WaistChain"))
    folder = CACHE / "build-y2k-accessories-tex"
    metal = ir.preview_material("accessories", folder)
    ir.paint([frame, chain], metal)
    ir.paint([lens], ir.preview_material("lens", folder, albedo="preview_glass.png", glass=True))
    lens.visible_shadow = lens.visible_diffuse = False
    coil(chain)
    # the glasses on the table, resting on the chain, their lenses toward the camera
    g = [frame, lens]
    lo, hi = box(g)
    mid = (lo + hi) / 2
    ir.move(g, Matrix.Translation(-Vector(mid)))
    ir.move(g, Matrix.Rotation(math.radians(float(OPTS.get("pitch", -8))), 4, "X"))
    lo, hi = box(g)
    ir.move(g, Matrix.Translation(Vector((float(OPTS.get("gx", 0)), float(OPTS.get("gy", 0)), -lo[2] + float(OPTS.get("gz", .0045))))))
    print("OUT glasses", [round(float(x) * 1000) for x in (hi - lo)], "mm")
    d = [float(x) for x in OPTS.get("dir", ".28,1.0,.45").split(",")]
    return [frame, lens, chain], d


EXPOSURE = dict(tee=-.75, jeans=-.25, accessories=.4)     # so that the white tee keeps its folds and the dark frame its form [mine]
SLUG = dict(tee="y2k-tee", jeans="y2k-jeans", accessories="y2k-accessories")
for key, make in dict(tee=tee, jeans=jeans, accessories=accessories).items():
    if OPTS.get("item") not in (None, key):
        continue
    cam = ir.setup(int(OPTS.get("size", 1024)), int(OPTS.get("samples", 128)), env=OPTS.get("env", "studio.exr"), env_power=float(OPTS.get("envpower", .30)))
    objs, direction = make()
    out = Path(OPTS["out"]).resolve() / f"icon-{key}.png" if "out" in OPTS else ROOT / "projects" / SLUG[key] / "review/icon-reference.png"
    print("OUT", key, out, ir.render(objs, cam, direction, out, exposure=float(OPTS.get("exposure", EXPOSURE[key]))))
    for o in objs:
        bpy.data.objects.remove(o)
