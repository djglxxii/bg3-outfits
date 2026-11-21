from __future__ import annotations

import json
import math
import struct
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from .model import RACES, SLOTS
from .tools import TEXCONV, divine, run
from .xmlio import save, node, attr, write
from .material import settings as material_settings, default_preset, SHADERS, shader_file

FORMATS = {"BM": "BC3_UNORM_SRGB", "NM": "BC5_UNORM", "PM": "BC1_UNORM", "MSK": "BC1_UNORM"}
PARAMETERS = {"BM": "basecolor", "NM": "normalmap", "PM": "physicalmap", "MSK": "MSKColor"}


def content_dir(module: str) -> str:
    # BG3 loads resource banks only from [PAK]_* folders below Content; loose
    # Content/*.lsf files are packed but never read, leaving the garment invisible.
    # A Toolkit folder (<Name>_<UUID>) keeps its banks in [PAK]_<Name>, as Toolkit-built mods do.
    from .model import FOLDER
    folder = FOLDER.fullmatch(module)
    return f"Public/{module}/Content/[PAK]_{folder['name'] if folder else module}"


def alpha_coverage(dds: bytes) -> dict:
    """Clear/solid fractions of an uncompressed R8G8B8A8 DDS, and the colour under clear texels."""
    if dds[:4] != b"DDS ":
        raise ValueError("Not a DDS file")
    height, width = struct.unpack_from("<II", dds, 12)
    offset = 148 if dds[84:88] == b"DX10" else 128
    pixels = dds[offset:offset + width * height * 4]
    if len(pixels) != width * height * 4:
        raise ValueError("DDS is not uncompressed 8-bit RGBA")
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
    scratch.mkdir()
    run([TEXCONV, "-nologo", "-y", "-m", "1", "-f", "R8G8B8A8_UNORM", "-o", scratch, texture.resolve()])
    converted = next(scratch.glob("*.[dD][dD][sS]"), None)
    if converted is None:
        raise ValueError(f"texconv produced no DDS for {texture}")
    coverage = alpha_coverage(converted.read_bytes())
    if coverage["clear"] < 0.001 or coverage["solid"] < 0.001:
        raise ValueError(f"{texture.name}: an alpha-tested shader needs both see-through (alpha < 0.5) "
                         f"and solid areas in the base colour alpha; found {coverage['clear']:.1%} see-through")
    if coverage["colour_under_clear"] < 4 / 255:
        raise ValueError(f"{texture.name}: colour under the see-through areas is black; fill it with the "
                         "neighbouring fibre colour or the edges turn dark at a distance")
    return coverage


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

    Returns {"objects": [(ObjectID, cloth), ...], "primitives": [...], "bounds": (min, max)}. ObjectIDs are
    `<GR2 stem>.<mesh>.<index>`, the index being the mesh's place in the GR2 (a vanilla-built multi-mesh
    visual, Tasha's Cauldron's Deathstalker, ends its IDs .0 to .9 in mesh order). A mesh is cloth when its
    per-mesh EXT_lslib_profile says Cloth (the Blender addon's ls_properties.cloth); it must carry COLOR_0,
    whose red is the paint (1 free, 0 pinned). Every mesh is one skinned primitive at LOD 0, and the meshes
    share the visual's one material."""
    mesh_list = gltf.get("meshes", [])
    if not mesh_list:
        raise ValueError(f"{body}: the GR2 has no mesh")
    if not gltf.get("skins"):
        raise ValueError(f"{body}: mesh has no skin; transfer weights from the matching vanilla body")
    objects, primitives, lo, hi = [], [], [math.inf] * 3, [-math.inf] * 3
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
        if profile.get("LOD", 0) or profile.get("LODDistance", 0):
            raise ValueError(f"{body}: {name} is a LOD mesh; export LOD 0 only, at distance 0")
        cloth = bool(profile.get("Cloth"))
        if cloth and "COLOR_0" not in attributes:
            raise ValueError(f"{body}: cloth mesh {name} has no COLOR_0; its red paints free (1) and pinned (0)")
        bounds = gltf["accessors"][attributes["POSITION"]]
        lo = [min(a, b) for a, b in zip(lo, bounds["min"])]
        hi = [max(a, b) for a, b in zip(hi, bounds["max"])]
        objects.append((f"{stem}.{name}.{index}", cloth))
        primitives.append(primitive)
    if all(cloth for _, cloth in objects):
        raise ValueError(f"{body}: every mesh is cloth; the garment itself must be a skinned, non-cloth mesh")
    return {"objects": objects, "primitives": primitives, "bounds": (lo, hi)}


def add_objects(visual: ET.Element, objects: list[tuple[str, bool]], material_id: str) -> None:
    """One Objects entry per mesh, all on the visual's material, then a ClothProxyMapping entry naming each
    cloth mesh by its own ObjectID, with no proxy mesh: the Deathstalker's form."""
    for object_id, _ in objects:
        obj = node(visual, "Objects")
        attr(obj, "ObjectID", object_id)
        attr(obj, "MaterialID", material_id)
        attr(obj, "LOD", 0, "uint8")
    for object_id, cloth in objects:
        if cloth:
            attr(node(node(visual, "ClothProxyMapping"), "Object"), "MapKey", object_id)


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
        if body not in RACES:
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


def add_texture_parameter(material: ET.Element, kind: str, texture_id: str) -> None:
    param = node(material, "Texture2DParameters")
    attr(param, "ParameterName", PARAMETERS[kind])
    attr(param, "ID", texture_id)
    attr(param, "Enabled", "True", "bool")
    attr(param, "ExportAsPreset", "True", "bool")
    attr(param, "GroupName", "01 Texture Map")


def asset_uuid(m: dict, key: str) -> str:
    return str(uuid.uuid5(uuid.UUID(m["uuid"]), key))


def meshes(project: Path, m: dict) -> dict[str, Path]:
    found = {}
    for body in RACES:
        matches = [p for p in (project / "art/mesh").glob(body + ".*")
                   if p.suffix.lower() in {".glb", ".gltf", ".dae", ".gr2"}]
        if len(matches) > 1:
            raise ValueError(f"Choose one source mesh format for {body}: {matches}")
        if matches:
            found[body] = matches[0]
    if found:
        missing = set(m["bodies"]) - set(found)
        if missing:
            raise ValueError("Missing required meshes: " + ", ".join(sorted(missing)))
    unexpected = [p.name for p in (project / "art/mesh").glob("*")
                  if p.suffix.lower() in {".glb", ".gltf", ".dae", ".gr2"} and p.stem not in RACES]
    if unexpected:
        raise ValueError("Mesh filenames must use supported body prefixes: " + ", ".join(unexpected))
    if not found and any(p.suffix.lower() in {".png", ".tga"} for p in (project / "art/textures").glob("*")):
        raise ValueError("Textures are present without a custom mesh; add meshes before building")
    return found


def texture_source(project: Path, body: str, kind: str) -> Path | None:
    folder = project / "art/textures"
    for stem in (body + "_" + kind, kind):
        matches = [p for p in folder.glob(stem + ".*") if p.suffix.lower() in {".png", ".tga"}]
        if len(matches) > 1:
            raise ValueError(f"Choose PNG or TGA for {stem}, not both")
        if matches:
            return matches[0]
    return None


def build_assets(project: Path, m: dict, src: Path, scratch: Path, found: dict) -> None:
    if not found:
        return
    for body in found:
        for kind in ("BM", "NM", "PM"):
            if texture_source(project, body, kind) is None:
                raise ValueError(f"{body} needs {kind}.png/.tga (or a shared {kind}.png/.tga)")
    module = m["module"]
    relative = f"Public/{module}/Assets"
    assets = src / relative
    assets.mkdir(parents=True)
    visual_doc, visual_bank = save("VisualBank")
    material_doc, material_bank = save("MaterialBank")
    texture_doc, texture_bank = save("TextureBank")
    authored = material_settings(project)
    colliders = cloth_colliders(project)
    if set(colliders) - set(found):
        raise ValueError("art/cloth_collider.json has spheres for bodies without a mesh: "
                         + ", ".join(sorted(set(colliders) - set(found))))
    collider_bank = None
    # Bodies that read the same texture file share one DDS and one texture resource, named after the first
    # body to use it (RACES order), so a body refitted on one UV layout adds no texture weight to the pak and
    # the first body's names and IDs stay as a one-body build makes them (Derethee Body Type 2, 2026-11-20).
    shared_textures: dict[tuple[Path, str], str] = {}
    if authored["colors"]:
        region = ET.SubElement(material_doc, "region", id="MaterialPresetBank")
        preset_bank = ET.SubElement(region, "node", id="MaterialPresetBank")
        default_preset(preset_bank, m, authored["colors"])
    for body, source in found.items():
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
        add_objects(v, found_meshes["objects"], mat_id)
        for slot in authored["mask_slots"]:
            attr(node(v, "VertexColorMaskSlots"), "Object", slot)
        material = node(material_bank, "Resource")
        attr(material, "ID", mat_id)
        attr(material, "Name", label + "_Material", "LSString")
        attr(material, "MaterialType", 4, "uint8")
        attr(material, "SourceFile", shader_file(authored["shader"]), "LSString")
        for parameter, color in authored["colors"].items():
            param = node(material, "Vector3Parameters")
            attr(param, "ParameterName", parameter)
            attr(param, "Value", " ".join(map(str, color)), "fvec3")
            attr(param, "BaseValue", " ".join(map(str, color)), "fvec3")
            attr(param, "Enabled", "True", "bool")
            attr(param, "ExportAsPreset", "True", "bool")
            attr(param, "IsColor", "True", "bool")
            attr(param, "GroupName", "02 Colour")
        for kind, fmt in FORMATS.items():
            texture = texture_source(project, body, kind)
            if texture is None:
                continue
            key = (texture.resolve(), kind)
            if key in shared_textures:
                add_texture_parameter(material, kind, shared_textures[key])
                continue
            if kind == "BM" and SHADERS[authored["shader"]]:
                check_cutout(texture, scratch / f"{body}_BM_alpha")
            output = scratch / f"{body}_{kind}"
            output.mkdir()
            if kind == "NM" and authored["normal_encoding"] == "bg3-ag":
                fmt = "BC3_UNORM"
            run([TEXCONV, "-nologo", "-y", "-f", fmt, "-o", output, texture.resolve()])
            converted = next(output.glob("*.[dD][dD][sS]"), None)
            if converted is None:
                raise ValueError(f"texconv produced no DDS for {texture}")
            name = body + "_" + kind + ".DDS"
            dds = assets / name
            dds.write_bytes(converted.read_bytes())
            header = dds.read_bytes()[:128]
            if header[:4] != b"DDS ":
                raise ValueError(f"Invalid DDS: {dds}")
            height, width = struct.unpack_from("<II", header, 12)
            tex_id = asset_uuid(m, "texture:" + body + ":" + kind)
            entry = node(texture_bank, "Resource")
            for field, value, typ in (("ID", tex_id, "FixedString"), ("Name", dds.stem, "LSString"),
                                      ("SourceFile", relative + "/" + name, "LSString"),
                                      ("Template", dds.stem, "FixedString"),
                                      ("SRGB", "True" if kind == "BM" else "False", "bool"),
                                      ("Streaming", "True", "bool"), ("Type", 1, "int32"),
                                      ("Width", width, "int32"), ("Height", height, "int32"), ("Depth", 1, "int32")):
                attr(entry, field, value, typ)
            shared_textures[key] = tex_id
            add_texture_parameter(material, kind, tex_id)
    for name, doc in (("Visuals", visual_doc), ("Materials", material_doc), ("Textures", texture_doc)):
        write(src / content_dir(module) / f"{name}.lsx", doc)
