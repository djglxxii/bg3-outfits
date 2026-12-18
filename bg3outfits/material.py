"""Authored dye defaults and body-hiding tags, shared by banks and templates."""
import json
import math
import re
import uuid
from pathlib import Path
from .xmlio import node, attr

COLOR_PARAMETERS = {"Cloth_Primary", "Cloth_Secondary", "Cloth_Tertiary", "Accent_Color",
                    "Leather_Primary", "Leather_Secondary", "Leather_Tertiary", "Metal_Primary",
                    "Metal_Secondary", "Metal_Tertiary", "Custom_1", "Custom_2"}
# Exact spellings read from the local HUM_F VisualBank, not editor display labels.
MASK_SLOTS = {"Torso", "Shoulders", "upperarm", "Thighs", "knees", "shins", "feet", "Pants",
              "Underwear_Bra", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts",
              "ModestyLeaf", "Nipple Covers", "decolletage_01", "decolletage_02", "hands",
              "Sleeves", "lowerarm", "wrists"}
# Vanilla character shaders that bind basecolor/normalmap/physicalmap/MSKColor, read from
# Shared Materials.pak. The value says whether the shader discards pixels by basecolor alpha
# (IsDiscardingPixels). AlphaTest_2S differs from AlphaTest only by RasterizerStateID 0. AlphaTest_2S_Dither binds the
# same four maps and adds DitherOffset (left at the shader's default); vanilla wears it on HUM_F_CLT_Shirt_F, Shirt_H
# and Apron_A. Untested in game from this builder (Mulhorandi Priestess skirt test, 2026-11-30).
SHADERS = {"CHAR_BASE": False, "CHAR_BASE_AlphaTest": True, "CHAR_BASE_AlphaTest_2S": True,
           "CHAR_BASE_AlphaTest_2S_Dither": True}
# The tinted glass of the vanilla monocles (HUM_M_CLT_Headwear_Monocle_Glass, GTY_F_CLT_Headwear_Monocle_A_Glass): a
# see-through lens is its own mesh on its own material, with alpha in the base colour and no dye channel.
GLASS_SHADER = "Public/Shared/Assets/Materials/Base/Base_Glass_Simple.lsf"
GLASS_MATERIAL_TYPE = 27
# The vanilla material a naked body is drawn on, by body (HUM_F_NKD_Body_A's and TIF_F_NKD_Body_A's, read from the
# Shared [PAK]_Female_Body banks: CHAR_Skin_Body, each with its own virtual texture). A bare-skin mesh of an item (a
# reshaped leg under a shoe) uses it, so it takes the character's own skin. TIF_F is a skin twin (model.SKIN_TWINS).
# HUM_FS's and TIF_FS's from the Shared [PAK]_FemaleStrong_Body banks (HUM_FS_NKD_Body_A and TIF_FS_NKD_Body_A visuals,
# 2026-12-03); TIF_FS is Body Type 3's skin twin. Karlach has her own body material (TIF_FS_NKD_Body_Karlach_A, c15ed493)
# but no entry of her own: she reaches TIF_FS's through DefaultParent.
SKIN_MATERIALS = {"HUM_F": "5e46e917-0c94-44ae-a41e-96428aa5ea32", "TIF_F": "b3b205a0-3570-c06c-65a9-df9b95afc435",
                  "HUM_FS": "9106a412-4963-2147-914b-838fd337cf43", "TIF_FS": "6d46fd76-b821-9d89-78e5-52674d7a0416"}


def settings(project: Path) -> dict:
    path = project / "art/material.json"
    if not path.is_file():
        return {"normal_encoding": "rg", "colors": {}, "mask_slots": [], "shader": "CHAR_BASE",
                "vertex_color_mask": False, "glass_suffix": None, "skin_suffix": None, "two_sided_suffix": None,
                "layer_suffix": None, "locked_colors": [], "bodies": {}, "textures_from": None, "scalars": {}}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if set(data) - {"normal_encoding", "colors", "mask_slots", "shader", "vertex_color_mask", "glass_suffix",
                  "skin_suffix", "two_sided_suffix", "layer_suffix", "locked_colors", "bodies", "textures_from",
                  "scalars"}:
        raise ValueError("Unknown art/material.json fields")
    # True: the mesh carries COLOR_0 hide codes that other items' mask slots act on, as vanilla
    # trousers paint G = 20 under the boot line for footwear's Pants slot.
    # "scalars": {"Dirt_AO_Sharpness": 0}: the shader's float parameters, set on the item's cloth material. 0 there keeps
    # dirt off the cloth: Karlach's character visual sets Dirt 0.05 on everything she wears, and at the shader's 4 it
    # drew magenta-tested dirt bands round the Y2K jeans above the knees (2026-12-15, live test in game).
    data.setdefault("scalars", {})
    if not isinstance(data["scalars"], dict) or any(not isinstance(k, str) or isinstance(v, bool) or not isinstance(v, (int, float))
                                                     for k, v in data["scalars"].items()):
        raise ValueError('scalars must be {"<parameter>": <number>}')
    data.setdefault("vertex_color_mask", False)
    if type(data["vertex_color_mask"]) is not bool:
        raise ValueError("vertex_color_mask must be true or false")
    # "glass_suffix": "_Lens": the meshes whose names end in it are glass, on their own Glass_BM/NM/PM textures.
    # "skin_suffix": "_Skin": the meshes whose names end in it are bare skin, on the body's own material.
    # "two_sided_suffix": "_Skirt": the meshes whose names end in it draw both sides: the item's own material on
    # CHAR_BASE_AlphaTest_2S: a single cloth layer whose inside can show. Not a mesh with its own lining a few mm inside:
    # that draws outward too and fights the layer (the Sock Hop skirt and petticoat, test dress E, 2026-11-27).
    # "layer_suffix": "_Jacket": the meshes whose names end in it are a second garment of the same item, on a second
    # material: the item's shader and dye colours, its own maps (Jacket_BM/NM/PM/MSK: the suffix without its underscore,
    # then "_"). So two garments keep an atlas each in one item (Hello Owlie's top with its jacket, 2026-11-30).
    for field, example in (("glass_suffix", "_Lens"), ("skin_suffix", "_Skin"), ("two_sided_suffix", "_Skirt"),
                           ("layer_suffix", "_Jacket")):
        data.setdefault(field, None)
        if data[field] is not None and (
                not isinstance(data[field], str) or not re.fullmatch(r"_[A-Za-z0-9]+", data[field])):
            raise ValueError(f"{field} must be an underscore and letters or digits, like {example}")
    suffixes = [data[f] for f in ("glass_suffix", "skin_suffix", "two_sided_suffix", "layer_suffix") if data[f]]
    if len(set(suffixes)) != len(suffixes):
        raise ValueError("glass_suffix, skin_suffix, two_sided_suffix and layer_suffix must differ")
    if data["layer_suffix"] == "_Glass":
        raise ValueError("layer_suffix cannot be _Glass: Glass_ names the glass maps")
    # "textures_from": "tangerine-tide-clothes": the item reads its maps from that sibling project's art/textures and keeps
    # none of its own: an item split from another, on the same UV layout (the Tangerine Tide Tee and Skirt, 2026-12-14).
    # In a bundle the two then share one DDS set (bundle.share_textures).
    data.setdefault("textures_from", None)
    if data["textures_from"] is not None:
        if not isinstance(data["textures_from"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", data["textures_from"]):
            raise ValueError("textures_from must name a sibling project folder, like tangerine-tide-clothes")
        if data["textures_from"] == project.name:
            raise ValueError("textures_from names the item itself")
        if not (project.parent / data["textures_from"] / "art/textures").is_dir():
            raise ValueError(f"textures_from: no projects/{data['textures_from']}/art/textures")
        own = [q.name for q in (project / "art/textures").glob("*") if q.suffix.lower() in {".png", ".tga"}]
        if own:
            raise ValueError("textures_from is set but the item has its own textures too: " + ", ".join(sorted(own)))
    data.setdefault("shader", "CHAR_BASE")
    if data["shader"] not in SHADERS:
        raise ValueError("shader must be one of: " + ", ".join(SHADERS))
    if data["two_sided_suffix"] and data["shader"] != "CHAR_BASE_AlphaTest":
        raise ValueError("two_sided_suffix needs shader CHAR_BASE_AlphaTest: its meshes take that material on its two-sided "
                         "shader, CHAR_BASE_AlphaTest_2S, which discards the same pixels")
    data.setdefault("normal_encoding", "rg")
    data.setdefault("colors", {})
    data.setdefault("mask_slots", [])
    if data["normal_encoding"] not in {"rg", "bg3-ag"}:
        raise ValueError("normal_encoding must be rg (BC5) or bg3-ag (BC3, X in alpha and Y in green)")
    check_colors(data["colors"], "")
    check_mask_slots(data["mask_slots"], "")
    # "bodies": {"HUM_M": {"mask_slots": [...], "colors": {...}, "glass_suffix": "_Lens"}}: what one body's visual does
    # differently, when an item
    # carries two garments cut for different bodies (the Harlequin Costume: Body Type 1's bodysuit, Body Type 2's suit,
    # 2026-12-10). A field set here replaces the item's own for that body's visual and material; the rest are shared.
    # The item has one dye preset, so a channel two bodies both set must have one default colour.
    data.setdefault("bodies", {})
    if not isinstance(data["bodies"], dict):
        raise ValueError('bodies must be {"<body>": {"mask_slots": [...], "colors": {...}}}')
    from .model import RACES, SKIN_TWINS
    for body, own in data["bodies"].items():
        if body not in RACES and body not in SKIN_TWINS:
            raise ValueError(f"bodies: {body} is not a supported body prefix")
        if not isinstance(own, dict) or not own or set(own) - set(PER_BODY):
            raise ValueError(f"bodies {body}: may set only " + ", ".join(PER_BODY))
        if "colors" in own:
            check_colors(own["colors"], f"bodies {body}: ")
        if "mask_slots" in own:
            check_mask_slots(own["mask_slots"], f"bodies {body}: ")
        if "glass_suffix" in own:
            glass = own["glass_suffix"]
            if glass is not None and (not isinstance(glass, str) or not re.fullmatch(r"_[A-Za-z0-9]+", glass)):
                raise ValueError(f"bodies {body}: glass_suffix must be an underscore and letters or digits, like _Lens")
            if glass is not None and glass in [data[f] for f in ("skin_suffix", "two_sided_suffix", "layer_suffix")]:
                raise ValueError(f"bodies {body}: glass_suffix must differ from the item's other suffixes")
    every = dye_colors(data)
    # Colours a dye must not change (a full-colour print on a channel whose colour is white): ExportAsPreset is off on
    # them and they stay out of the default preset. Unproven in game when added (Pop Princess 1.0.0.11, 2026-12-03).
    data.setdefault("locked_colors", [])
    if not isinstance(data["locked_colors"], list) or any(c not in every for c in data["locked_colors"]):
        raise ValueError("locked_colors must list parameters that colors sets")
    return data


# The fields art/material.json's "bodies" may set for one body. "glass_suffix" there gives only that body's visual a
# glass lens (the Harlequin Finery: Body Type 2's monocle beside Body Type 1's glove, 2026-12-10); a body without one,
# here or at the item's level, needs no glass mesh and no Glass_ maps.
PER_BODY = ("colors", "mask_slots", "glass_suffix")


def check_colors(colors, where: str) -> None:
    if not isinstance(colors, dict) or set(colors) - COLOR_PARAMETERS:
        raise ValueError(f"{where}Unsupported material colour parameter")
    for name, color in colors.items():
        if not isinstance(color, list) or len(color) != 3 or any(
                type(c) not in (int, float) or not math.isfinite(c) or c < 0 or c > 1 for c in color):
            raise ValueError(f"{where}{name} must be three linear colour values between 0 and 1")


def check_mask_slots(slots, where: str) -> None:
    if not isinstance(slots, list) or any(not isinstance(s, str) or s not in MASK_SLOTS for s in slots):
        raise ValueError(f"{where}Unsupported vertex colour mask slot")


def for_body(data: dict, body: str) -> dict:
    """The settings one body's visual and material use: the item's own, with that body's "bodies" entry over them. A skin
    twin (TIF_F) without an entry of its own takes its base body's."""
    from .model import SKIN_TWINS
    own = data.get("bodies", {}).get(body)
    if own is None and body in SKIN_TWINS:
        own = data.get("bodies", {}).get(SKIN_TWINS[body][0])
    return {**data, **(own or {})}


def dye_colors(data: dict) -> dict:
    """Every dye channel the item's materials set, with its default: the item's one dye preset. Refuses a channel that two
    bodies give different defaults, since the preset can hold only one."""
    out = dict(data["colors"])
    where = dict.fromkeys(out, "the item")
    for body, own in data.get("bodies", {}).items():
        for name, color in own.get("colors", {}).items():
            if name in out and list(out[name]) != list(color):
                raise ValueError(f"{name} has two default colours, {out[name]} ({where[name]}) and {color} ({body}); "
                                 "the item has one dye preset, so give the channel one default or use another channel")
            out.setdefault(name, color)
            where.setdefault(name, body)
    return out


def shader_file(shader: str) -> str:
    return f"Public/Shared/Assets/Materials/Characters/{shader}.lsf"


def preset_uuid(m: dict) -> str:
    return str(uuid.uuid5(uuid.UUID(m["uuid"]), "dye-default-preset"))


def default_preset(bank, m: dict, colors: dict):
    resource = node(bank, "Resource")
    attr(resource, "ID", preset_uuid(m))
    attr(resource, "Name", m["module"] + "_DefaultColors", "LSString")
    presets = node(resource, "Presets")
    attr(presets, "MaterialResource", "")
    for name, color in colors.items():
        p = node(presets, "Vector3Parameters")
        attr(p, "Parameter", name)
        attr(p, "Color", "True", "bool")
        attr(p, "Custom", "False", "bool")
        attr(p, "Enabled", "True", "bool")
        attr(p, "Value", " ".join(map(str, color)), "fvec3")


def assign_preset(equipment, m: dict):
    visual_set = node(equipment, "VisualSet")
    attr(visual_set, "BodySetVisual", "")
    attr(visual_set, "ShowEquipmentVisuals", "True", "bool")
    overrides = node(visual_set, "MaterialOverrides")
    attr(overrides, "MaterialResource", "")
    obj = node(node(overrides, "MaterialPresets"), "Object", key="MapKey")
    attr(obj, "MapKey", "02 Colour")
    attr(obj, "GroupName", "02 Colour")
    attr(obj, "ForcePresetValues", "False", "bool")
    attr(obj, "MaterialPresetResource", preset_uuid(m))
