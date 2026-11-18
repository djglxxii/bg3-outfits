from __future__ import annotations

import json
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
    return f"Public/{module}/Content/[PAK]_{module}"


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
        mesh_list = gltf.get("meshes", [])
        if len(mesh_list) != 1:
            raise ValueError(f"{body}: export one skinned mesh with one material and no LOD meshes")
        mesh = mesh_list[0]
        if len(mesh.get("primitives", [])) != 1:
            raise ValueError(f"{body}: multiple primitives/materials are unsupported")
        primitive = mesh["primitives"][0]
        if not {"JOINTS_0", "WEIGHTS_0"}.issubset(primitive.get("attributes", {})) or not gltf.get("skins"):
            raise ValueError(f"{body}: mesh has no skin; transfer weights from the matching vanilla body")
        scene = gltf["scenes"][gltf.get("scene", 0)]
        model_name = scene.get("extensions", {}).get("EXT_lslib_profile", {}).get("ModelName")
        if not model_name or not mesh.get("name"):
            raise ValueError(f"{body}: LSLib did not report the model and mesh names")
        bounds = gltf["accessors"][primitive["attributes"]["POSITION"]]
        mat_id = asset_uuid(m, "material:" + body)
        v = node(visual_bank, "Resource")
        for field, value, kind in (("ID", asset_uuid(m, "visual:" + body), "FixedString"),
                                    ("Name", label, "LSString"), ("SourceFile", relative + "/" + gr2.name, "LSString"),
                                    ("Template", relative + "/" + gr2.stem + "." + model_name + ".0", "FixedString"),
                                    ("Slot", SLOTS[m["slot"]], "FixedString"), ("MaterialType", 0, "uint8"),
                                    ("SupportsVertexColorMask", vertex_color_mask(authored, primitive, body), "bool"),
                                    ("NeedsSkeletonRemap", "False", "bool"), ("SkeletonResource", "", "FixedString"),
                                    ("BoundsMin", " ".join(map(str, bounds["min"])), "fvec3"),
                                    ("BoundsMax", " ".join(map(str, bounds["max"])), "fvec3")):
            attr(v, field, value, kind)
        obj = node(v, "Objects")
        attr(obj, "ObjectID", gr2.stem + "." + mesh["name"] + ".0")
        attr(obj, "MaterialID", mat_id)
        attr(obj, "LOD", 0, "uint8")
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
            param = node(material, "Texture2DParameters")
            attr(param, "ParameterName", PARAMETERS[kind])
            attr(param, "ID", tex_id)
            attr(param, "Enabled", "True", "bool")
            attr(param, "ExportAsPreset", "True", "bool")
            attr(param, "GroupName", "01 Texture Map")
    for name, doc in (("Visuals", visual_doc), ("Materials", material_doc), ("Textures", texture_doc)):
        write(src / content_dir(module) / f"{name}.lsx", doc)
