from __future__ import annotations

import copy
import json
import math
import re
import struct
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from .model import RACES, SLOTS, SKIN_TWINS, is_weapon, stats_id
from .tools import TEXCONV, divine, run
from .xmlio import save, node, attr, write
from .material import (settings as material_settings, default_preset, SHADERS, shader_file,
                       GLASS_SHADER, GLASS_MATERIAL_TYPE, SKIN_MATERIALS, for_body, dye_colors)
from .cloth import settings as cloth_settings, proxies, closest_vertices, add_cloth

FORMATS = {"BM": "BC3_UNORM_SRGB", "NM": "BC5_UNORM", "PM": "BC1_UNORM", "MSK": "BC1_UNORM"}
PARAMETERS = {"BM": "basecolor", "NM": "normalmap", "PM": "physicalmap", "MSK": "MSKColor"}


def content_dir(module: str) -> str:
    # BG3 loads resource banks only from [PAK]_* folders below Content; loose
    # Content/*.lsf files are packed but never read, leaving the garment invisible.
    # A Toolkit folder (<Name>_<UUID>) keeps its banks in [PAK]_<Name>, as Toolkit-built mods do.
    from .model import FOLDER
    folder = FOLDER.fullmatch(module)
    return f"Public/{module}/Content/[PAK]_{folder['name'] if folder else module}"


def dds_pixels(dds: bytes) -> bytes:
    """The RGBA bytes of an uncompressed R8G8B8A8 DDS's first level."""
    if dds[:4] != b"DDS ":
        raise ValueError("Not a DDS file")
    height, width = struct.unpack_from("<II", dds, 12)
    offset = 148 if dds[84:88] == b"DX10" else 128
    pixels = dds[offset:offset + width * height * 4]
    if len(pixels) != width * height * 4:
        raise ValueError("DDS is not uncompressed 8-bit RGBA")
    return pixels


def rgba8(texture: Path, scratch: Path) -> bytes:
    """The texture as an uncompressed R8G8B8A8 DDS."""
    scratch.mkdir()
    run([TEXCONV, "-nologo", "-y", "-m", "1", "-f", "R8G8B8A8_UNORM", "-o", scratch, texture.resolve()])
    converted = next(scratch.glob("*.[dD][dD][sS]"), None)
    if converted is None:
        raise ValueError(f"texconv produced no DDS for {texture}")
    return converted.read_bytes()


def alpha_coverage(dds: bytes) -> dict:
    """Clear/solid fractions of an uncompressed R8G8B8A8 DDS, and the colour under clear texels."""
    pixels = dds_pixels(dds)
    alpha = pixels[3::4]
    mask = alpha.translate(bytes(1 if a < 128 else 0 for a in range(256)))
    clear = mask.count(1)
    # Sample the colour; the counts above are exact. Hop from clear texel to clear texel: a fixed
    # stride lands on the same columns in every row, and at 4096 it stepped over a 160 px clear block.
    step = max(1, len(alpha) // 65536)
    under, i = [], mask.find(1)
    while i >= 0:
        under.append(max(pixels[i * 4:i * 4 + 3]))
        i = mask.find(1, i + step)
    return {"clear": clear / len(alpha), "solid": 1 - clear / len(alpha),
            "colour_under_clear": sum(under) / len(under) / 255 if under else None}


def check_cutout(texture: Path, scratch: Path) -> dict:
    """An alpha-tested material needs real transparency, with colour filled in beneath it."""
    coverage = alpha_coverage(rgba8(texture, scratch))
    if coverage["clear"] < 0.001 or coverage["solid"] < 0.001:
        raise ValueError(f"{texture.name}: an alpha-tested shader needs both see-through (alpha < 0.5) "
                         f"and solid areas in the base colour alpha; found {coverage['clear']:.1%} see-through")
    if coverage["colour_under_clear"] < 4 / 255:
        raise ValueError(f"{texture.name}: colour under the see-through areas is black; fill it with the "
                         "neighbouring fibre colour or the edges turn dark at a distance")
    return coverage


def check_tint(texture: Path, scratch: Path) -> float:
    """A glass lens needs a see-through base colour; returns its mean alpha (0-1)."""
    alpha = dds_pixels(rgba8(texture, scratch))[3::4]
    mean = sum(alpha) / len(alpha) / 255
    if not 0.02 < mean < 0.98:
        raise ValueError(f"{texture.name}: a glass lens needs a see-through base colour alpha; its mean is {mean:.2f}")
    return mean


def vertex_color_mask(authored: dict, primitive: dict, body: str) -> str:
    """SupportsVertexColorMask for a visual. It lets other items' mask slots hide this mesh's
    COLOR_0-coded vertices, so it needs COLOR_0 in the converted mesh."""
    if not authored["vertex_color_mask"]:
        return "False"
    if "COLOR_0" not in primitive.get("attributes", {}):
        raise ValueError(f"{body}: vertex_color_mask is set but the mesh has no COLOR_0; export the "
                         "active colour attribute (export_vertex_color='ACTIVE')")
    return "True"


def visual_meshes(gltf: dict, stem: str, body: str) -> dict:
    """The meshes of a converted GR2, read from LSLib's glTF export of it.

    Returns {"objects": [(ObjectID, cloth), ...], "lods": [level, ...], "primitives": [...], "names": [mesh, ...],
    "proxies": {cloth mesh's place: its proxy's place}, "bounds": (min, max)}. ObjectIDs are
    `<GR2 stem>.<mesh>.<index>`, the index being the mesh's place in the GR2 (a vanilla-built multi-mesh visual,
    Tasha's Cauldron's Deathstalker, ends its IDs .0 to .9 in mesh order). A mesh is cloth when its per-mesh EXT_lslib_profile says Cloth (the Blender addon's ls_properties.cloth); it must carry
    COLOR_0, whose red is the paint (1 free, 0 pinned). Every mesh is one skinned primitive, and the meshes share the
    visual's one material. Distance versions (tools/make_lods.py) follow the close-up meshes; check_lods has the rules."""
    mesh_list = gltf.get("meshes", [])
    if not mesh_list:
        raise ValueError(f"{body}: the GR2 has no mesh")
    if not gltf.get("skins"):
        raise ValueError(f"{body}: mesh has no skin; transfer weights from the matching vanilla body")
    objects, lods, distances, primitives, names, physics = [], [], [], [], [], []
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for index, mesh in enumerate(mesh_list):
        name = mesh.get("name")
        if not name:
            raise ValueError(f"{body}: LSLib did not report the model and mesh names")
        if len(mesh.get("primitives", [])) != 1:
            raise ValueError(f"{body}: {name} has several primitives/materials; export one material per mesh")
        primitive = mesh["primitives"][0]
        attributes = primitive.get("attributes", {})
        if not {"JOINTS_0", "WEIGHTS_0"}.issubset(attributes):
            raise ValueError(f"{body}: {name} has no skin; transfer weights from the matching vanilla body")
        profile = mesh.get("extensions", {}).get("EXT_lslib_profile", {})
        lods.append(int(profile.get("LOD", 0)))
        distances.append(float(profile.get("LODDistance", 0)))
        cloth = bool(profile.get("Cloth"))
        if cloth and "COLOR_0" not in attributes:
            raise ValueError(f"{body}: cloth mesh {name} has no COLOR_0; its red paints free (1) and pinned (0)")
        bounds = gltf["accessors"][attributes["POSITION"]]
        lo = [min(a, b) for a, b in zip(lo, bounds["min"])]
        hi = [max(a, b) for a, b in zip(hi, bounds["max"])]
        objects.append((f"{stem}.{name}.{index}", cloth))
        primitives.append(primitive)
        names.append(name)
        physics.append(bool(profile.get("ClothPhysics")))
    if all(cloth for _, cloth in objects):
        raise ValueError(f"{body}: every mesh is cloth; the garment itself must be a skinned, non-cloth mesh")
    check_lods(names, lods, distances, [cloth for _, cloth in objects], body)
    return {"objects": objects, "lods": lods, "primitives": primitives, "names": names,
            "proxies": proxies(names, [cloth for _, cloth in objects], physics, body), "bounds": (lo, hi)}


def check_lods(names: list[str], lods: list[int], distances: list[float], cloth: list[bool], body: str) -> None:
    """The vanilla form of distance versions (478 visuals of HumanArmor.lsx, 2026-11-25): the GR2 holds the close-up
    meshes first, then every level whole and in order, each mesh named `<close-up mesh>_LODn`; a level's meshes share
    one LODDistance, the metres from the camera where the next level takes over, and the last level's is 0."""
    levels = max(lods) + 1
    if levels == 1:
        if any(distances):
            raise ValueError(f"{body}: a LOD 0 mesh has a LODDistance but there is no LOD 1 to take over there")
        return
    if any(cloth):
        raise ValueError(f"{body}: cloth meshes with LOD meshes have not been tested; leave the LODs out")
    close_up = [name for name, level in zip(names, lods) if level == 0]
    expected = [name + (f"_LOD{level}" if level else "") for level in range(levels) for name in close_up]
    if not close_up or names != expected or lods != sorted(lods):
        raise ValueError(f"{body}: the LOD meshes must repeat every LOD 0 mesh, level by level, named <mesh>_LODn; "
                         f"expected {', '.join(expected) or 'a LOD 0 mesh'}; got "
                         + ", ".join(f"{name} (LOD {level})" for name, level in zip(names, lods)))
    until = []
    for level in range(levels):
        here = {d for d, at in zip(distances, lods) if at == level}
        if len(here) != 1:
            raise ValueError(f"{body}: the meshes of LOD {level} have different LODDistances: "
                             + ", ".join(map(str, sorted(here))))
        until.append(here.pop())
    if until[-1] or until[0] <= 0 or any(a >= b for a, b in zip(until, until[1:-1])):
        raise ValueError(f"{body}: LODDistance must rise from level to level and be 0 at the last LOD; got "
                         + ", ".join(map(str, until)))


def accessor(gltf: dict, binary: bytes, index: int) -> list[tuple]:
    """A glTF accessor's elements, read from the (single) binary buffer."""
    a = gltf["accessors"][index]
    view = gltf["bufferViews"][a["bufferView"]]
    element = "<" + {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]] * {
        5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
    size = struct.calcsize(element)
    start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = view.get("byteStride", size)
    return [struct.unpack_from(element, binary, start + i * stride) for i in range(a["count"])]


def check_bound(gltf: dict, folder: Path, body: str) -> None:
    """Refuse a converted mesh that follows a single bone. Divine's glTF import writes such a mesh without bone weights,
    and unless its Rigid property is set the game draws it where it lies at rest: the Y2K glasses, all Head_M, hung in
    the air beside the moving head (1.0.0.6 and 1.0.0.7, in game 2026-11-24). Larian's one-bone meshes are Rigid."""
    binary = (folder / gltf["buffers"][0]["uri"]).read_bytes()
    for mesh in gltf.get("meshes", []):
        if mesh.get("extensions", {}).get("EXT_lslib_profile", {}).get("Rigid"):
            continue
        attributes = mesh["primitives"][0]["attributes"]
        joints = accessor(gltf, binary, attributes["JOINTS_0"])
        weights = accessor(gltf, binary, attributes["WEIGHTS_0"])
        bones = {j for js, ws in zip(joints, weights) for j, w in zip(js, ws) if w > 0}
        if len(bones) < 2:
            raise ValueError(f"{body}: every vertex of {mesh.get('name')} follows the same bone, so Divine drops its weights "
                             "and the game leaves it at the rest pose. Join it to a mesh that follows other bones, or give "
                             "one hidden vertex a little weight of a second bone")


def glass_objects(found_meshes: dict, suffix: str | None, body: str) -> set[str]:
    """The ObjectIDs of the glass meshes: those whose mesh names end in the item's glass_suffix, and their LODs. At
    least one, and never all of them: the frame must be an ordinary mesh."""
    if not suffix:
        return set()
    glass = {object_id for (object_id, _), name in zip(found_meshes["objects"], found_meshes["names"])
             if re.sub(r"_LOD\d+$", "", name).endswith(suffix)}
    if not glass:
        raise ValueError(f"{body}: glass_suffix is {suffix} but no mesh name ends in it: "
                         + ", ".join(found_meshes["names"]))
    if any(cloth for object_id, cloth in found_meshes["objects"] if object_id in glass):
        raise ValueError(f"{body}: a glass mesh cannot be cloth")
    if len(glass) == len(found_meshes["objects"]):
        raise ValueError(f"{body}: every mesh is glass; the item needs an ordinary mesh too")
    return glass


def skin_objects(found_meshes: dict, suffix: str | None, body: str) -> dict[str, str]:
    """{ObjectID: MaterialID} of the bare-skin meshes: those whose mesh names end in the item's skin_suffix, and their
    LODs, on the material of the body they are worn on, so they take the character's own skin. With no skin_suffix,
    a mesh named ..._Skin is refused: it would be drawn in the item's own material and dye (the Kunoichi feet came out
    red in game, 1.0.0.17)."""
    if not suffix:
        bare = [name for name in found_meshes["names"] if re.sub(r"_LOD\d+$", "", name).endswith("_Skin")]
        if bare:
            raise ValueError(f"{body}: {', '.join(bare)} look like bare skin, but art/material.json sets no "
                             'skin_suffix; set "skin_suffix": "_Skin", or they are drawn in the item\'s dye')
        return {}
    if body not in SKIN_MATERIALS:
        raise ValueError(f"{body}: the skin material of this body is not recorded (bg3outfits/material.py)")
    skin = {object_id: SKIN_MATERIALS[body] for (object_id, _), name in zip(found_meshes["objects"], found_meshes["names"])
            if re.sub(r"_LOD\d+$", "", name).endswith(suffix)}
    if not skin:
        raise ValueError(f"{body}: skin_suffix is {suffix} but no mesh name ends in it: "
                         + ", ".join(found_meshes["names"]))
    if any(cloth for object_id, cloth in found_meshes["objects"] if object_id in skin):
        raise ValueError(f"{body}: a skin mesh cannot be cloth")
    if len(skin) == len(found_meshes["objects"]):
        raise ValueError(f"{body}: every mesh is skin; the item needs an ordinary mesh too")
    return skin


def skin_twins(project: Path, found: dict) -> dict[str, str]:
    """{twin body: base body} of the skin twins (model.SKIN_TWINS) whose base body has a mesh, when the item has
    bare-skin pieces: each gets its own visual (skin_twin)."""
    if not material_settings(project)["skin_suffix"]:
        return {}
    return {twin: base for twin, (base, _) in SKIN_TWINS.items() if base in found and twin not in found}


def skin_twin(visual: ET.Element, visual_id: str, name: str, skin: dict[str, str], twin: str) -> ET.Element:
    """A copy of a fitted body's visual for a skin twin: the same GR2, meshes, cloth and masks, with its bare-skin meshes
    (`skin`, ObjectID -> material) on the twin body's own skin material, as the Queen set gives tieflings."""
    out = copy.deepcopy(visual)
    for a in out.findall("attribute"):
        a.set("value", {"ID": visual_id, "Name": name}.get(a.get("id"), a.get("value")))
    for obj in out.findall("children/node[@id='Objects']"):
        if obj.find("attribute[@id='ObjectID']").get("value") in skin:
            obj.find("attribute[@id='MaterialID']").set("value", SKIN_MATERIALS[twin])
    return out


def layer_objects(found_meshes: dict, suffix: str | None, body: str) -> set[str]:
    """The ObjectIDs of the item's second garment: the meshes whose names end in its layer_suffix, and their LODs. At
    least one, and never all of them. Cloth may be a layer; a proxy is never drawn. A skin twin's own mesh may leave the
    layer out (the Kunoichi fan, which a tiefling's tail would pass through)."""
    if not suffix:
        return set()
    layer = {object_id for (object_id, _), name in zip(found_meshes["objects"], found_meshes["names"])
             if re.sub(r"_LOD\d+$", "", name).endswith(suffix)}
    if not layer and body in SKIN_TWINS:
        return set()
    if not layer:
        raise ValueError(f"{body}: layer_suffix is {suffix} but no mesh name ends in it: "
                         + ", ".join(found_meshes["names"]))
    if len(layer) == len(found_meshes["objects"]):
        raise ValueError(f"{body}: every mesh is the layer; the item needs a mesh on its own material too")
    return layer


def two_sided_objects(found_meshes: dict, suffix: str | None, body: str) -> set[str]:
    """The ObjectIDs of the meshes drawn on both sides: those whose mesh names end in the item's two_sided_suffix, and
    their LODs. At least one, and never all of them (then the item's own shader would be the two-sided one). Cloth may be
    two-sided; a proxy (named <mesh>_Proxy) is never drawn."""
    if not suffix:
        return set()
    two = {object_id for (object_id, _), name in zip(found_meshes["objects"], found_meshes["names"])
           if re.sub(r"_LOD\d+$", "", name).endswith(suffix)}
    if not two:
        raise ValueError(f"{body}: two_sided_suffix is {suffix} but no mesh name ends in it: "
                         + ", ".join(found_meshes["names"]))
    if len(two) == len(found_meshes["objects"]):
        raise ValueError(f"{body}: every mesh is two-sided; give the item shader CHAR_BASE_AlphaTest_2S instead")
    return two


def add_objects(visual: ET.Element, objects: list[tuple[str, bool]], material_id: str,
                materials: dict[str, str] | None = None, lods: list[int] | None = None,
                hidden: set[str] | None = None) -> None:
    """One Objects entry per drawn mesh, on the visual's material or on its own (`materials` maps a glass or skin mesh's
    ObjectID to its MaterialID), at its level of `lods` (0 when left out). A cloth proxy (`hidden`) has none: Toolkit-made
    mods (Queen's Garments) leave it out."""
    for (object_id, _), level in zip(objects, lods or [0] * len(objects)):
        if object_id in (hidden or ()):
            continue
        obj = node(visual, "Objects")
        attr(obj, "ObjectID", object_id)
        attr(obj, "MaterialID", (materials or {}).get(object_id, material_id))
        attr(obj, "LOD", level, "uint8")


def cloth_tables(gltf: dict, folder: Path, found_meshes: dict, body: str) -> dict[int, list[int]]:
    """The ClosestVertices table of each cloth mesh that a proxy moves, by the mesh's place."""
    if not found_meshes["proxies"]:
        return {}
    binary = (folder / gltf["buffers"][0]["uri"]).read_bytes()

    def read(index: int) -> tuple:
        primitive = gltf["meshes"][index]["primitives"][0]
        points = accessor(gltf, binary, primitive["attributes"]["POSITION"])
        red = [c[0] > 0 for c in accessor(gltf, binary, primitive["attributes"]["COLOR_0"])]
        flat = [i for (i,) in accessor(gltf, binary, primitive["indices"])]
        return points, red, [tuple(flat[i:i + 3]) for i in range(0, len(flat), 3)]

    out = {}
    for visible, proxy in found_meshes["proxies"].items():
        cloth, coarse = read(visible), read(proxy)
        for index, (_, red, _) in ((visible, cloth), (proxy, coarse)):
            if not any(red) or all(red):
                raise ValueError(f"{body}: {found_meshes['names'][index]} needs both free (red) and pinned vertices")
        out[visible] = closest_vertices(cloth, coarse)
    return out


def cloth_colliders(project: Path) -> dict[str, list[dict]]:
    """art/cloth_collider.json, validated: {body: [sphere, ...]}, or {} when the file is absent.

    The game's cloth collides with bone capsules (docs/windows-workflow.md, "Cloth colliders"). Each sphere
    is {"name", "bone", "position": [x, y, z] in the bone's own frame, "radius" in metres, "links": [names]};
    a link joins two spheres into a capsule. tools/fit_dorothy_colliders.py writes one."""
    path = project / "art/cloth_collider.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    bodies = data.get("bodies") if isinstance(data, dict) else None
    if not isinstance(bodies, dict) or not bodies:
        raise ValueError(f"{path.name}: expected {{\"bodies\": {{\"HUM_F\": {{\"spheres\": [...]}}}}}}")
    out = {}
    for body, entry in bodies.items():
        where = f"{path.name} {body}"
        if body not in RACES and body not in SKIN_TWINS:
            raise ValueError(f"{where}: unknown body")
        spheres = entry.get("spheres") if isinstance(entry, dict) else None
        if not isinstance(spheres, list) or not spheres:
            raise ValueError(f"{where}: needs a list of spheres")
        names = [s.get("name") if isinstance(s, dict) else None for s in spheres]
        if len(set(names)) != len(names):
            raise ValueError(f"{where}: sphere names must be unique")
        for s in spheres:
            if not isinstance(s, dict) or not all(isinstance(s.get(k), str) and s[k] for k in ("name", "bone")):
                raise ValueError(f"{where}: each sphere needs a name and a bone")
            position, radius, links = s.get("position"), s.get("radius"), s.get("links", [])
            if (not isinstance(position, list) or len(position) != 3
                    or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in position)):
                raise ValueError(f"{where} {s['name']}: position must be three numbers (the bone's frame)")
            if not isinstance(radius, (int, float)) or not math.isfinite(radius) or not 0 < radius < 1:
                raise ValueError(f"{where} {s['name']}: radius must be a number of metres between 0 and 1")
            if not isinstance(links, list) or any(l not in names or l == s["name"] for l in links):
                raise ValueError(f"{where} {s['name']}: links must name other spheres in the set")
        out[body] = spheres
    return out


def check_collider(body: str, spheres: list[dict], objects: list[tuple[str, bool]], skeleton: set[str]) -> None:
    """A collider set only acts on cloth, and its spheres must sit on bones the mesh's skeleton has."""
    if not any(cloth for _, cloth in objects):
        raise ValueError(f"{body}: art/cloth_collider.json has spheres for this body, but its mesh has no cloth")
    missing = sorted({s["bone"] for s in spheres} - skeleton)
    if missing:
        raise ValueError(f"{body}: collider spheres name bones the skeleton lacks: {', '.join(missing)}")


def add_cloth_collider(bank: ET.Element, resource_id: str, name: str, spheres: list[dict]) -> None:
    """A ClothColliderBank resource in the vanilla form (HUM_F_NKD_Body_ClothCollider)."""
    resource = node(bank, "Resource")
    attr(resource, "ID", resource_id)
    attr(resource, "Name", name, "LSString")
    for s in spheres:
        sphere = node(resource, "Spheres")
        attr(sphere, "AttachedName", s["bone"])
        attr(sphere, "Name", s["name"])
        attr(sphere, "Position", " ".join(str(float(v)) for v in s["position"]), "fvec3")
        attr(sphere, "Radius", float(s["radius"]), "float")
        for link in s.get("links", []):
            attr(node(sphere, "Links"), "Link", link)


def add_texture_parameter(material: ET.Element, kind: str, texture_id: str, group: str = "01 Texture Map") -> None:
    param = node(material, "Texture2DParameters")
    attr(param, "ParameterName", PARAMETERS[kind])
    attr(param, "ID", texture_id)
    attr(param, "Enabled", "True", "bool")
    attr(param, "ExportAsPreset", "True", "bool")
    attr(param, "GroupName", group)


def asset_uuid(m: dict, key: str) -> str:
    return str(uuid.uuid5(uuid.UUID(m["uuid"]), key))


WEAPON_MESH = "WPN"            # a weapon's one mesh: art/mesh/WPN.glb (.gltf, .gr2)
# Larian's plain textured shader, the non-virtual-texture Base_VT that vanilla weapons use: basecolor, normalmap and
# physicalmap in group "Texture Map" (Materials.pak Base.lsf, read 2026-12-14). No dye channels.
WEAPON_SHADER = "Public/Shared/Assets/Materials/Base/Base.lsf"


def meshes(project: Path, m: dict) -> dict[str, Path]:
    if is_weapon(m):
        files = [p for p in (project / "art/mesh").glob("*") if p.suffix.lower() in {".glb", ".gltf", ".dae", ".gr2"}]
        stray = [p.name for p in files if p.stem != WEAPON_MESH]
        if stray:
            raise ValueError(f"A weapon's mesh is art/mesh/{WEAPON_MESH}.*; remove " + ", ".join(stray))
        if len(files) > 1:
            raise ValueError(f"Choose one source mesh format for {WEAPON_MESH}: {files}")
        if not files:
            raise ValueError(f"A weapon needs art/mesh/{WEAPON_MESH}.glb (its rigid mesh on the vanilla attach dummies)")
        return {WEAPON_MESH: files[0]}
    found = {}
    for body in [*RACES, *SKIN_TWINS]:
        matches = [p for p in (project / "art/mesh").glob(body + ".*")
                   if p.suffix.lower() in {".glb", ".gltf", ".dae", ".gr2"}]
        if len(matches) > 1:
            raise ValueError(f"Choose one source mesh format for {body}: {matches}")
        if matches:
            found[body] = matches[0]
    if found:
        # A skin twin's own mesh (TIF_F.glb beside HUM_F.glb): the race draws it in place of the human fit, as the
        # Kunoichi top without the fan a tiefling's tail would pass through (2026-12-06). It needs its base body's fit.
        orphans = [twin for twin in found if twin in SKIN_TWINS and SKIN_TWINS[twin][0] not in found]
        if orphans:
            raise ValueError(", ".join(f"{t} needs {SKIN_TWINS[t][0]}'s mesh too: it replaces that fit for one race"
                                       for t in orphans))
        missing = set(m["bodies"]) - set(found)
        if missing:
            raise ValueError("Missing required meshes: " + ", ".join(sorted(missing)))
    unexpected = [p.name for p in (project / "art/mesh").glob("*")
                  if p.suffix.lower() in {".glb", ".gltf", ".dae", ".gr2"} and p.stem not in RACES and p.stem not in SKIN_TWINS]
    if unexpected:
        raise ValueError("Mesh filenames must use supported body prefixes: " + ", ".join(unexpected))
    if not found and any(p.suffix.lower() in {".png", ".tga"} for p in (project / "art/textures").glob("*")):
        raise ValueError("Textures are present without a custom mesh; add meshes before building")
    return found


def texture_folder(project: Path) -> Path:
    """The item's own art/textures, or the sibling project's that material.json "textures_from" names."""
    other = material_settings(project)["textures_from"]
    return project.parent / other / "art/textures" if other else project / "art/textures"


def texture_source(project: Path, body: str, kind: str) -> Path | None:
    folder = texture_folder(project)
    for stem in (body + "_" + kind, kind):
        matches = [p for p in folder.glob(stem + ".*") if p.suffix.lower() in {".png", ".tga"}]
        if len(matches) > 1:
            raise ValueError(f"Choose PNG or TGA for {stem}, not both")
        if matches:
            return matches[0]
    return None


def build_weapon_assets(project: Path, m: dict, src: Path, scratch: Path, source: Path) -> None:
    """A weapon's visual, material and textures. The GR2 keeps the vanilla weapon's dummies (Dummy_<model>, the
    Sheath and Attachment dummies the game hangs it by) and one or more rigid meshes with their LODs; the visual
    names the model's root dummy as its Template, as vanilla's WPN_HUM_Quarterstaff_A_0 does."""
    for kind in ("BM", "NM", "PM"):
        if texture_source(project, WEAPON_MESH, kind) is None:
            raise ValueError(f"The weapon needs {kind}.png/.tga")
    module = m["module"]
    relative = f"Public/{module}/Assets"
    assets = src / relative
    assets.mkdir(parents=True)
    visual_doc, visual_bank = save("VisualBank")
    material_doc, material_bank = save("MaterialBank")
    texture_doc, texture_bank = save("TextureBank")
    label = stats_id(m)
    gr2 = assets / (label + ".GR2")
    if source.suffix.lower() == ".gr2":
        gr2.write_bytes(source.read_bytes())
    else:
        divine("-a", "convert-model", "-s", source.resolve(), "-d", gr2.resolve(),
               "-i", source.suffix[1:].lower(), "-o", "gr2")
    if not gr2.is_file() or not gr2.stat().st_size:
        raise ValueError("GR2 conversion produced no mesh for the weapon")
    info = scratch / "WPN.gltf"
    divine("-a", "convert-model", "-s", gr2.resolve(), "-d", info.resolve(), "-i", "gr2", "-o", "gltf")
    gltf = json.loads(info.read_text(encoding="utf-8"))
    found_meshes = visual_meshes(gltf, gr2.stem, WEAPON_MESH)
    profile = gltf["scenes"][gltf.get("scene", 0)].get("extensions", {}).get("EXT_lslib_profile", {})
    model_name = profile.get("ModelName")
    if not model_name or not model_name.startswith("Dummy_"):
        raise ValueError("The weapon's model must be rooted on its Dummy_<name> node, as vanilla weapons are")
    bones = set(profile.get("BoneOrder", {}))
    missing = {"Dummy_Sheath", "Dummy_Attachment"} - bones
    if missing:
        raise ValueError("The weapon lacks the attach dummies the game hangs it by: " + ", ".join(sorted(missing)))
    if any(not (mesh.get("extensions", {}).get("EXT_lslib_profile", {}).get("Rigid")) for mesh in gltf["meshes"]):
        raise ValueError("Every weapon mesh must be Rigid (EXT_lslib_profile), as vanilla's are")
    bounds_min, bounds_max = found_meshes["bounds"]
    mat_id = asset_uuid(m, "material:" + WEAPON_MESH)
    v = node(visual_bank, "Resource")
    for field, value, kind in (("ID", asset_uuid(m, "visual:" + WEAPON_MESH), "FixedString"),
                                ("Name", label, "LSString"), ("SourceFile", relative + "/" + gr2.name, "LSString"),
                                ("Template", relative + "/" + gr2.stem + "." + model_name + ".0", "FixedString"),
                                ("Slot", "Unassigned", "FixedString"), ("MaterialType", 4, "uint8"),
                                ("SupportsVertexColorMask", "False", "bool"),
                                ("NeedsSkeletonRemap", "False", "bool"), ("SkeletonResource", "", "FixedString"),
                                ("BoundsMin", " ".join(map(str, bounds_min)), "fvec3"),
                                ("BoundsMax", " ".join(map(str, bounds_max)), "fvec3")):
        attr(v, field, value, kind)
    add_objects(v, found_meshes["objects"], mat_id, None, found_meshes["lods"])
    material = node(material_bank, "Resource")
    attr(material, "ID", mat_id)
    attr(material, "Name", label + "_Material", "LSString")
    attr(material, "MaterialType", 4, "uint8")
    attr(material, "SourceFile", WEAPON_SHADER, "LSString")
    for kind, fmt in FORMATS.items():
        texture = texture_source(project, WEAPON_MESH, kind)
        if texture is None:
            continue
        if kind == "MSK":
            raise ValueError("The weapon's shader has no dye mask; remove MSK.png")
        if kind == "NM" and material_settings(project)["normal_encoding"] == "bg3-ag":
            fmt = "BC3_UNORM"          # X in alpha, Y in green, as our clothes' maps (art/material.json)
        output = scratch / f"WPN_{kind}"
        output.mkdir()
        run([TEXCONV, "-nologo", "-y", "-f", fmt, "-o", output, texture.resolve()])
        converted = next(output.glob("*.[dD][dD][sS]"), None)
        if converted is None:
            raise ValueError(f"texconv produced no DDS for {texture}")
        dds = assets / f"{label}_{kind}.DDS"
        dds.write_bytes(converted.read_bytes())
        header = dds.read_bytes()[:128]
        if header[:4] != b"DDS ":
            raise ValueError(f"Invalid DDS: {dds}")
        height, width = struct.unpack_from("<II", header, 12)
        tex_id = asset_uuid(m, "texture:" + WEAPON_MESH + ":" + kind)
        entry = node(texture_bank, "Resource")
        for field, value, typ in (("ID", tex_id, "FixedString"), ("Name", dds.stem, "LSString"),
                                  ("SourceFile", relative + "/" + dds.name, "LSString"), ("Template", dds.stem, "FixedString"),
                                  ("SRGB", "True" if kind == "BM" else "False", "bool"),
                                  ("Streaming", "True", "bool"), ("Type", 1, "int32"),
                                  ("Width", width, "int32"), ("Height", height, "int32"), ("Depth", 1, "int32")):
            attr(entry, field, value, typ)
        add_texture_parameter(material, kind, tex_id, "Texture Map")
    for name, doc in (("Visuals", visual_doc), ("Materials", material_doc), ("Textures", texture_doc)):
        write(src / content_dir(module) / f"{name}.lsx", doc)


def build_assets(project: Path, m: dict, src: Path, scratch: Path, found: dict) -> None:
    if not found:
        return
    if is_weapon(m):
        return build_weapon_assets(project, m, src, scratch, found[WEAPON_MESH])
    authored = material_settings(project)
    for body in found:
        glass_suffix = for_body(authored, body)["glass_suffix"]      # the item's, or the body's own ("bodies")
        for kind in ("BM", "NM", "PM"):
            if texture_source(project, body, kind) is None:
                raise ValueError(f"{body} needs {kind}.png/.tga (or a shared {kind}.png/.tga)")
            if glass_suffix and texture_source(project, body, "Glass_" + kind) is None:
                raise ValueError(f"{body} has glass meshes ({glass_suffix}) and needs "
                                 f"Glass_{kind}.png/.tga (or a shared one)")
            if authored["layer_suffix"] and texture_source(project, body, authored["layer_suffix"][1:] + "_" + kind) is None:
                raise ValueError(f"{body} has a second garment ({authored['layer_suffix']}) and needs "
                                 f"{authored['layer_suffix'][1:]}_{kind}.png/.tga (or a shared one)")
    if not authored["glass_suffix"] and not any(own.get("glass_suffix") for own in authored["bodies"].values()):
        stray = [p.name for p in texture_folder(project).glob("*Glass_*") if p.suffix.lower() in {".png", ".tga"}]
        if stray:
            raise ValueError("Glass textures are present but material.json has no glass_suffix: " + ", ".join(stray))
    module = m["module"]
    relative = f"Public/{module}/Assets"
    assets = src / relative
    assets.mkdir(parents=True)
    visual_doc, visual_bank = save("VisualBank")
    material_doc, material_bank = save("MaterialBank")
    texture_doc, texture_bank = save("TextureBank")
    colliders = cloth_colliders(project)
    cloth_params = cloth_settings(project)
    authored_bodies = {p.stem for p in (project / "art/mesh").glob("*")}
    if set(colliders) - authored_bodies:
        raise ValueError("art/cloth_collider.json has spheres for bodies without a mesh: "
                         + ", ".join(sorted(set(colliders) - authored_bodies)))
    # a collection may build fewer bodies than the item has (build.only_bodies); their spheres stay out
    colliders = {body: spheres for body, spheres in colliders.items() if body in found}
    # a skin twin's own mesh moves on its base body, so it takes the base body's spheres unless it has its own
    colliders |= {twin: colliders[SKIN_TWINS[twin][0]] for twin in found
                  if twin in SKIN_TWINS and twin not in colliders and SKIN_TWINS[twin][0] in colliders}
    collider_bank = None
    # Bodies that read the same texture file share one DDS and one texture resource, named after the first
    # body to use it (RACES order), so a body refitted on one UV layout adds no texture weight to the pak and
    # the first body's names and IDs stay as a one-body build makes them (Derethee Body Type 3, 2026-11-20).
    shared_textures: dict[tuple[Path, str], str] = {}
    preset = dye_colors(authored)          # one dye preset for the item: every body's channels (material.json "bodies")
    if preset:
        region = ET.SubElement(material_doc, "region", id="MaterialPresetBank")
        preset_bank = ET.SubElement(region, "node", id="MaterialPresetBank")
        default_preset(preset_bank, m, {k: c for k, c in preset.items() if k not in authored["locked_colors"]})
    cloth_used: set[str] = set()          # art/cloth.json entries some body's cloth meshes took
    for body, source in found.items():
        own_settings = for_body(authored, body)
        label = f"{body}_ARM_{module}_Body"
        gr2 = assets / (label + ".GR2")
        if source.suffix.lower() == ".gr2":
            gr2.write_bytes(source.read_bytes())
        else:
            divine("-a", "convert-model", "-s", source.resolve(), "-d", gr2.resolve(),
                   "-i", source.suffix[1:].lower(), "-o", "gr2", "-e", "apply-basis-transforms")
        if not gr2.is_file() or not gr2.stat().st_size:
            raise ValueError(f"GR2 conversion produced no mesh for {body}")
        # Read back the GR2 through LSLib. Bank names come from the actual model,
        # rather than assuming that Blender object names survive conversion.
        info = scratch / (body + ".gltf")
        divine("-a", "convert-model", "-s", gr2.resolve(), "-d", info.resolve(), "-i", "gr2", "-o", "gltf")
        gltf = json.loads(info.read_text(encoding="utf-8"))
        found_meshes = visual_meshes(gltf, gr2.stem, body)
        if source.suffix.lower() != ".gr2":
            check_bound(gltf, info.parent, body)
        scene = gltf["scenes"][gltf.get("scene", 0)]
        model_name = scene.get("extensions", {}).get("EXT_lslib_profile", {}).get("ModelName")
        if not model_name:
            raise ValueError(f"{body}: LSLib did not report the model and mesh names")
        bounds_min, bounds_max = found_meshes["bounds"]
        masks = {vertex_color_mask(authored, p, body) for p in found_meshes["primitives"]}
        mat_id = asset_uuid(m, "material:" + body)
        v = node(visual_bank, "Resource")
        for field, value, kind in (("ID", asset_uuid(m, "visual:" + body), "FixedString"),
                                    ("Name", label, "LSString"), ("SourceFile", relative + "/" + gr2.name, "LSString"),
                                    ("Template", relative + "/" + gr2.stem + "." + model_name + ".0", "FixedString"),
                                    ("Slot", SLOTS[m["slot"]], "FixedString"), ("MaterialType", 0, "uint8"),
                                    ("SupportsVertexColorMask", masks.pop(), "bool"),
                                    ("NeedsSkeletonRemap", "False", "bool"), ("SkeletonResource", "", "FixedString"),
                                    ("BoundsMin", " ".join(map(str, bounds_min)), "fvec3"),
                                    ("BoundsMax", " ".join(map(str, bounds_max)), "fvec3")):
            attr(v, field, value, kind)
        if body in colliders:
            check_collider(body, colliders[body], found_meshes["objects"],
                           {n["name"] for n in gltf.get("nodes", []) if "name" in n})
            if collider_bank is None:
                region = ET.Element("region", id="ClothColliderBank")     # first, as in the vanilla banks
                visual_doc.insert(1, region)
                collider_bank = ET.SubElement(region, "node", id="ClothColliderBank")
            collider_id = asset_uuid(m, "cloth-collider:" + body)
            add_cloth_collider(collider_bank, collider_id, label + "_ClothCollider", colliders[body])
            attr(v, "ClothColliderResourceID", collider_id)
        glass = glass_objects(found_meshes, own_settings["glass_suffix"], body)
        glass_id = asset_uuid(m, "glass-material:" + body)
        two_sided = two_sided_objects(found_meshes, authored["two_sided_suffix"], body)
        two_sided_id = asset_uuid(m, "two-sided-material:" + body)
        skin = skin_objects(found_meshes, authored["skin_suffix"], body)
        layer = layer_objects(found_meshes, authored["layer_suffix"], body)
        layer_id = asset_uuid(m, "layer-material:" + body)
        own = ({object_id: glass_id for object_id in glass} | {object_id: two_sided_id for object_id in two_sided} | skin
               | {object_id: layer_id for object_id in layer})
        add_objects(v, found_meshes["objects"], mat_id, own, found_meshes["lods"],
                    {found_meshes["objects"][i][0] for i in found_meshes["proxies"].values()})
        cloth_used |= add_cloth(v, found_meshes["objects"], found_meshes["proxies"],
                                cloth_tables(gltf, info.parent, found_meshes, body), found_meshes["names"], cloth_params, body)
        for slot in own_settings["mask_slots"]:
            attr(node(v, "VertexColorMaskSlots"), "Object", slot)
        for twin in [t for t, base in skin_twins(project, found).items() if base == body]:
            visual_bank.find("children").append(
                skin_twin(v, asset_uuid(m, "visual:" + twin), f"{twin}_ARM_{module}_Body", skin, twin))
        def cloth_material(material_id: str, name: str) -> ET.Element:
            """A material on the item's shader with its dye colours (the item's own, and its second garment's)."""
            material = node(material_bank, "Resource")
            attr(material, "ID", material_id)
            attr(material, "Name", name, "LSString")
            attr(material, "MaterialType", 4, "uint8")
            attr(material, "SourceFile", shader_file(authored["shader"]), "LSString")
            for parameter, color in own_settings["colors"].items():
                param = node(material, "Vector3Parameters")
                attr(param, "ParameterName", parameter)
                attr(param, "Value", " ".join(map(str, color)), "fvec3")
                attr(param, "BaseValue", " ".join(map(str, color)), "fvec3")
                attr(param, "Enabled", "True", "bool")
                attr(param, "ExportAsPreset", str(parameter not in authored["locked_colors"]), "bool")
                attr(param, "IsColor", "True", "bool")
                attr(param, "GroupName", "02 Colour")
            for parameter, value in authored.get("scalars", {}).items():
                param = node(material, "ScalarParameters")
                attr(param, "ParameterName", parameter)
                attr(param, "Value", float(value), "float")
                attr(param, "BaseValue", float(value), "float")
                attr(param, "Enabled", "True", "bool")
                attr(param, "ExportAsPreset", "False", "bool")
                attr(param, "GroupName", "")
            return material
        material = cloth_material(mat_id, label + "_Material")
        def add_texture(target: ET.Element, prefix: str, kind: str, fmt: str) -> None:
            """One map of the main (""), glass ("Glass_") or second garment's ("Jacket_") set: its DDS and bank entry,
            and the material's parameter."""
            texture = texture_source(project, body, prefix + kind)
            if texture is None:
                return
            key = (texture.resolve(), prefix + kind)
            group = "Texture Map" if prefix == "Glass_" else "01 Texture Map"       # each shader's own group name
            if key in shared_textures:
                add_texture_parameter(target, kind, shared_textures[key], group)
                return
            if kind == "BM":
                if prefix == "Glass_":
                    check_tint(texture, scratch / f"{body}_Glass_BM_alpha")
                elif SHADERS[authored["shader"]]:
                    check_cutout(texture, scratch / f"{body}_{prefix}BM_alpha")
            output = scratch / f"{body}_{prefix}{kind}"
            output.mkdir()
            if kind == "NM" and authored["normal_encoding"] == "bg3-ag":
                fmt = "BC3_UNORM"
            run([TEXCONV, "-nologo", "-y", "-f", fmt, "-o", output, texture.resolve()])
            converted = next(output.glob("*.[dD][dD][sS]"), None)
            if converted is None:
                raise ValueError(f"texconv produced no DDS for {texture}")
            name = f"{body}_{prefix}{kind}.DDS"
            dds = assets / name
            dds.write_bytes(converted.read_bytes())
            header = dds.read_bytes()[:128]
            if header[:4] != b"DDS ":
                raise ValueError(f"Invalid DDS: {dds}")
            height, width = struct.unpack_from("<II", header, 12)
            tex_id = asset_uuid(m, "texture:" + body + ":" + prefix + kind)
            entry = node(texture_bank, "Resource")
            for field, value, typ in (("ID", tex_id, "FixedString"), ("Name", dds.stem, "LSString"),
                                      ("SourceFile", relative + "/" + name, "LSString"),
                                      ("Template", dds.stem, "FixedString"),
                                      ("SRGB", "True" if kind == "BM" else "False", "bool"),
                                      ("Streaming", "True", "bool"), ("Type", 1, "int32"),
                                      ("Width", width, "int32"), ("Height", height, "int32"), ("Depth", 1, "int32")):
                attr(entry, field, value, typ)
            shared_textures[key] = tex_id
            add_texture_parameter(target, kind, tex_id, group)
        for kind, fmt in FORMATS.items():
            add_texture(material, "", kind, fmt)
        if layer:                      # the second garment: the same shader and colours, its own maps
            layer_material = cloth_material(layer_id, label + authored["layer_suffix"] + "_Material")
            for kind, fmt in FORMATS.items():
                add_texture(layer_material, authored["layer_suffix"][1:] + "_", kind, fmt)
        if two_sided:                  # the item's material, parameters and maps alike, on the two-sided shader
            twin = copy.deepcopy(material)
            for a in twin.findall("attribute"):
                a.set("value", {"ID": two_sided_id, "Name": label + "_TwoSided_Material",
                                "SourceFile": shader_file("CHAR_BASE_AlphaTest_2S")}.get(a.get("id"), a.get("value")))
            material_bank.find("children").append(twin)
        if glass:
            glass_material = node(material_bank, "Resource")
            attr(glass_material, "ID", glass_id)
            attr(glass_material, "Name", label + "_Glass_Material", "LSString")
            attr(glass_material, "MaterialType", GLASS_MATERIAL_TYPE, "uint8")
            attr(glass_material, "SourceFile", GLASS_SHADER, "LSString")
            for parameter, value in (("GlassFresnel", 3.0), ("Reflectance", 0.5)):     # off, as on the vanilla monocle: the shader's own defaults
                param = node(glass_material, "ScalarParameters")
                attr(param, "ParameterName", parameter)
                attr(param, "Value", value, "float")
                attr(param, "BaseValue", value, "float")
                attr(param, "Enabled", "False", "bool")
                attr(param, "ExportAsPreset", "True", "bool")
                attr(param, "GroupName", "")
            for kind in ("NM", "BM", "PM"):
                add_texture(glass_material, "Glass_", kind, FORMATS[kind])
            param = node(glass_material, "Vector3Parameters")
            attr(param, "ParameterName", "ColorMultiplier")
            attr(param, "Value", "1 1 1", "fvec3")
            attr(param, "BaseValue", "1 1 1", "fvec3")
            attr(param, "Enabled", "False", "bool")
            attr(param, "ExportAsPreset", "True", "bool")
            attr(param, "IsColor", "True", "bool")
            attr(param, "GroupName", "")
    if set(cloth_params) - cloth_used:
        raise ValueError("art/cloth.json names meshes that are cloth on no body: "
                         + ", ".join(sorted(set(cloth_params) - cloth_used)))
    for name, doc in (("Visuals", visual_doc), ("Materials", material_doc), ("Textures", texture_doc)):
        write(src / content_dir(module) / f"{name}.lsx", doc)
