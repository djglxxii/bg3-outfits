"""Taper the existing R5 Harlequin BT2 cravat band at its sprint contacts.

  tools/bin/blender.cmd --background <R5.blend> --python-exit-code 1
      --python tools/fit_harlequin_m_cravat_motion.py -- <new.blend> <evidence.json>

Input R5 has one weight set per rolled section and its ends seated in the knot.
The fit only moves points along each existing roll's long axis. It shortens the
straight cloth between the rounded ends, moving each end as a whole.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy
from mathutils.bvhtree import BVHTree


SECTIONS = 134
PERIMETER = 26
MM = 0.001
R5_BAND_SHA256 = "ae54603f25e0246c3d5e94e791545de4dd776361f837ca1bcb3cd2b3cf6686f3"
# Ramp in, full clearance begins, full clearance ends, ramp out, then mm from
# the lower/upper roll edge. HUM_M and ELF_M sprint against opposite edges at
# the right shoulder. Two independent HUM_M collar contacts use the upper lip.
TAPERS = (
    (87, 92, 102, 108, 4.75, 1.50),
    (12, 16, 22, 27, 0.00, 3.75),
    (36, 43, 48, 53, 0.00, 3.25),
)


def smoothstep(t):
    x = min(1.0, max(0.0, t))
    return x * x * (3 - 2 * x)


def dimensions(section, direction):
    across = [(p - section[9]).dot(direction) for p in section]
    width = (max(across) - min(across)) / MM
    thickness = (section[13] - section[0]).cross(direction).length / MM
    return round(width, 4), round(thickness, 4)


def adjust_band(obj):
    mesh = obj.data
    regions = mesh.attributes["HQM_Region"].data
    band = [p for p in mesh.polygons if regions[p.index].value == 40]
    band_vertices = {i for p in band for i in p.vertices}
    if band_vertices != set(range(SECTIONS * PERIMETER + 2)):
        raise ValueError("Expected the 134-section R5 band and its end caps")
    points = b"".join(struct.pack("<3f", *v.co) for v in mesh.vertices[:len(band_vertices)])
    if hashlib.sha256(points).hexdigest() != R5_BAND_SHA256:
        raise ValueError("Open a fit with the original, untapered R5 band first")
    edge_uses = Counter(key for face in band for key in face.edge_keys)
    if set(edge_uses.values()) != {2}:
        raise ValueError("Expected a closed band")

    world = obj.matrix_world
    inverse = world.inverted()
    report = {}
    for first, plateau_start, plateau_end, last, lower, upper in TAPERS:
        for k in range(first + 1, last):
            fit = smoothstep((k - first) / (plateau_start - first))
            fit *= smoothstep((last - k) / (last - plateau_end))
            start = k * PERIMETER
            vertices = mesh.vertices[start:start + PERIMETER]
            section = [world @ v.co for v in vertices]
            # The two straight-to-round joins on the outer face delimit its width.
            across = section[17] - section[9]
            straight = across.length
            direction = across.normalized()
            if straight <= (lower + upper) * fit * MM:
                raise ValueError(f"The rounded ends would meet at section {k}")
            height = [(p - section[9]).dot(direction) for p in section]
            offsets = []
            for v, point, h in zip(vertices, section, height):
                fraction = max(0.0, min(1.0, h / straight))
                offset = ((1 - fraction) * lower - fraction * upper) * fit
                if abs(offset) > 1e-6:
                    v.co = inverse @ (point + direction * (offset * MM))
                offsets.append(offset)
            actual_section = [world @ v.co for v in vertices]
            width_before, thickness_before = dimensions(section, direction)
            width_after, thickness_after = dimensions(actual_section, direction)
            report[k] = {
                "width_mm": [width_before, width_after],
                "thickness_mm": [thickness_before, thickness_after],
                "max_move_mm": round(max(abs(offset) for offset in offsets), 4),
            }
    mesh.update()
    return report


def collar_support(obj):
    collar = bpy.data.objects["HQM_Collar"]
    tree = BVHTree.FromPolygons([collar.matrix_world @ v.co for v in collar.data.vertices],
                               [tuple(p.vertices) for p in collar.data.polygons])
    world = [obj.matrix_world @ v.co for v in obj.data.vertices[:SECTIONS * PERIMETER]]
    return [round(min(tree.find_nearest(p)[3] for p in world[i:i + PERIMETER]) / MM, 4)
            for i in range(0, len(world), PERIMETER)]


def main():
    output, evidence = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1:])
    if output.exists() or evidence.exists() or output == evidence:
        raise FileExistsError("Choose distinct new output and evidence files")
    source = bpy.data.filepath
    cravat = bpy.data.objects["HQM_Cravat"]
    before = collar_support(cravat)
    sections = adjust_band(cravat)
    after = collar_support(cravat)
    for k, section in sections.items():
        section["rest_gap_to_collar_mm"] = [before[k], after[k]]
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    evidence.write_text(json.dumps({"source": source, "sections": sections}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
