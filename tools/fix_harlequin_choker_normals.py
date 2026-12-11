"""Harlequin Outfit, Motley: the choker band's normals split the same way all round (1.0.0.53).

The user, 2026-12-11, in game (character sheet, a drow seen from her left): "I can see a crease in places" on the gold
choker, a vertical light/dark step across the band's full height a little behind the ear. Cause: the band is made with
sharp_angle=40 (tools/create_harlequin_choker.py, meshlib.make_object), but the band is a cone, so the angle between its
outer (and inner) face and the 0.5 mm chamfers at its rims runs from 25 to 64 degrees round the ring. Where it was over 40
the rim was split and the face shaded flat; where it was under, the face's rim normals were averaged with the chamfer's
and the whole 17 mm face (one quad tall) shaded as tilted. The switch made a step at az +-100 and +-30, and the back half
alternated edge by edge. Fix: every band edge sharper than SHARP_DEG is split, every other band edge smooth. The band's
edges fall in two groups with nothing between (0-10 degrees across the face, 25-64 at the rims), so 18 [mine] splits
the rims all round and nothing else. No vertex moves: positions, UVs and weights stay as they are.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/fix_harlequin_choker_normals.py -- [--save]

tools/create_harlequin_choker.py calls band_sharp() after making the band, so a rebuilt choker gets the same split.
"""
import math
import sys

import bmesh
import bpy
import numpy as np

SHARP_DEG = 18.0
BAND = 12                       # HQ_Region of the band (13: ring, links, pendant, clasp)


def band_sharp(obj, sharp_deg=SHARP_DEG):
    """Split the band's edges sharper than sharp_deg, smooth the rest of the band; returns (sharp, smooth, changed)."""
    me = obj.data
    reg = np.zeros(len(me.polygons), np.int64)
    me.attributes["HQ_Region"].data.foreach_get("value", reg)
    bm = bmesh.new()
    bm.from_mesh(me)
    sharp = smooth = changed = 0
    for e in bm.edges:
        fs = e.link_faces
        if len(fs) != 2 or any(reg[f.index] != BAND for f in fs):
            continue
        s = math.degrees(e.calc_face_angle()) > sharp_deg
        changed += (not e.smooth) != s
        e.smooth = not s
        sharp += s
        smooth += not s
    bm.to_mesh(me)
    bm.free()
    me.update()
    return sharp, smooth, changed


if __name__ == "__main__":
    ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    n_sharp, n_smooth, n_changed = band_sharp(bpy.data.objects["HQ_Choker"])
    print(f"OUT band edges: sharp {n_sharp}, smooth {n_smooth}, changed {n_changed}", flush=True)
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath, flush=True)
