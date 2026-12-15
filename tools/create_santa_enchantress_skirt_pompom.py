"""Santa's Enchantress skirt: the fur pom-pom at the slit's hem corner (SE_SkirtPom). Stage 3: shape only.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_skirt_pompom.py -- [--save]

Route (pieces.json slit_pompom): Hello Owlie's boot pom-poms (tools/create_hello_owlie_boots.py, HO_PomPoms, passed in
game): a sphere core of 8 x 14 quads and two see-through fibre shells 3.5 and 7 mm out (tags 95, 96), each shell's
quads left out where they would meet what the ball sits against. Here it is the same ball, 45 mm across (the pieces
file; HO's was 44), stitched to the fur band at the slit's front corner (the centre front panel's end on her right):
the core touches the band's bottom roll there and hangs below and in front of it, clear of the thigh.

Its place is searched, not set: below the corner and out from it, the nearest centre whose core clears the fur band
by CLEAR_FUR, the skirt by CLEAR_FUR and the body by CLEAR_BODY [mine]. The fur cards that would meet it are left out by
tools/create_santa_enchantress_skirt_fur_cards.py, run after this.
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
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mp_objlib as ob  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NAME, FUR, SKIRT, BODY = "SE_SkirtPom", "SE_SkirtFur", "SE_Skirt", "HUM_F_NKD_Body_A_Mesh"
COLL, MAT, ATTR = "SE_ClothesItem", "SE_Clothes", "SE_Region"
SOLE, CY = -0.00676, -0.0199
MM = .001
POM_R = 22.5                    # 45 mm across (pieces.json)
SHELLS = ((3.5, 95), (7.0, 96))  # Hello Owlie's
CLEAR_FUR, CLEAR_BODY = 0.5, 3.0  # mm [mine]
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-skirt-pompom.json"


def out(*a):
    print("OUT", *a, flush=True)


def tree_of(name):
    v, t = ml.world_mesh(bpy.data.objects[name], True)
    return BVHTree.FromPolygons(v, t, all_triangles=True)


def clearance(tree, c, r):
    """mm from a sphere (centre c, radius r mm) to the mesh: negative when they meet."""
    loc = tree.find_nearest(c)[0]
    return ((loc - c).length / MM - r) if loc is not None else 99.0


def main():
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    sk = bpy.data.objects[SKIRT]
    me = sk.data
    piece = [0] * len(me.polygons)
    me.attributes["SE_Piece"].data.foreach_get("value", piece)
    side = [0] * len(me.polygons)
    me.attributes["SE_Side"].data.foreach_get("value", side)
    MW = sk.matrix_world
    front = {i for p in me.polygons if piece[p.index] == 1 and side[p.index] == 0 for i in p.vertices}
    P = {i: MW @ me.vertices[i].co for i in front}
    hem_z = min(q.z for q in P.values())
    # the slit's front corner: the centre front panel's end at her right (x < 0), on the hem
    corner = min((q for q in P.values() if q.z < hem_z + .006 and q.x < 0), key=lambda q: q.x)
    out(f"slit front corner at x {corner.x / MM:.1f} y {(corner.y - CY) / MM:.1f} z {(corner.z - SOLE) / MM / 10:.2f} cm")

    T_fur, T_sk, T_body = tree_of(FUR), tree_of(SKIRT), tree_of(BODY)
    radial = Vector((corner.x, corner.y - CY, 0)).normalized()
    best = None
    # v1 hung it 28 mm below the corner: the right thigh came through it in the walk, run and sneak walk (10 of 20
    # walk frames, 28 mm and more; garment review 2026-12-14). Now it sits on the corner, out in front of the fur:
    # its centre no lower than DZ_MAX below the corner, the least distance out that clears
    DZ_MAX = float(next((a.split("=")[1] for a in ARGS if a.startswith("dz_max=")), 0))
    for dz in np.arange(-30, DZ_MAX + .01, 0.5):
        for dr in np.arange(0, 60.1, 0.5):
            c = corner + Vector((0, 0, -dz * MM)) + radial * (dr * MM)
            cf, cs, cb = clearance(T_fur, c, POM_R), clearance(T_sk, c, POM_R), clearance(T_body, c, POM_R)
            if cf >= CLEAR_FUR and cs >= CLEAR_FUR and cb >= CLEAR_BODY:
                d = dr + abs(dz) * .25          # out from the skirt first, then off the corner's height
                # touching: the core within 2 mm of the fur, the nearest such to the corner
                if cf <= CLEAR_FUR + 2.0 and (best is None or d < best[0]):
                    best = (d, c, cf, cs, cb, dz, dr)
    if best is None:
        raise RuntimeError("no place for the pom-pom: the core meets the fur, the skirt or the body everywhere searched")
    d, c, cf, cs, cb, dz, dr = best
    out(f"centre {dz:.1f} mm below (negative: above) and {dr:.1f} mm out from the corner; core clears fur {cf:.1f}, skirt {cs:.1f}, "
        f"body {cb:.1f} mm")

    part = ml.Part()
    for a in range(8):
        for b in range(14):
            f = lambda aa, bb: c + Vector((math.sin(math.pi * aa / 8) * math.cos(math.tau * bb / 14),
                                           math.sin(math.pi * aa / 8) * math.sin(math.tau * bb / 14),
                                           math.cos(math.pi * aa / 8))) * (POM_R * MM)
            # the rows at the poles are triangles: as quads two of their corners are one point, and the top cap came
            # out open (a hole into the ball, seen from above in the garment review, 2026-12-14)
            pts = ([f(0, 0), f(1, b + 1), f(1, b)] if a == 0 else
                   [f(a, b), f(a, b + 1), f(8, 0)] if a == 7 else
                   [f(a, b), f(a, b + 1), f(a + 1, b + 1), f(a + 1, b)])
            ob.quad(part, pts, f(a + .5, b + .5) - c, 92)
    dropped = 0
    shells = []
    for off, tag in SHELLS:
        for a in range(1, 8):
            for b in range(14):
                g = lambda aa, bb: c + Vector((math.sin(math.pi * aa / 8) * math.cos(math.tau * bb / 14),
                                               math.sin(math.pi * aa / 8) * math.sin(math.tau * bb / 14),
                                               math.cos(math.pi * aa / 8))) * ((POM_R + off) * MM)
                quad = ([g(a, b), g(a, b + 1), g(8, 0), g(8, 0)] if a == 7 else
                        [g(a, b), g(a, b + 1), g(a + 1, b + 1), g(a + 1, b)])
                if any(min(clearance(t, q, 0) for t in (T_fur, T_sk)) < 1.0 or clearance(T_body, q, 0) < 2.0
                       for q in quad + [g(a + .5, b + .5)]):
                    dropped += 1
                    continue
                shells.append((quad, g(a + .5, b + .5) - c, tag))
    # a shell quad can pass through the fur between its corners (v1: 4 crossings): every quad tested whole
    qtris = [t for k in range(len(shells)) for t in ((4 * k, 4 * k + 1, 4 * k + 2), (4 * k, 4 * k + 2, 4 * k + 3))]
    qtree = BVHTree.FromPolygons([q for sh in shells for q in sh[0]], qtris, all_triangles=True)
    hit = {i // 2 for t in (T_fur, T_sk, T_body) for i, _ in qtree.overlap(t)}
    dropped += len(hit)
    for k, (quad, want, tag) in enumerate(shells):
        if k not in hit:
            ob.quad(part, quad[:3] if quad[2] == quad[3] else quad, want, tag)
    if NAME in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[NAME])
    obj, ntris = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR)
    obj.parent = rig
    obj.modifiers.new("Armature", "ARMATURE").object = rig
    pv, pt = ml.world_mesh(obj, True)
    own, pairs = ml.crossings({NAME: (pv, pt), **{n: ml.world_mesh(bpy.data.objects[n], True) for n in (FUR, SKIRT, BODY)}})
    out(f"{NAME}: {ntris} triangles, shell quads left out {dropped}; crossings own {own}, between {pairs}")
    REPORT.write_text(json.dumps(dict(across_mm=2 * POM_R, centre_cm=[round(c.x * 100, 2), round((c.y - CY) * 100, 2),
                                                                       round((c.z - SOLE) * 100, 2)],
                                      below_corner_mm=dz, out_from_corner_mm=dr, clear_fur_mm=round(cf, 1),
                                      clear_skirt_mm=round(cs, 1), clear_body_mm=round(cb, 1), triangles=ntris,
                                      crossings=dict(own=own, between={str(k): v for k, v in pairs.items()})), indent=1))
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        out("saved", bpy.data.filepath)


main()
