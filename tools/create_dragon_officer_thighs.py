"""Dragon Officer stage 3f: the bare thighs under the tunic's skirt, as a skin piece (2026-12-02).

In game (1.0.0.1) the thighs came through the skirt in the sneak walk. The cure that passed on the Sock Hop dress
(references/cloth.md section 8; tools/create_sock_hop_bloomers.py): the item hides the body's `Thighs` region (hips, seat,
lower belly and thighs: code 185), so nothing lies under the cloth to come through, and the thighs come back below CUT as a
skin piece on the wearer's own skin (art/material.json skin_suffix), from the body's own faces, with the body's weights,
normals and UVs. Above CUT nothing is drawn: the skirt covers it. CUT is under the slits' apex (97.7 cm) by 2.7 cm [mine].

Object DO_Thigh_Skin in DO_Tunic.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/create_dragon_officer_thighs.py -- [--save] [--cut=0.95]
"""
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
CUT = float(OPT.get("cut", 0.95))
THIGHS = 185
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
GROUPS = [g.name for g in body.vertex_groups]


def weight(o, W):
    W = np.array(W)
    order = np.argsort(-W, axis=1)
    for i in range(len(W)):
        W[i, order[i, 4:]] = 0
    W[W < .004] = 0
    W /= W.sum(1, keepdims=True)
    for j, n in enumerate(GROUPS):
        sel = np.flatnonzero(W[:, j] > 0)
        if len(sel):
            vg = o.vertex_groups.new(name=n)
            for i in sel:
                vg.add([int(i)], float(W[i, j]), "REPLACE")
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    o.modifiers.new("Armature", "ARMATURE").object = rig


code = ml.body_region_codes(body, THIGHS).copy()
code[BV[:, 2] >= CUT] = 0                                # above the cut the piece has no faces
obj, P0, P1, info = ml.skin_piece(body, "DO_Thigh_Skin", (THIGHS,), weight, collection="DO_Tunic", codes=code)
print(f"OUT DO_Thigh_Skin: {info['vertices']} vertices, {info['triangles']} triangles, z {P1[:, 2].min():.3f}..{P1[:, 2].max():.3f} (cut {CUT})")
print("OUT join", info["join"])
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
