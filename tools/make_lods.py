"""Give an exported item its distance versions (LODs): art/mesh/<BODY>.glb gets simplified copies of its meshes.

  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=<slug> [body=HUM_F] [write=1] [out=<folder>]

Run it after the item's export script, which writes the close-up meshes only; running it again replaces the old levels. Blender
is used for its ray casts alone, no .blend is opened. Without write=1 nothing is written but the report (and, with out=, the
levels as a GLB there).

Settings, projects/<slug>/art/lods.json:
  {"levels": [{"from": 6, "tolerance_mm": 0.5}, {"from": 12, "tolerance_mm": 1.5}, ...],   # metres from the camera, and how far a level may stray
   "unseen_border_mm": 8,          # how much of the cloth nobody sees is kept round what shows
   "keep": ["Lens"]}               # meshes whose names end so keep all their triangles at every level (optional)

scripts/lodlib.py holds the method. What this adds:
- **Unseen triangles.** A triangle is dropped from every level when no ray from its middle or near its corners, on either side,
  gets out at rest, past the item's other meshes and the skin the game draws (the body without the regions the item
  masks); the triangles touching a seen one and `unseen_border_mm` of surface round them stay. Less leaves black teeth along the
  rims of pockets and waistbands. The close-up meshes keep everything.
- **Poses in the error:** two phases each of the game's run and sprint for this body, both arms raised forward and bent, and a
  bent, twisted spine, so joints keep their loops. With the run alone the seat of the Y2K jeans lost 3 mm in the sprint.
- **Layers:** near another layer (a patch, the far side of a thick edge, the skin) a level may stray by half the gap only, or half
  its tolerance where that is more, so nothing comes through. The report counts the spots where a layer does.
- **The measure** (review/lods.json, lods-<BODY>.json for a body other than HUM_F, and printed): for each level, how far the seen close-up surface lies from it at rest
  and in game poses it was not made with (walk, sprint), how far the texture slid, and what that is in pixels at the distance where the
  level starts (lodlib.pixels: 2160 lines, 30 degrees).
- **Skin:** triangles of the item's level that cross the drawn skin, at rest and in those poses, beside the close-up mesh's own.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import lodlib as ll  # noqa: E402

OPT = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
SLUG, BODY = OPT["project"], OPT.get("body", "HUM_F")
PROJECT = ROOT / "projects" / SLUG
GLB = PROJECT / f"art/mesh/{BODY}.glb"
SET = json.loads((PROJECT / "art/lods.json").read_text(encoding="utf-8"))
MATERIAL = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
# a body's own mask slots (material.json "bodies", bg3outfits/material.py): the Harlequin Costume's suit hides more skin
# than its bodysuit
MATERIAL["mask_slots"] = MATERIAL.get("bodies", {}).get(BODY, {}).get("mask_slots", MATERIAL.get("mask_slots", []))
LEVELS = SET["levels"]
RAYS = int(OPT.get("rays", 24))
# body hide regions by COLOR_0 green x 255 (docs/outfit-art-workflow.md, "Body hide regions"); the other slots are separate meshes
GREEN = {"Thighs": 185, "knees": 15, "shins": 36, "feet": 150, "Torso": 50}
RAY_START = 2e-5                                            # m off the surface: the Y2K layers lie as close as 0.11 mm
started = time.time()


def tick(what):
    print(f"OUT [{time.time() - started:5.1f} s] {what}", flush=True)


gltf, binary = ll.drop_lods(*ll.read_glb(GLB))
names = ll.joint_names(gltf, 0)
MESH = []
for i, m in enumerate(gltf["meshes"]):
    if ll.joint_names(gltf, i) != names:
        raise SystemExit(f"{m['name']} lists other bones than {gltf['meshes'][0]['name']}: export them on one armature")
    a = ll.mesh_arrays(gltf, binary, m)
    W = a["WEIGHTS_0"].astype(float)
    if a["WEIGHTS_0"].dtype != np.float32:
        W /= np.iinfo(a["WEIGHTS_0"].dtype).max
    MESH.append(dict(name=m["name"], P=a["POSITION"].astype(float), N=a["NORMAL"].astype(float), UV=a["TEXCOORD_0"].astype(float),
                     T=a["T"], J=a["JOINTS_0"].astype(int), W=W / np.maximum(W.sum(1, keepdims=True), 1e-9)))
tick(f"{SLUG} {BODY}: " + ", ".join(f"{m['name']} {len(m['T']):,} triangles" for m in MESH))

# ------------------------------------------------------------------------------------------------ poses, in glTF space
SK = anim_poses.Skeleton(BODY)
LOOPS = dict(walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
ANIM = {}


def game(tag, phase):
    if tag not in ANIM:
        ANIM[tag] = anim_poses.Animation(ROOT / f"reference/game/anims/{BODY}_Rig_DFLT_{LOOPS[tag]}.dae")
    return anim_poses.world_deltas(SK, ANIM[tag], ANIM[tag].length * phase)


def head(b):
    return SK.bind[b][:3, 3]


UP = np.array([0.0, 1.0, 0.0])
FORWARD = head("Toes_L") - head("Ankle_L")
FORWARD[1] = 0
FORWARD /= np.linalg.norm(FORWARD)
SIDE = np.cross(FORWARD, UP)


def turn(bone, axis, degrees):
    axis = axis / np.linalg.norm(axis)
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    R = np.eye(4)
    R[:3, :3] = np.eye(3) + s * K + (1 - c) * K @ K
    h = head(bone)
    R[:3, 3] = h - R[:3, :3] @ h
    return R


def synthetic(moves):
    """Deltas of a list of (bone, axis, degrees), all about the rest pose's axes and bone heads."""
    by = {}
    for b, axis, d in moves:
        by[b] = by.get(b, np.eye(4)) @ turn(b, axis, d)
    out = {}
    for b in SK.bones:
        m = np.eye(4)
        for a in SK.chain(b):
            m = m @ by.get(a, np.eye(4))
        out[b] = m
    return out


def toward(side, direction):
    """The axis that swings an upper arm toward a direction."""
    return np.cross(head("Elbow_" + side) - head("Shoulder_" + side), direction)


ARMS = [(f"Shoulder_{s}", toward(s, FORWARD), 70) for s in "LR"] + [(f"Elbow_{s}", np.cross(head("Wrist_" + s) - head("Elbow_" + s), FORWARD), 70) for s in "LR"]
SPINE = [("Spine1_M", SIDE, 12), ("Spine2_M", UP, 14), ("Chest_M", FORWARD, 8), ("Neck_M", UP, 20)] + [(f"Shoulder_{s}", toward(s, UP), 60) for s in "LR"]
FIT = {"run-a": game("run", 0.15), "run-b": game("run", 0.65), "sprint-c": game("sprint", 0.05), "sprint-d": game("sprint", 0.55),
       "arms": synthetic(ARMS), "spine": synthetic(SPINE)}
TEST = {"walk-a": game("walk", 0.1), "walk-b": game("walk", 0.6), "sprint-a": game("sprint", 0.3), "sprint-b": game("sprint", 0.8)}


def pose(m, deltas, joints=names):
    M = np.array([deltas.get(b, np.eye(4)) for b in joints])
    X = np.concatenate([m["P"], np.ones((len(m["P"]), 1))], 1)
    out = np.zeros((len(X), 3))
    for k in range(m["J"].shape[1]):
        out += m["W"][:, k:k + 1] * np.einsum("nij,nj->ni", M[m["J"][:, k]][:, :3], X)
    return out


# ------------------------------------------------------------------------------------------------ the drawn skin
FOLDER = ROOT / f"reference/game/bodies/{BODY}"
bg = json.loads((FOLDER / f"{BODY}_NKD_Body_A.gltf").read_text(encoding="utf-8"))
bb = (FOLDER / bg["buffers"][0]["uri"]).read_bytes()
hidden = [GREEN[s] for s in MATERIAL["mask_slots"] if s in GREEN]
SKIN = []
for i, m in enumerate(bg["meshes"]):
    a = ll.mesh_arrays(bg, bb, m)
    prof = m["extensions"]["EXT_lslib_profile"]
    g = a["COLOR_0"][:, 1].astype(float)
    g = g * 255 if a["COLOR_0"].dtype == np.float32 else g / np.iinfo(a["COLOR_0"].dtype).max * 255
    gone = np.zeros(len(a["T"]), bool)
    for h in hidden:
        gone |= (np.abs(g[a["T"]] - h) < 2.5).all(1)
    W = a["WEIGHTS_0"].astype(float)
    if a["WEIGHTS_0"].dtype != np.float32:
        W /= np.iinfo(a["WEIGHTS_0"].dtype).max
    SKIN.append(dict(names=ll.joint_names(bg, i), P=a["POSITION"].astype(float), T=a["T"][~gone], J=a["JOINTS_0"].astype(int), W=W / np.maximum(W.sum(1, keepdims=True), 1e-9),
                     until=prof.get("LODDistance", 0) or np.inf))
tick(f"skin drawn: {[len(s['T']) for s in SKIN]} triangles per level, regions hidden {[s for s in MATERIAL['mask_slots'] if s in GREEN]}")


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, t)) for t in T], all_triangles=True)


# ------------------------------------------------------------------------------------------------ what shows
blockers = [m for m in MESH if not m["name"].endswith(MATERIAL.get("glass_suffix") or "\0")] + [SKIN[0]]
offset, AP, AT = 0, [], []
for b in blockers:
    AP.append(b["P"])
    AT.append(b["T"] + offset)
    offset += len(b["P"])
ALL = tree(np.concatenate(AP), np.concatenate(AT))
k = np.arange(RAYS) + 0.5
DIRS = np.stack([np.sqrt(1 - (1 - k / RAYS) ** 2) * np.cos(k * 2.39996323), np.sqrt(1 - (1 - k / RAYS) ** 2) * np.sin(k * 2.39996323), 1 - k / RAYS], 1)


def seen(m):
    """Triangles with a way out from their middle or from near a corner, on either side."""
    P, T = m["P"], m["T"]
    spots = np.array([[1, 1, 1], [8, 1, 1], [1, 8, 1], [1, 1, 8]], float)
    C = np.einsum("sk,tkx->tsx", spots / spots.sum(1, keepdims=True), P[T])
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    size = np.linalg.norm(n, axis=1)
    out = np.zeros(len(T), bool)
    for t in np.flatnonzero(size > 1e-14):
        z = n[t] / size[t]
        x = np.cross(z, (1, 0, 0) if abs(z[0]) < 0.8 else (0, 1, 0))
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        ways = [DIRS @ np.stack([x, y, z * s]) for s in (1, -1)]
        out[t] = any(ALL.ray_cast(Vector(c + z * (s * RAY_START)), d, 3.0)[0] is None for c in C[t] for s, w in zip((1, -1), ways) for d in w)
    return out




border = SET.get("unseen_border_mm", 8) / 1000
for m in MESH:
    if m["name"].endswith(tuple(SET.get("keep", ())) or ("\0",)):
        m["keep"], m["seen"] = np.ones(len(m["T"]), bool), np.ones(len(m["T"]), bool)
        continue
    m["seen"] = seen(m)
    m["keep"] = ll.spread(m["P"], m["T"], m["seen"], border)
    tick(f"{m['name']}: {m['seen'].sum():,} of {len(m['T']):,} triangles can be seen at rest; {m['keep'].sum():,} kept with the border")

# ------------------------------------------------------------------------------------------------ gaps between layers
def gaps():
    """Per mesh and vertex, the distance along its normal to the next layer kept in the levels (another part of the item, its own
    back wall, or the drawn skin), outward ("out") and inward ("in"); inf beyond REACH. A wire's own far side is no layer."""
    tris, part, offset, first = [], [], 0, 0
    places = []
    for m in MESH:
        T = m["T"][m["keep"]]
        c = ll.components(m["P"], m["T"])
        wire = ll.levers(m["P"], m["N"], m["T"]) < ll.NORMAL_LEVER * WIRE
        m["part"], m["wire"] = np.zeros(len(m["P"]), int) - 1, wire
        m["part"][m["T"].reshape(-1)] = np.repeat(c, 3) + first
        tris.append(T + offset)
        part.append(c[m["keep"]] + first)
        places.append(m["P"])
        offset += len(m["P"])
        first += c.max() + 1
    tris.append(SKIN[0]["T"] + offset)
    part.append(np.full(len(SKIN[0]["T"]), -2))
    places.append(SKIN[0]["P"])
    P, T, part = np.concatenate(places), np.concatenate(tris), np.concatenate(part)
    bv = tree(P, T)
    F = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for m in MESH:
        m["out"], m["in"] = np.full(len(m["P"]), np.inf), np.full(len(m["P"]), np.inf)
        for v in np.unique(m["T"][m["keep"]]):
            for s, side in ((1, m["out"]), (-1, m["in"])):
                d = Vector(m["N"][v] * s)
                o = Vector(m["P"][v])
                gone = 0.0
                for _ in range(6):
                    q, _, t, far = bv.ray_cast(o + d * (gone + 1e-5), d, REACH - gone)
                    if q is None:
                        break
                    gone += far + 1e-5
                    if (part[t] != m["part"][v]) or (not m["wire"][v] and F[t] @ np.array(d) > 0 and gone > 2e-4):
                        side[v] = gone
                        break
        m["gap"] = np.minimum(m["out"], m["in"])


# [mine]: rounder than 1.5 mm is no wire; a level may use half of a gap, and may stray at least half its tolerance
WIRE, REACH, SHARE, LEAST = 0.15, 0.008, 0.5, 0.5
gaps()
for m in MESH:
    k = np.isfinite(m["gap"])
    tick(f"{m['name']}: {k.sum():,} of {len(k):,} vertices lie within {REACH * 1000:.0f} mm of another layer (median gap {np.median(m['gap'][k]) * 1000 if k.any() else 0:.2f} mm)")

# ------------------------------------------------------------------------------------------------ the levels
for m in MESH:
    posed = [pose(m, d) for d in FIT.values()]
    top = np.bincount(m["J"][np.arange(len(m["J"])), m["W"].argmax(1)], minlength=len(names))
    lead = m["J"][np.arange(len(m["J"])), m["W"].argmax(1)]
    lock = np.zeros(len(m["P"]), bool)
    if top.max() > 0.98 * len(m["P"]):                      # a mesh on one bone but for a few vertices needs them (Divine drops its weights)
        mixed = (m["W"] > 0).sum(1) > 1
        lock = (lead != top.argmax()) | (mixed & (mixed.sum() < 12))
    if m["name"].endswith(tuple(SET.get("keep", ())) or ("\0",)):
        m["levels"] = [m["T"]] * len(LEVELS)
        continue
    s = ll.Simplifier(m["P"], m["N"], m["UV"], m["T"][m["keep"]], posed, lock=lock, cap=m["gap"] * SHARE)
    m["metres_per_uv"] = s.metres_per_uv
    m["levels"] = []
    for level in LEVELS:
        s.run(level["tolerance_mm"] / 1000, least=level["tolerance_mm"] / 1000 * LEAST)
        m["levels"].append(s.triangles())
        tick(f"{m['name']}: {level['tolerance_mm']} mm -> {len(m['levels'][-1]):,} triangles")


# ------------------------------------------------------------------------------------------------ the measure
def measure(m, T, P=None):
    """mm from the seen close-up surface (its triangles' centres) to this level; the texture's slide there (mm, rest only)."""
    X = m["P"] if P is None else P
    bv = tree(X, T)
    ids = np.flatnonzero(m["seen"])
    C = X[m["T"][ids]].mean(1)
    uvc = m["UV"][m["T"][ids]].mean(1)
    dist, slide = np.zeros(len(ids)), np.zeros(len(ids))
    for i, c in enumerate(C):
        q, _, t, d = bv.find_nearest(Vector(c))
        dist[i] = d
        if P is None:
            a, b, cc = X[T[t]]
            v0, v1, v2 = b - a, cc - a, np.array(q) - a
            d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
            den = d00 * d11 - d01 * d01
            v, w = ((d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den) if den > 1e-20 else (1 / 3, 1 / 3)
            u = m["UV"][T[t]]
            slide[i] = np.linalg.norm((1 - v - w) * u[0] + v * u[1] + w * u[2] - uvc[i]) * m.get("metres_per_uv", 1.0)
    return dist * 1000, slide * 1000


REPORT = {"body": BODY, "settings": SET, "close_up": {m["name"]: len(m["T"]) for m in MESH},
          "seen": {m["name"]: int(m["seen"].sum()) for m in MESH}, "kept": {m["name"]: int(m["keep"].sum()) for m in MESH}, "levels": []}
TP = {p: {m["name"]: pose(m, d) for m in MESH} for p, d in TEST.items()}
SP = {p: [pose(s, d, s["names"]) for s in SKIN] for p, d in TEST.items()}


def skin_crossings(which, distance):
    """Triangles of the item crossing the skin drawn at this distance, at rest and in the test poses."""
    level = next(i for i, s in enumerate(SKIN) if distance < s["until"] or i == len(SKIN) - 1)
    out = {}
    for p in ["rest", *TEST]:
        st = tree(SKIN[level]["P"] if p == "rest" else SP[p][level], SKIN[level]["T"])
        out[p] = sum(len({a for a, _ in tree(m["P"] if p == "rest" else TP[p][m["name"]], T).overlap(st)}) for m, T in which)
    return out


# a patch over another layer: the layer must not come through it. Looked at from 6 mm over the patch's triangles, what is hit first?
for m in MESH:
    ok = np.zeros(len(m["P"]), bool)
    ok[np.unique(m["T"][m["keep"]])] = True
    m["patch"] = np.flatnonzero((np.isfinite(m["in"]) & ok & ~np.isfinite(m["out"]))[m["T"]].all(1))


def first_hit(shapes, spots):
    """What is hit first on each ray: its part number, -8 from behind (a wall's far side come through its front), -9 nothing.
    shapes: [(mesh, T, X)] one per mesh; spots: [(mesh, X)] for the close-up."""
    offset, AP, AT, part = 0, [], [], []
    for m, T, X in shapes:
        AP.append(X)
        AT.append(T + offset)
        part.append(m["part"][T[:, 0]])
        offset += len(X)
    bv, part = tree(np.concatenate(AP), np.concatenate(AT)), np.concatenate(part)
    out = []
    for m, X in spots:
        tri = X[m["T"][m["patch"]]]
        c, n = tri.mean(1), np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
        for a, z in zip(c, n):
            _, f, t, _ = bv.ray_cast(Vector(a + z * 0.006), Vector(-z), 0.012)
            out.append(-9 if t is None else -8 if np.dot(f, z) < 0 else part[t])
    return np.array(out)


CLOSE = {}


def come_through(i):
    """Per pose: patches' close-up triangles that show themselves close up and another layer at level i (None: how many there are)."""
    out = {}
    own = np.concatenate([m["part"][m["T"][m["patch"], 0]] for m in MESH])
    for p in ["rest", *TEST]:
        spots = [(m, m["P"] if p == "rest" else TP[p][m["name"]]) for m in MESH]
        if p not in CLOSE:
            CLOSE[p] = first_hit([(m, m["T"], x) for m, x in spots], spots) == own
        if i is None:
            out[p] = int(CLOSE[p].sum())
            continue
        h = first_hit([(m, m["levels"][i], x) for m, x in spots], spots)
        out[p] = int((CLOSE[p] & (h != own) & (h != -9)).sum())
    return out


REPORT["skin_crossings_close_up"] = skin_crossings([(m, m["T"]) for m in MESH], 0)
if OPT.get("where"):                                              # where=1: where the close-up mesh crosses the skin at rest (mm, workbench axes)
    st = tree(SKIN[0]["P"], SKIN[0]["T"])
    for m in MESH:
        hits = sorted({a for a, _ in tree(m["P"], m["T"]).overlap(st)})
        cs = m["P"][m["T"][hits]].mean(1) * 1000 if hits else []
        tick(f"{m['name']}: {len(hits)} triangles cross the skin at rest" + "".join(f"; {np.round(c, 1).tolist()}" for c in cs[:12]))
REPORT["patch_spots"] = come_through(None)
tick(f"patches over another layer: {REPORT['patch_spots']} triangles showing close up")
tick(f"close up: {sum(len(m['T']) for m in MESH):,} triangles; crossing the skin {REPORT['skin_crossings_close_up']}")
for i, level in enumerate(LEVELS):
    row = {"from": level["from"], "tolerance_mm": level["tolerance_mm"], "meshes": {}}
    for m in MESH:
        T = m["levels"][i]
        d, u = measure(m, T)
        e = {"triangles": len(T), "vertices": int(len(np.unique(T))), "surface_mm": [round(float(np.percentile(d, q)), 2) for q in (50, 99, 100)],
             "texture_mm": [round(float(np.percentile(u, q)), 2) for q in (50, 95, 99)],
             "posed_mm": {p: [round(float(np.percentile(x, q)), 2) for q in (99, 100)] for p, x in ((p, measure(m, T, TP[p][m["name"]])[0]) for p in TEST)}}
        e["pixels_99"] = round(float(ll.pixels(np.percentile(d, 99) / 1000, level["from"])), 2)
        e["bones"] = int(len(np.unique(m["J"][np.unique(T)][m["W"][np.unique(T)] > 0])))
        row["meshes"][m["name"]] = e
    row["triangles"] = sum(e["triangles"] for e in row["meshes"].values())
    row["come_through"] = come_through(i)
    row["skin_crossings"] = skin_crossings([(m, m["levels"][i]) for m in MESH], level["from"])
    row["skin_crossings_close_up_mesh"] = skin_crossings([(m, m["T"]) for m in MESH], level["from"])     # the body has levels of its own
    REPORT["levels"].append(row)
    tick(f"level {i + 1} from {level['from']} m: {row['triangles']:,} triangles; layers coming through patches {row['come_through']}; crossing the skin drawn there {row['skin_crossings']}; "
         f"the close-up mesh {row['skin_crossings_close_up_mesh']}")
    for n, e in row["meshes"].items():
        print(f"OUT    {n}: {e['triangles']:,} tris, {e['vertices']:,} verts; surface {e['surface_mm']} mm (median, 99%, max) = {e['pixels_99']} px; "
              f"texture {e['texture_mm']} mm (median, 95, 99%); posed 99% {[v[0] for v in e['posed_mm'].values()]} max {[v[1] for v in e['posed_mm'].values()]}; {e['bones']} bones")

# ------------------------------------------------------------------------------------------------ writing
order = len(MESH)
for i, m in enumerate(gltf["meshes"][:order]):
    m["extensions"]["EXT_lslib_profile"].update(LOD=0, LODDistance=LEVELS[0]["from"], ExportOrder=i + 1)
n = order
for i, level in enumerate(LEVELS):
    until = LEVELS[i + 1]["from"] if i + 1 < len(LEVELS) else 0
    for k, m in enumerate(MESH):
        n += 1
        binary = ll.add_lod(gltf, binary, k, f"{m['name']}_LOD{i + 1}", i + 1, n, m["levels"][i])
        gltf["meshes"][-1]["extensions"]["EXT_lslib_profile"]["LODDistance"] = until
targets = [GLB] if OPT.get("write") == "1" else []
if "out" in OPT:
    Path(OPT["out"]).mkdir(parents=True, exist_ok=True)
    targets.append(Path(OPT["out"]).resolve() / f"{SLUG}-{BODY}.glb")
for t in targets:
    ll.write_glb(t, gltf, binary)
    tick(f"wrote {t}")
# every body but HUM_F has its own report, so a second body's run leaves the first's alone
report = (PROJECT / f"review/lods{'' if BODY == 'HUM_F' else '-' + BODY}.json") if OPT.get("write") == "1" else Path(OPT.get("out", ROOT / "temp")).resolve() / f"{SLUG}-lods.json"
report.write_text(json.dumps(REPORT, indent=1) + "\n", encoding="utf-8", newline="\n")
tick(f"report {report}")
