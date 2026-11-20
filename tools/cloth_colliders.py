"""Cloth colliders: read the game's ClothColliderBank, place its spheres on a body's skeleton. Plain Python.

A ClothColliderBank resource (local game data, docs/windows-workflow.md "Cloth colliders") lists Spheres.
Each sphere sits on a bone (AttachedName), at a Position in that bone's own frame, with a Radius. Its Links
name other spheres (by Name), and each link joins the two into a tapered capsule. The bone frames are the
GR2 skeleton's, which Divine's glTF export keeps as node transforms (Y up). Blender's glTF import maps glTF
(x, y, z) to (x, -z, y), so a point in game space is to_blender(point) in the reference scenes.

Used by tools/fit_dorothy_arm_colliders.py and tools/preview_dorothy_cloth.py.
"""
from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path


def _attrs(node) -> dict:
    return {a.get("id"): a.get("value") for a in node.findall("attribute")}


def read_bank(path: Path) -> dict:
    """{resource id: {"name": ..., "spheres": [{"bone", "name", "position", "radius", "links"}]}} from an LSX."""
    root = ET.parse(path).getroot()
    out = {}
    for region in root.iter("region"):
        if region.get("id") != "ClothColliderBank":
            continue
        for res in region.iter("node"):
            if res.get("id") != "Resource":
                continue
            a = _attrs(res)
            spheres = []
            for s in res.iter("node"):
                if s.get("id") != "Spheres":
                    continue
                sa = _attrs(s)
                spheres.append({
                    "bone": sa["AttachedName"], "name": sa["Name"],
                    "position": [float(v) for v in sa["Position"].split()], "radius": float(sa["Radius"]),
                    "links": [_attrs(l)["Link"] for l in s.iter("node") if l.get("id") == "Links"],
                })
            out[a["ID"]] = {"name": a.get("Name"), "spheres": spheres}
    return out


def capsules(spheres: list[dict]) -> list[tuple[dict, dict | None]]:
    """Each link as a (sphere, sphere) capsule, plus (sphere, None) for a sphere in no link."""
    by_name = {s["name"]: s for s in spheres}
    pairs, linked = [], set()
    for s in spheres:
        for other in s["links"]:
            if other in by_name:
                pairs.append((s, by_name[other]))
                linked.update((s["name"], other))
    pairs += [(s, None) for s in spheres if s["name"] not in linked]
    return pairs


# 4x4 matrices as row-major nested lists; quaternions as glTF (x, y, z, w)
def _mat(q=(0.0, 0.0, 0.0, 1.0), t=(0.0, 0.0, 0.0), s=(1.0, 1.0, 1.0)):
    x, y, z, w = q
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[i][0] * s[0], r[i][1] * s[1], r[i][2] * s[2], t[i]] for i in range(3)] + [[0.0, 0.0, 0.0, 1.0]]


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def apply(m, p):
    return [m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3)]


def inverse_rigid(m):
    """Inverse of a rotation-and-translation matrix (the skeleton's scales are 1 within 1e-6)."""
    r = [[m[j][i] for j in range(3)] for i in range(3)]
    t = [-sum(r[i][k] * m[k][3] for k in range(3)) for i in range(3)]
    return [r[i] + [t[i]] for i in range(3)] + [[0.0, 0.0, 0.0, 1.0]]


def gltf_bones(path: Path) -> dict:
    """{bone name: world matrix in game space} from a Divine glTF export of a body."""
    g = json.loads(Path(path).read_text(encoding="utf-8"))
    nodes = g["nodes"]
    out = {}

    def walk(i, parent):
        n = nodes[i]
        m = _mul(parent, _mat(n.get("rotation", (0, 0, 0, 1)), n.get("translation", (0, 0, 0)),
                              n.get("scale", (1, 1, 1))))
        if "name" in n:
            out[n["name"]] = m
        for c in n.get("children", []):
            walk(c, m)

    for i in g["scenes"][g.get("scene", 0)]["nodes"]:
        walk(i, _mat())
    return out


def to_blender(p):
    return [p[0], -p[2], p[1]]


def to_game(p):
    return [p[0], p[2], -p[1]]


def centre(sphere: dict, bones: dict):
    """A sphere's centre in game space at the bind pose."""
    return apply(bones[sphere["bone"]], sphere["position"])


def local_position(bone: str, point_game, bones: dict):
    """A game-space point in the bone's own frame: the Position a sphere there takes."""
    return apply(inverse_rigid(bones[bone]), point_game)


def distance(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))
