"""Santa's Enchantress bustier: weights (stage 4) for SE_Bustier, its fur, fur cards, frogs and bows.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/skin_santa_enchantress_bustier.py -- [--save]

After our Derethee corset (tools/skin_dorothy_outfit.py, DOR_Corset ("body", "upper"), passed in game): a tight
garment takes the body's own weights at its nearest skin point, the forearms left out of the source. What sits on it
follows it:
- SE_BustierFur: the bustier's weights at its nearest point (the band's part above the edge reads the edge's);
- SE_BustierFurCards: the fur's weights at each card's root (the attribute fur_root);
- SE_Frogs: rigid, one set per frog: the bustier's weights at the frog's centre (gold doesn't bend);
- SE_BustierBows: rigid, one set per bow: the bustier's weights under its knot (static bows, the user).
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FOREARM_BONES = ("Elbow", "Wrist", "Finger")


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BW = sl.world_verts(body), sl.vertex_weights(body)


def share(i, bones):
    return sum(x for b, x in BW[i].items() if any(k in b for k in bones))


upper = sl.SkinSource(body, lambda tri, c: max(share(i, FOREARM_BONES) for i in tri.vertices) < .5, BW, BV)

bust = bpy.data.objects["SE_Bustier"]
w_b = [sl.finish(upper.weights_at(p)) for p in sl.world_verts(bust)]
sl.bind(bust, rig, w_b)
out(sl.summary(bust, w_b))
src_b = sl.SkinSource(bust, weights=w_b)

fur = bpy.data.objects["SE_BustierFur"]
w_f = [sl.finish(src_b.weights_at(p)) for p in sl.world_verts(fur)]
sl.bind(fur, rig, w_f)
out(sl.summary(fur, w_f))
src_f = sl.SkinSource(fur, weights=w_f)

cards = bpy.data.objects.get("SE_BustierFurCards")
if cards is not None:
    ra = cards.data.attributes["fur_root"]
    roots = np.zeros(len(cards.data.vertices) * 3)
    ra.data.foreach_get("vector", roots)
    roots = roots.reshape(-1, 3)
    w_c = [sl.finish(src_f.weights_at(Vector(tuple(r)))) for r in roots]
    sl.bind(cards, rig, w_c)
    out(sl.summary(cards, w_c))


def rigid_groups(obj, key):
    """One weight set per group of vertices (key(p) -> group), the bustier's at the group's centre."""
    V = sl.world_verts(obj)
    groups = {}
    for i, p in enumerate(V):
        groups.setdefault(key(p), []).append(i)
    w = [None] * len(V)
    for g, ids in groups.items():
        c = sum((V[i] for i in ids), Vector()) / len(ids)
        wg = sl.finish(src_b.weights_at(c))
        for i in ids:
            w[i] = wg
    out(f"{obj.name}: {len(groups)} rigid groups")
    return w


# The frogs follow the bustier vertex by vertex: cord knots sewn flat on the velvet, not cast metal. Rigid (v1), the
# bustier came through them whenever the spine bent (run 93 pairs, sprint 130, sneak 504) [measured].
frogs = bpy.data.objects["SE_Frogs"]
w_fr = [sl.finish(src_b.weights_at(p)) for p in sl.world_verts(frogs)]
sl.bind(frogs, rig, w_fr)
# The bows: the loops, wrap and bead on the bustier's weights under them; the tails hand over from the knot's weights to the body's own
# under them, from TAIL_A below the wrap to TAIL_B (the skirt bow's rule). On the knot's weights alone (v1) the tails
# below the hem went into the belly in the run and sprint, 13-14 mm [measured].
TAIL_A, TAIL_B = .005, .025
bows = bpy.data.objects["SE_BustierBows"]
w_bw = [sl.finish(src_b.weights_at(p)) for p in sl.world_verts(bows)]   # rigid (v1) the crouch's bustier came through the loops (sneak 200 pairs)
tags = [0] * len(bows.data.polygons)
bows.data.attributes["SE_Region"].data.foreach_get("value", tags)
tail_v = {i for p_, t_ in zip(bows.data.polygons, tags) if t_ == 59 for i in p_.vertices}
Vb = sl.world_verts(bows)
for side in (True, False):
    non_tail = [Vb[i] for i in range(len(Vb)) if (Vb[i].x > 0) == side and i not in tail_v]
    z_wrap = min(p.z for p in non_tail)
    for i in tail_v:
        p = Vb[i]
        if (p.x > 0) != side:
            continue
        t = min(1.0, max(0.0, (z_wrap - TAIL_A - p.z) / (TAIL_B - TAIL_A)))
        t = t * t * (3 - 2 * t)
        w_bw[i] = sl.finish(sl.mix(w_bw[i], upper.weights_at(p), t))
sl.bind(bows, rig, w_bw)
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
