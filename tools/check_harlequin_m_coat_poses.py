"""Pose check of the Harlequin Body Type 2 coat (tools/create_harlequin_m_coat.py) over the suit, beside Larian's untouched
coat as the baseline. Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/check_harlequin_m_coat_poses.py -- [out=<folder>] [frames=10] [loops=idle,run]
      [left=<word>,...: suit places left unfixed on purpose; cc.LEAVE by default]

Every animation set that wears HUM_M (anim_poses.loop_files: the human's and the elf's idle, walk, run and sprint; a
missing loop is an error), sampled at `frames` even times [mine: 10, the suit's check used 8]. For each pose and each
coat (HQM_Coat, ours; ref_Larian_Jacket_C, Larian's as it ships), create_harlequin_m_coat.measure(): suit vertices
outside the coat's inner face (count, worst depth and place; each vertex's ray follows its own skin from rest,
create_harlequin_m_coat.anchors()), coat x suit triangle pairs, the coat's skirt x trousers
and boots, the coat's own crossings, coat x the visible body (the body less what the suit and boots hide). Places are
named from the rest positions. Writes <out>/coat-poses.json and prints one table row per loop.
"""
import json
import sys
import time
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import create_harlequin_m_coat as cc  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
out = Path(opts.get("out", ROOT / "projects/harlequin/review/bt2/coat-r1"))
out = out if out.is_absolute() else ROOT / out
NF = int(opts.get("frames", 10))
rig = bpy.data.objects["Armature"]
body = bpy.data.objects[cc.BODY]
suit = [bpy.data.objects[n] for n in cc.SUIT]
ours = bpy.data.objects[cc.COAT]
ref = bpy.data.objects[cc.REF]
if ref.name not in bpy.context.view_layer.objects:              # its collection is excluded from the view layer
    bpy.context.scene.collection.objects.link(ref)
COATS = {"ours": ours, "larian": ref}
LEFT = tuple(w for w in opts["left"].split(",") if w) if "left" in opts else cc.LEAVE   # left= after the sleeves

rig.data.pose_position = "REST"
bpy.context.view_layer.update()
REST = {o.name: cc.mesh_now(o)[0] for o in [ours, ref, *suit]}
ANCHOR = cc.anchors(suit, body)                                # each suit vertex's own skin, from rest
vis_tris = cc.visible_body(body)
VIS = (vis_tris, cc.body_edges(body, vis_tris))

POSES = {"rest": None}
skel = anim_poses.Skeleton("HUM_M")
tags = opts["loops"].split(",") if "loops" in opts else None
for label, tag, r, path in anim_poses.loop_files("HUM_M", tags):
    anim = anim_poses.Animation(path)
    for k in range(NF):
        t = anim.length * k / NF
        POSES[f"{r}:{tag}-{t:.2f}"] = anim_poses.world_deltas(skel, anim, t)


def worst_where(summary, words):
    """The worst suit poke at places naming any of `words` (mm, place)."""
    best = (0.0, None)
    for name, s in summary.items():
        for pl, (_, mm) in s["by_place"].items():
            if any(w in pl for w in words) and mm > best[0]:
                best = (mm, f"{name[4:]}: {pl}")
    return best


def outside_left(summary):
    """The worst suit poke outside the places left unfixed on purpose (cc.LEAVE)."""
    best = (0.0, None)
    for name, s in summary.items():
        for pl, (_, mm) in s["by_place"].items():
            if not any(w in pl for w in LEFT) and mm > best[0]:
                best = (mm, f"{name[4:]}: {pl}")
    return best


saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
         for pb in rig.pose.bones}
results = {}
t0 = time.time()
try:
    rig.data.pose_position = "POSE"
    for name, deltas in POSES.items():
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
            pb.scale = Vector((1, 1, 1))
        if deltas:
            anim_poses.apply(rig, deltas)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        row = {}
        for who, coat in COATS.items():
            m = cc.measure(coat, suit, body, dg=dg, vis=VIS, rest=REST, anchor=ANCHOR)
            s = m["suit_outside_coat_inner_face"]
            worst = max(((v["max_mm"], f"{k[4:]}: {v['worst']}") for k, v in s.items()), default=(0.0, None))
            m["summary"] = dict(
                suit_poke_vertices=sum(v["vertices"] for v in s.values()), suit_poke_worst_mm=worst[0],
                suit_poke_worst=worst[1], suit_poke_worst_outside_left=outside_left(s),
                coat_x_suit_pairs=sum(v["pairs"] for v in m["coat_x_suit_triangle_pairs"].values()),
                skirt_x_legs_pairs=sum(m["skirt_x_trousers_boots_pairs"].values()),
                legs_outside_skirt=max(((v["max_mm"], f"{k[4:]}: {v['worst']}")
                                        for k, v in m["skirt_legs_outside_coat"].items()), default=(0.0, None)),
                coat_self_pairs=m["coat_self_pairs"]["pairs"],
                coat_self_pairs_sleeves=sum(v for k, v in m["coat_self_pairs"]["where"].items() if "sleeve" in k),
                sleeve_cuff_poke=worst_where(s, ("shirt sleeve", "shirt cuff")),
                armpit_poke=worst_where(s, ("shirt armpit",)),
                coat_x_suit_pairs_sleeves=sum(sum(w for k, w in v["where"].items() if "sleeve" in k)
                                              for v in m["coat_x_suit_triangle_pairs"].values()),
                coat_x_body_pairs=m["coat_x_visible_body"]["pairs"],
                coat_inside_body=m["coat_x_visible_body"]["inside"])
            row[who] = m
        results[name] = row
        print(f"OUT {name} {time.time() - t0:.0f}s | ours {row['ours']['summary']} | larian {row['larian']['summary']}")
finally:
    for pb in rig.pose.bones:
        mode, q, loc, scl = saved[pb.name]
        pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, scl, mode
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()

# one row per loop: the worst frame of each measure
table = {}
for name, row in results.items():
    loop = name.rsplit("-", 1)[0] if name != "rest" else "rest"
    for who in COATS:
        s = row[who]["summary"]
        e = table.setdefault(loop, {}).setdefault(who, dict(frames=0))
        e["frames"] += 1
        for key, val in (("suit_poke_worst_mm", (s["suit_poke_worst_mm"], s["suit_poke_worst"], name)),
                         ("suit_poke_outside_left_mm", (*s["suit_poke_worst_outside_left"], name)),
                         ("legs_outside_skirt_mm", (*s["legs_outside_skirt"], name)),
                         ("sleeve_cuff_poke_mm", (*s["sleeve_cuff_poke"], name)),
                         ("armpit_poke_mm", (*s["armpit_poke"], name)),
                         ("coat_inside_body_mm", (s["coat_inside_body"].get("max_mm", 0.0),
                                                  s["coat_inside_body"].get("worst"), name))):
            if key not in e or val[0] > e[key][0]:
                e[key] = val
        for key in ("suit_poke_vertices", "coat_x_suit_pairs", "skirt_x_legs_pairs", "coat_self_pairs",
                    "coat_x_body_pairs", "coat_self_pairs_sleeves", "coat_x_suit_pairs_sleeves"):
            e[key + "_max"] = max(e.get(key + "_max", 0), s[key])
out.mkdir(parents=True, exist_ok=True)
(out / "coat-poses.json").write_text(json.dumps(dict(frames=NF, left_unfixed=list(LEFT), table=table, poses=results),
                                                indent=1), encoding="utf-8")
for loop, e in table.items():
    print("TABLE", loop, json.dumps(e))
print("WROTE", out / "coat-poses.json", f"{time.time() - t0:.0f}s")
