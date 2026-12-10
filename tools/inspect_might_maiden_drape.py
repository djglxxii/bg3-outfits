"""Measure the actual Marvelous Designer drapes against their rest-pose avatars."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "reference/game/might-maiden/md"
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdlib
import meshlib as ml


def tris(faces):
    return [(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)]


def read_drape(filename, avatar_path):
    avatar, avatar_groups = mdlib.read_obj(avatar_path)
    avatar = [Vector(p) * 1000 for p in avatar]
    body = BVHTree.FromPolygons(avatar, tris([f for _, faces in avatar_groups for f in faces]), all_triangles=True)
    v, pieces = mdlib.read_obj(filename)
    pieces = [(name, faces) for name, faces in pieces if not name.startswith("Stay ")]
    retained = sorted({i for _, faces in pieces for face in faces for i in face})
    remap = {old: new for new, old in enumerate(retained)}
    v = v[retained]
    pieces = [(name, [[remap[i] for i in face] for face in faces]) for name, faces in pieces]
    return body, mdlib.garment(v, pieces, body)


def inspect(fit, trial, frame):
    directory = MD / fit
    drape_directory = directory / trial if trial else directory
    snapshot = "placed" if frame == "placed" else f"drape-{frame}"
    filename = drape_directory / f"{snapshot}.obj"
    body, (sheet, tags, names, flipped, seams) = read_drape(filename, directory / "avatar.obj")
    triangles = tris(sheet.faces)
    surface = BVHTree.FromPolygons(sheet.verts, triangles, all_triangles=True)
    keys = ml.keyed(sheet.verts, triangles)
    crossings = [(i, j) for i, j in surface.overlap(surface) if i < j and not (keys[i] & keys[j])]
    skin_crossings = surface.overlap(body)
    triangle_pieces = [tag for face, tag in zip(sheet.faces, tags) for _ in range(len(face) - 2)]
    crossings_by_piece = Counter(triangle_pieces[i] for i, _ in skin_crossings)
    offsets = ml.skin_offsets(sheet.verts, body)
    incidence = Counter(tuple(sorted((a, b))) for f in sheet.faces for a, b in zip(f, f[1:] + f[:1]))
    result = {
        "native_drape": str(filename.relative_to(ROOT)),
        "welded_seam_edges": len(seams),
        "nonmanifold_edges": sum(value > 2 for value in incidence.values()),
        "open_edges": sum(value == 1 for value in incidence.values()),
        "sheet_self_crossings": len(crossings),
        "skin_triangle_crossings": len(skin_crossings),
        "skin_offset_mm": np.round(np.percentile(offsets, (0, 5, 50, 95, 100)), 2).tolist(),
        "pieces": {},
        "centres_of_deepest_crossings_mm": [
            [round(c * 1000, 1) for c in sheet.verts[i]] for i in np.argsort(offsets)[:6]
        ],
    }
    for id_, name in enumerate(names):
        fs = [f for f, tag in zip(sheet.faces, tags) if tag == id_]
        ids = sorted({i for f in fs for i in f})
        coords = np.array([tuple(sheet.verts[i]) for i in ids]) * 1000
        area = sum((sheet.verts[b] - sheet.verts[a]).cross(sheet.verts[c] - sheet.verts[a]).length / 2
                   for a, b, c in tris(fs))
        result["pieces"][name] = {
            "bounds_mm": np.round([coords.min(axis=0), coords.max(axis=0)], 1).tolist(),
            "area_mm2": round(area * 1e6, 1),
            "skin_offset_mm": np.round(np.percentile(offsets[ids], (0, 5, 50, 95, 100)), 2).tolist(),
            "skin_triangle_crossings": crossings_by_piece[id_],
            "flipped_on_import": name in flipped,
        }
    report = drape_directory / f"inspection-{frame}.json"
    report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"OUT {fit}: {len(crossings)} cloth crossings, {len(skin_crossings)} skin crossings, "
          f"minimum clearance {min(offsets):.1f} mm. Details: {report}", flush=True)


if __name__ == "__main__":
    command_args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fit", choices=("standard", "fuller", "both"), default="both")
    parser.add_argument("--trial", default="")
    parser.add_argument("--frame", required=True, help="frame number or 'placed' for pre-sewing placement")
    args = parser.parse_args(command_args)
    for fit in (("standard", "fuller") if args.fit == "both" else (args.fit,)):
        inspect(fit, args.trial, args.frame)
