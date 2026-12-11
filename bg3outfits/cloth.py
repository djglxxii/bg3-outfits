"""Simulated cloth: the ClothParams a visual carries, and a coarse mesh (proxy) that moves a dense one.

Both forms are read from the local game's HumanArmor.lsx and its GR2s, 2026-11-25 (docs/windows-workflow.md, "Cloth
settings and proxies"). A proxy is a mesh of the same file, flagged Cloth and ClothPhysics and named `<visible>_Proxy`;
the game simulates it, doesn't draw it, and moves the visible cloth mesh `<visible>` with it."""
from __future__ import annotations

import base64
import json
import math
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

from .xmlio import node, attr

PROXY = "_Proxy"
NONE = 0xFFFF
# HUM_F_ARM_Robe_D_Body's values; art/cloth.json overrides some for a mesh. Most never vary in the game's 452 sets.
DEFAULTS = {
    "AngularDrag": ("fvec3", [.0001] * 3), "AngularInertia": ("fvec3", [.5] * 3), "AnimDriveDampingForce": ("float", 0),
    "AnimDriveSpringForce": ("float", 50), "AnimInfluenceMultiplier": ("float", 1),
    "AtmosphericWindEnabled": ("bool", False), "BendingStiffness": ("float", 1), "CentrifugalInertia": ("fvec3", [.5] * 3),
    "ClothMainWindFrequency": ("float", 0), "ClothMainWindSpeed": ("float", 0), "ClothMainWindVariance": ("float", 0),
    "ClothMaxWindDirectionOffset": ("float", 0), "ClothWindDirectionOffsetFrequency": ("float", 0),
    "ClothWindSpeed": ("float", 0), "CollisionMassScale": ("float", 1), "CompressionLimit": ("float", .8),
    "Damping": ("fvec3", [.04] * 3), "DragCoefficient": ("float", .4), "EnableCCD": ("bool", False),
    "EnableVirtualParticles": ("bool", True), "FluidDensity": ("float", .1), "Friction": ("float", .1),
    "FrontalWindSpeed": ("float", 0), "FrontalWindVariance": ("float", 0), "LiftCoefficient": ("float", .01),
    "LinearDrag": ("fvec3", [.0001] * 3), "LinearInertia": ("fvec3", [.5] * 3), "LinearStiffness": ("float", 1),
    "OverrideAtmosphericWind": ("bool", False), "SelfCollisionDistance": ("float", 0),
    "SelfCollisionStiffness": ("float", 0), "SolverFrequency": ("float", 30), "StiffnessFrequency": ("float", 200),
    "StiffnessMultiplier": ("float", 1), "StretchLimit": ("float", 1.2), "TetherConstraintScale": ("float", 1),
    "TetherConstraintStiffness": ("float", 1)}


def valid(kind: str | None, value) -> bool:
    def number(v) -> bool:
        return type(v) in (int, float) and math.isfinite(v)
    if kind == "bool":
        return type(value) is bool
    if kind == "float":
        return number(value)
    return kind == "fvec3" and isinstance(value, list) and len(value) == 3 and all(map(number, value))


def settings(project: Path) -> dict[str, dict]:
    """art/cloth.json, validated: {mesh name's ending: {parameter: value}}, or {} when the file is absent.

    {"meshes": {"Skirt": {"AnimDriveSpringForce": 225, "AnimDriveDampingForce": 75}}} gives the cloth mesh whose name ends
    in _Skirt (or its proxy, which is what is simulated) a ClothParams node: Robe_D's values with those changed."""
    path = project / "art/cloth.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    sets = data.get("meshes") if isinstance(data, dict) else None
    if not isinstance(sets, dict) or not sets or set(data) - {"comment", "meshes"}:
        raise ValueError('cloth.json: expected {"meshes": {"<ending of a mesh name>": {"<parameter>": value}}}')
    for mesh, values in sets.items():
        if not mesh or not isinstance(values, dict):
            raise ValueError(f"cloth.json {mesh}: needs a set of parameters (it may be empty)")
        for name, value in values.items():
            if name not in DEFAULTS:
                raise ValueError(f"cloth.json {mesh}: {name} is not a cloth parameter")
            if not valid(DEFAULTS[name][0], value):
                raise ValueError(f"cloth.json {mesh}: {name} must be a {DEFAULTS[name][0]}")
    return sets


def proxies(names: list[str], cloth: list[bool], physics: list[bool], body: str) -> dict[int, int]:
    """{visible mesh's place: its proxy's place}. A proxy is flagged Cloth and ClothPhysics and named for what it moves."""
    out = {}
    for i, name in enumerate(names):
        if name.endswith(PROXY) != physics[i]:
            raise ValueError(f"{body}: {name}: a proxy is named <visible mesh>{PROXY} and flagged ClothPhysics; both or neither")
        if not physics[i]:
            continue
        visible = name[:-len(PROXY)]
        if not cloth[i] or visible not in names or not cloth[names.index(visible)]:
            raise ValueError(f"{body}: {name}: the proxy and the mesh it moves ({visible}) must both be flagged Cloth")
        out[names.index(visible)] = i
    # The visual leaves proxies out of Objects, and the game gives its Objects to the GR2's meshes in turn: a drawn mesh after
    # a proxy took the wrong material (Sock Hop 1.0.0.14's thigh skin drew with the dress's). Queen's Garments puts its last.
    drawn_after = [names[i] for i in range(len(names)) if not physics[i] and any(p < i for p in out.values())]
    if drawn_after:
        raise ValueError(f"{body}: {', '.join(drawn_after)} come after a cloth proxy; put proxies after every drawn mesh")
    return out


def weld(points: list[tuple]) -> list[int]:
    """The place of each point among the distinct ones, as the game welds a cloth mesh by position."""
    seen: dict[tuple, int] = {}
    return [seen.setdefault(tuple(round(c, 5) for c in p), len(seen)) for p in points]


def within(red: list[bool], triangles: list[tuple], welded: list[int], rings: int) -> set[int]:
    """The welded points at most `rings` triangles away from a free (red) one."""
    near = {welded[i] for i, free in enumerate(red) if free}
    for _ in range(rings):
        near |= {welded[i] for t in triangles if any(welded[j] in near for j in t) for i in t}
    return near


def particles(points: list[tuple], red: list[bool], triangles: list[tuple]) -> list[tuple]:
    """The positions the game simulates, in its order: triangles wholly within two rings of a free vertex, welded by
    position, numbered as they first appear in the triangle list."""
    welded = weld(points)
    near = within(red, triangles, welded, 2)
    order: dict[int, tuple] = {}
    for t in triangles:
        if all(welded[i] in near for i in t):
            for i in t:
                order.setdefault(welded[i], points[i])
    return list(order.values())


def slots(simulated: list[bool]) -> list[int]:
    """The vertex each row of the table is for. The game moves a cloth mesh's simulated vertices to the front: of its
    first N places (N simulated vertices), one that holds another vertex takes the next simulated one from N on."""
    n = sum(simulated)
    beyond = (i for i in range(n, len(simulated)) if simulated[i])
    return [i if simulated[i] else next(beyond) for i in range(n)]


def closest_vertices(visible: tuple, proxy: tuple) -> list[int]:
    """The game's table: for each visible vertex within two rings of a free one, in the order of `slots`, its three
    nearest particles, nearest first; by inverse squared distance, a share under 0.1 is dropped (65535). Both arguments
    are (points, red, triangles), in the GR2's own order (Divine's glTF keeps it)."""
    points, red, triangles = visible
    welded = weld(points)
    near = within(red, triangles, welded, 2)
    sim = particles(*proxy)
    if len(sim) >= NONE:
        raise ValueError(f"the proxy has {len(sim)} particles; their numbers are 16 bits")
    out: list[int] = []
    for i in slots([w in near for w in welded]):
        p = points[i]
        ranked = sorted((sum((a - b) ** 2 for a, b in zip(p, q)), n) for n, q in enumerate(sim))[:3]
        if ranked[0][0] < 1e-10:
            row = [ranked[0][1]]
        else:
            share = [1 / d for d, _ in ranked]
            row = [n for (_, n), s in zip(ranked, share) if s >= .1 * sum(share)]
        out += row + [NONE] * (3 - len(row))
    return out


def packed(table: list[int]) -> str:
    return base64.b64encode(zlib.compress(struct.pack(f"<{len(table)}H", *table))).decode()


def add_cloth(visual: ET.Element, objects: list[tuple[str, bool]], pairs: dict[int, int], tables: dict[int, list[int]],
              names: list[str], params: dict[str, dict], body: str) -> set[str]:
    """ClothParams for the simulated meshes art/cloth.json names, then a ClothProxyMapping: a cloth mesh alone by its own
    ObjectID (the Deathstalker's form), one with a proxy by the proxy's, which lists the mesh it moves. Returns the
    art/cloth.json entries this body used: an item may have cloth on one body only (the Harlequin Costume's coat
    skirts on Body Type 2, none on Body Type 1), so build_assets checks the entries against all bodies together."""
    driven = set(pairs.values())
    used = set()
    for i, (object_id, cloth) in enumerate(objects):
        if not cloth or i in driven:
            continue
        simulated = objects[pairs[i]][0] if i in pairs else object_id
        for ending in [e for e in params if ("_" + names[i]).endswith("_" + e)]:
            used.add(ending)
            entry = node(visual, "ClothParams")
            for name, (kind, value) in DEFAULTS.items():
                value = params[ending].get(name, value)
                attr(entry, name, " ".join(map(str, value)) if kind == "fvec3" else value, kind)
            attr(entry, "UUID", simulated)
    for i, (object_id, cloth) in enumerate(objects):
        if not cloth or i in driven:
            continue
        mapped = node(node(visual, "ClothProxyMapping"), "Object")
        if i not in pairs:
            attr(mapped, "MapKey", object_id)
            continue
        attr(mapped, "MapKey", objects[pairs[i]][0])
        moved = node(node(mapped, "MapValue"), "Object")
        attr(moved, "ClosestVertices", packed(tables[i]), "ScratchBuffer")
        attr(moved, "Name", object_id)
        attr(moved, "NbClosestVertices", len(tables[i]), "int32")
    return used
