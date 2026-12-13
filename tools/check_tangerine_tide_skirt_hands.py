"""Tangerine Tide skirt, clay stage: the hands against the real skirt, band, loops and rings in the game's loops, as the
block-out's hand check did (tools/check_tangerine_tide_blockout.py, parts=hands). Never saves.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide.blend --python-exit-code 1
      --python tools/check_tangerine_tide_skirt_hands.py -- [step=0.0667]
          projects/tangerine-tide-clothes/review/skirt-hands.json (and a "hands" block merged into skirt-clay.json)

Throwaway weights, in memory only (the file is never saved), made as the block-out made its own: the skirt and band
from the nearest trunk skin, smoothed sigma 40 mm; each ring one set, the skirt's at the ring's centre (10 nearest);
the loops the skirt's at each vertex (10 nearest). Loops: anim_poses.loop_files("HUM_F"), human and elf idle, walk,
run, sprint, and (pass 3) the human sneak move and sneak idle, which elves use too; every second frame (as pass 2). Per frame and hand (wrist, palm, fingers: the body's own vertices):
least distance to the skirt and to each ring; how deep it goes behind the skirt's or band's outer face (by region:
the side, the hem corner behind a slit, elsewhere); hand triangles crossing a ring, a loop; how deep inside a ring.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTJ = ROOT / "projects/tangerine-tide-clothes/review/skirt-hands.json"
CLAY = ROOT / "projects/tangerine-tide-clothes/review/skirt-clay.json"
BASE = ROOT / "projects/tangerine-tide/review/blockout.json"

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
STEP = float(opts.get("step", 1 / 15))
MM = 1000.0
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False
RINGS = ["TT_SkirtRing_L1", "TT_SkirtRing_L2", "TT_SkirtRing_R1", "TT_SkirtRing_R2"]


def out(*a):
    print("OUT", *a, flush=True)


def load(o):
    me = o.data
    me.calc_loop_triangles()
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    TP = np.array([t.polygon_index for t in me.loop_triangles])
    names = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                W[v.index, IX[names[g.group]]] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return dict(P=P, T=T, TP=TP, W=W, o=o)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def signed(tr, p, maxd=0.3):
    q_, n_, i_, d_ = tr.find_nearest(Vector(p), maxd)
    if q_ is None:
        return None
    off = (Vector(p) - q_).dot(n_)
    return d_, off, abs(off) > 0.8 * d_, i_


# ------------------------------------------------------------------------------------------------- throwaway weights
B = load(body)
SOLE = B["P"][:, 2].min()


def zw(cm):
    return SOLE + cm / 100


bw = sl.vertex_weights(body)
bv = sl.world_verts(body)
ARMG = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula"))}
IS_ARM = np.array([sum(g.weight for g in v.groups if g.group in ARMG) > 0.5 for v in body.data.vertices])
TRUNK = sl.SkinSource(body, keep=lambda tri, c: not IS_ARM[list(tri.vertices)].any() and c.z < zw(150), weights=bw, verts=bv)
sk_o = bpy.data.objects["TT_Skirt"]
Psk = [sk_o.matrix_world @ v.co for v in sk_o.data.vertices]
WS = sl.spatial_smooth(Psk, [sl.finish(TRUNK.weights_at(p)) for p in Psk], 0.04)
sl.bind(sk_o, rig, WS)
bd_o = bpy.data.objects["TT_SkirtBand"]
Pbd = [bd_o.matrix_world @ v.co for v in bd_o.data.vertices]
sl.bind(bd_o, rig, sl.spatial_smooth(Pbd, [sl.finish(TRUNK.weights_at(p)) for p in Pbd], 0.04))
pw = sl.PointWeights(Psk, WS)
for rn in RINGS:
    ob = bpy.data.objects[rn]
    c = sum((ob.matrix_world @ v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
    sl.bind(ob, rig, [sl.finish(pw.at(c, k=10))] * len(ob.data.vertices))
lo_o = bpy.data.objects["TT_SkirtLoops"]
sl.bind(lo_o, rig, [sl.finish(pw.at(lo_o.matrix_world @ v.co, k=10)) for v in lo_o.data.vertices])
for o in (sk_o, bd_o, lo_o, *(bpy.data.objects[r] for r in RINGS)):
    for m in o.modifiers:
        m.show_viewport = False

SK, BD, LO = load(sk_o), load(bd_o), load(lo_o)
RG = {rn: load(bpy.data.objects[rn]) for rn in RINGS}
side_attr = [0] * len(sk_o.data.polygons)
sk_o.data.attributes["TT_Side"].data.foreach_get("value", side_attr)
side_attr = np.array(side_attr)
bside = [0] * len(bd_o.data.polygons)
bd_o.data.attributes["TT_Side"].data.foreach_get("value", bside)
bside = np.array(bside)
SKO_T = SK["T"][side_attr[SK["TP"]] == 0]                 # the skirt's outer face (the drape)
BDO_T = BD["T"][bside[BD["TP"]] != 1]                     # the band's outer face and its turned edges
c0 = np.array([0.0001, -0.0199])
cent = SK["P"][SKO_T].mean(1)
ang = np.degrees(np.arctan2(cent[:, 0] - c0[0], cent[:, 1] - c0[1]))
zc = (cent[:, 2] - SOLE) * 100


def region(fi):
    a, z = abs(ang[fi]), zc[fi]
    if z < 92.5 and 50 <= a <= 85:
        return "hem_corner_behind_slit"
    if 45 <= a <= 135:
        return "side"
    return "other"


def wsum(keys, s):
    cols = [IX[b] for b in BONES if (b.endswith("_" + s) or f"_{s}_" in b) and any(k in b for k in keys)]
    return B["W"][:, cols].sum(1)


HAND = {s: np.flatnonzero(wsum(("Wrist", "Finger"), s) > 0.5) for s in "LR"}
HAND_T = {s: B["T"][np.isin(B["T"], HAND[s]).all(1)] for s in "LR"}
out(f"hand verts L {len(HAND['L'])} R {len(HAND['R'])}; skirt outer tris {len(SKO_T)}")

# ------------------------------------------------------------------------------------------------- loops
skel = ap.Skeleton("HUM_F")
RUNS = ap.loop_files("HUM_F")
# pass 3: the sneak loops too, the human's for both (ELF_F_Rig has no sneak of its own; tools/study_tangerine_tide_skirt_movement.py)
for _lab, _f in (("sneak", "HUM_F_Rig_DFLT_LOCO_Sneak_F_Combat_01.dae"), ("sneak_idle", "HUM_F_Rig_DFLT_STAT_Sneak_Combat_01_Loop.dae")):
    _p = ROOT / "reference/game/anims" / _f
    if not _p.exists():
        raise FileNotFoundError(_p)
    RUNS.append((_lab, _lab, "HUM_F", _p))
loops = {}
worst = {}


def keep_worst(key, val, where, smaller=True):
    w = worst.get(key)
    if w is None or (val < w["v"] if smaller else val > w["v"]):
        worst[key] = dict(v=round(val, 1), at=where)


for label, tag, rigname, path in RUNS:
    an = ap.Animation(path)
    L = dict(frames=0, hand_skirt_min_mm={}, hand_ring_min_mm={}, skirt_pen={}, ring_pen={}, loop_cross_frames=0, band_pen_frames=0)
    for t in np.arange(0, an.length, STEP):
        X = sl.game_mats(ap.world_deltas(skel, an, float(t)), BONES)
        Vb = sl.deform(B["P"], B["W"], X)
        Vs = sl.deform(SK["P"], SK["W"], X)
        Vd = sl.deform(BD["P"], BD["W"], X)
        Vl = sl.deform(LO["P"], LO["W"], X)
        ts, td, tl = tree(Vs, SKO_T), tree(Vd, BDO_T), tree(Vl, LO["T"])
        trs = {rn: tree(sl.deform(r["P"], r["W"], X), r["T"]) for rn, r in RG.items()}
        where = f"{label}@{t:.2f}s"
        L["frames"] += 1
        for s in "LR":
            hv = Vb[HAND[s]]
            ht = tree(Vb, HAND_T[s])
            ds, best = 9.0, {}
            for p in hv:
                b = signed(ts, p)
                if b:
                    ds = min(ds, b[0])
                    if b[1] < 0 and b[2]:
                        rg = region(b[3])
                        if -b[1] > best.get(rg, (0, None))[0]:
                            best[rg] = (-b[1], b[3])
            for rg, (pen, fi) in best.items():
                if pen > 0.0005:
                    e = L["skirt_pen"].setdefault(rg, dict(frames=set(), mm=0.0, at=[]))
                    e["frames"].add(round(t, 3))
                    e["mm"] = round(max(e["mm"], pen * MM), 1)
                    e["at"].append(f"{where} {s} {pen * MM:.1f} mm (skirt at {ang[fi]:+.0f} deg, z {zc[fi]:.1f} cm)")
                    keep_worst(f"skirt_pen_{rg}", pen * MM, where + f" {s} hand", smaller=False)
            # the band (outer face): a hand behind it
            if ht.overlap(td):
                L["band_pen_frames"] += 1
            if ht.overlap(tl):
                L["loop_cross_frames"] += 1
                keep_worst("loop_cross", 1, where + f" {s} hand", smaller=False)
            L["hand_skirt_min_mm"][s] = round(min(L["hand_skirt_min_mm"].get(s, 9e3), ds * MM), 1)
            keep_worst(f"hand_{s}_skirt_min_mm", ds * MM, where)
            for rn, tr in trs.items():
                dr, pr = 9.0, 0.0
                for p in hv:
                    a = signed(tr, p)
                    if a:
                        dr = min(dr, a[0])
                        if a[1] < 0 and a[0] < 0.0015:          # inside the 2 mm steel
                            pr = max(pr, -a[1])
                ov = len(ht.overlap(tr))
                k = f"{rn}"
                L["hand_ring_min_mm"][k] = round(min(L["hand_ring_min_mm"].get(k, 9e3), dr * MM), 1)
                if ov or pr > 0.0002:
                    e = L["ring_pen"].setdefault(rn, dict(frames=set(), mm=0.0, crossing_tris_max=0))
                    e["frames"].add(round(t, 3))
                    e["mm"] = round(max(e["mm"], pr * MM), 1)
                    e["crossing_tris_max"] = max(e["crossing_tris_max"], ov)
                    keep_worst(f"ring_pen_{rn}", max(pr * MM, 0.1), where + f" {s} hand ({ov} crossing pairs)", smaller=False)
    for e in list(L["skirt_pen"].values()) + list(L["ring_pen"].values()):
        e["frames"] = len(e["frames"])
    L["hand_skirt_min_mm"] = {s: (v if v < 300 else ">300") for s, v in L["hand_skirt_min_mm"].items()}
    L["hand_ring_min_mm"] = {s: (v if v < 300 else ">300") for s, v in L["hand_ring_min_mm"].items()}
    loops[label] = L
    out(f"{label:13s} {L['frames']} fr: skirt min {L['hand_skirt_min_mm']}; skirt pen "
        f"{ {k: (v['frames'], v['mm']) for k, v in L['skirt_pen'].items()} }; ring pen "
        f"{ {k: (v['frames'], v['mm'], v['crossing_tris_max']) for k, v in L['ring_pen'].items()} }; loops x {L['loop_cross_frames']}; band x {L['band_pen_frames']}")
for k, w in sorted(worst.items()):
    out("WORST", k, w)

# ------------------------------------------------------------------------------------------------- against the block-out
base = json.loads(BASE.read_text(encoding="utf-8"))
bl = base["measured_loops"]["loops"]
arc0 = base["pass2_sweeps"]["flat_ring_arc_sweep"][0]
compare = dict(
    blockout_pass2=dict(
        note="blockout.json measured_loops (pass 2: side stand-off 6 mm, flat rings 30 mm forward of the side line) and "
             "pass2_sweeps.flat_ring_arc_sweep[0] (flat rings ON the side line, as built now)",
        skirt_pen={k: dict(frames=v["hand_skirt_pen_frames"], mm=v["hand_skirt_pen_mm"], at=v.get("hand_skirt_pen_at"))
                   for k, v in bl.items() if v["hand_skirt_pen_frames"]},
        ring_pen_rings_30mm_forward={k: dict(frames=v["hand_ring_pen_frames"], mm=v["hand_ring_pen_mm"]) for k, v in bl.items()
                                     if v["hand_ring_pen_frames"]},
        ring_pen_rings_on_side_line=arc0["ring_pen"],
        hand_skirt_min_mm={k: v["hand_skirt_min_mm"] for k, v in bl.items()}),
    now={k: dict(skirt_pen={r: dict(frames=e["frames"], mm=e["mm"]) for r, e in v["skirt_pen"].items()},
                 ring_pen={r: dict(frames=e["frames"], mm=e["mm"], crossing_tris_max=e["crossing_tris_max"]) for r, e in v["ring_pen"].items()},
                 loop_cross_frames=v["loop_cross_frames"], band_cross_frames=v["band_pen_frames"],
                 hand_skirt_min_mm=v["hand_skirt_min_mm"]) for k, v in loops.items()})
res = dict(about=__doc__.split("\n\n")[0], step_s=round(STEP, 4), rigs=sorted({r for _, _, r, _ in RUNS}),
           weights="throwaway, in memory only, never saved (see the docstring)", loops=loops, worst=worst, compare=compare)
OUTJ.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
if CLAY.exists():
    c = json.loads(CLAY.read_text(encoding="utf-8"))
    c["hands_in_motion"] = dict(file=OUTJ.name, compare=compare, worst=worst)
    CLAY.write_text(json.dumps(c, indent=1) + "\n", encoding="utf-8")
out("wrote", OUTJ)

# ------------------------------------------------------------------------------------------------- worst frames
if opts.get("render", "1") == "1":
    TILES = ROOT / "projects/tangerine-tide-clothes/review/skirt-clay/hands"
    TILES.mkdir(parents=True, exist_ok=True)
    picks = [(k, w["at"]) for k, w in sorted(worst.items()) if k.startswith(("skirt_pen", "ring_pen", "loop_cross"))]
    files = {lab: f for lab, _, _, f in RUNS}
    scene = bpy.context.scene
    show = [body, sk_o, bd_o, lo_o] + [bpy.data.objects[r] for r in RINGS]
    COL = {"HUM_F": (0.62, 0.62, 0.62, 1), "TT_Skirt": (0.86, 0.55, 0.30, 1), "TT_SkirtBand": (0.62, 0.40, 0.70, 1),
           "TT_SkirtLoops": (0.25, 0.62, 0.55, 1), "TT_SkirtRing": (0.30, 0.35, 0.95, 1)}
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o not in show
        for m in o.modifiers:
            m.show_viewport = m.show_render = (o in show and m.type == "ARMATURE")
    for o in show:
        m = bpy.data.materials.new("hk_" + o.name)
        m.diffuse_color = next(c for k, c in sorted(COL.items(), key=lambda kv: -len(kv[0])) if o.name.startswith(k))
        o.data.materials.clear()
        o.data.materials.append(m)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "MATERIAL", True
    scene.display.render_aa = "8"
    scene.world = scene.world or bpy.data.worlds.new("w")
    scene.world.color = (1, 1, 1)
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 600, 600, 100
    scene.render.image_settings.file_format = "PNG"
    cd = bpy.data.cameras.new("hk")
    cd.type = "ORTHO"
    cam = bpy.data.objects.new("hk", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam
    rig.data.pose_position = "POSE"
    man = []
    for k, (key, where) in enumerate(picks):
        lab, ts_ = where.split(" ")[0].split("@")
        an = ap.Animation(files[lab])
        ap.apply(rig, ap.world_deltas(skel, an, float(ts_.rstrip("s"))))
        bpy.context.view_layer.update()
        s = "R" if " R hand" in where else "L"
        for view, d in (("side", Vector((1 if s == "L" else -1, 0, 0))), ("front", Vector((0, 1, 0))), ("below", Vector((0.5 if s == "L" else -0.5, 0.35, -1)))):
            cd.ortho_scale = 0.42
            cam.location = Vector((0.12 if s == "L" else -0.12, 0, zw(92))) + d.normalized() * 3
            cam.rotation_euler = (-d.normalized()).to_track_quat("-Z", "Y").to_euler()
            cam.scale = (-1, 1, 1)
            f = f"{k:02d}_{key}_{view}.png"
            scene.render.filepath = str(TILES / f)
            bpy.ops.render.render(write_still=True)
            man.append(dict(file=f, label=f"{key} = {worst[key]['v']}: {where} ({view})"))
    (TILES / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    out("tiles", len(man), TILES)
