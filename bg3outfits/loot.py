"""Tutorial-chest delivery and reusable outfit containers."""
from pathlib import Path
import json
import re
import uuid

from .model import SYMBOL, stats_prefix, stats_id
from .xmlio import save, node, attr, translated

# Verified local Shared root: LOOT_GEN_Backpack_D_Posed_A -> movable/pickable container.
BACKPACK_PARENT = "0238abf9-d0c5-44c8-87fa-7a72f0826065"
BACKPACK_ICON = "Item_LOOT_GEN_Backpack_C_Posed_A"
COLOUR = re.compile(r"#[0-9A-Fa-f]{6}\Z")
HANDLE = re.compile(r"h[0-9a-f]{8}g[0-9a-f]{4}g[0-9a-f]{4}g[0-9a-f]{4}g[0-9a-f]{12}\Z")


def settings(project: Path) -> dict:
    path = project / "loot.json"
    if not path.is_file():
        return {"delivery": "direct", "dependencies": []}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or set(data) - {"delivery", "name", "description", "template_uuid",
                                                "display_handle", "description_handle", "items", "dependencies",
                                                "icon_frame"}:
        raise ValueError("Unknown loot.json fields")
    if data.get("delivery") not in {"direct", "none", "container"}:
        raise ValueError("loot delivery must be direct, none or container")
    if "icon_frame" in data and (data["delivery"] != "container" or not isinstance(data["icon_frame"], str)
                                 or not COLOUR.fullmatch(data["icon_frame"])):
        raise ValueError("loot icon_frame is a container's #RRGGBB colour")
    data.setdefault("dependencies", [])
    if not isinstance(data["dependencies"], list):
        raise ValueError("loot dependencies must be a list")
    for dep in data["dependencies"]:
        if not isinstance(dep, dict) or set(dep) != {"Folder", "Name", "UUID", "Version64"}:
            raise ValueError("Each loot dependency needs Folder, Name, UUID and Version64")
        if not isinstance(dep["Folder"], str) or not SYMBOL.fullmatch(dep["Folder"]):
            raise ValueError("Invalid loot dependency folder")
        if not isinstance(dep["Name"], str) or not dep["Name"].strip():
            raise ValueError("Invalid loot dependency name")
        dep["UUID"] = str(uuid.UUID(dep["UUID"]))
        if not str(dep["Version64"]).isdigit() or not 0 <= int(dep["Version64"]) < 2**63:
            raise ValueError("Invalid loot dependency Version64")
    if data["delivery"] == "container":
        for field in ("name", "description"):
            if not isinstance(data.get(field), str) or not data[field].strip():
                raise ValueError(f"loot container needs {field}")
        for field in ("display_handle", "description_handle"):
            if not isinstance(data.get(field), str) or not HANDLE.fullmatch(data[field]):
                raise ValueError(f"Invalid container {field}")
        data["template_uuid"] = str(uuid.UUID(data["template_uuid"]))
        if not isinstance(data.get("items"), list) or not data["items"] or any(
                not isinstance(i, str) or not SYMBOL.fullmatch(i) for i in data["items"]):
            raise ValueError("Container items must be stats entry names")
        if len(set(data["items"])) != len(data["items"]):
            raise ValueError("Duplicate container items")
    return data


def bag_entry(m: dict) -> str:
    return "OBJ_" + stats_prefix(m["module"]) + "_CampwearBag"


def bag_table(m: dict) -> str:
    return "TT_" + stats_prefix(m["module"]) + "_CampwearBag"


def container_template(m: dict, loot: dict, icon: str | None = None):
    """The container's root template; `icon` names its custom icon (art/container-icon), else the backpack's."""
    document, root = save("Templates")
    item = node(root, "GameObjects")
    for field, value in (("MapKey", loot["template_uuid"]), ("Name", bag_entry(m)),
                         ("Type", "item"), ("Stats", bag_entry(m)),
                         ("ParentTemplateId", BACKPACK_PARENT), ("Icon", icon or BACKPACK_ICON)):
        attr(item, field, value, "LSString" if field == "Name" else "FixedString")
    translated(item, "DisplayName", loot["display_handle"])
    translated(item, "Description", loot["description_handle"])
    attr(item, "CanBePickedUp", "True", "bool")
    inventory = node(item, "InventoryList")
    attr(node(inventory, "InventoryItem"), "Object", bag_table(m))
    return document


def container_stats(m: dict, loot: dict) -> str:
    """The container's stats. It has no rarity, as vanilla's bags: the game frames an Uncommon slot in green (the
    user, 2026-11-25: no green outlines). `icon_frame` draws a frame of its own into the icon (icons.py)."""
    return (f'new entry "{bag_entry(m)}"\ntype "Object"\nusing "OBJ_Backpack"\n'
            f'data "RootTemplate" "{loot["template_uuid"]}"\n'
            'data "ValueOverride" "1"\ndata "Weight" "0.1"\n')


def treasure_tables(m: dict, loot: dict) -> str:
    if loot["delivery"] == "none":
        return "\n"
    entry = bag_entry(m) if loot["delivery"] == "container" else stats_id(m)
    text = (f'new treasuretable "{m["treasure_table"]}"\nCanMerge 1\nnew subtable "1,1"\n'
            f'object category "I_{entry}",1,0,0,0,0,0,0,0\n')
    if loot["delivery"] == "container":
        text += "\n" + bag_contents(m, loot)
    return text


def bag_contents(m: dict, loot: dict) -> str:
    """A container's own table: one guaranteed draw per listed item."""
    text = f'new treasuretable "{bag_table(m)}"\n'
    for item in loot["items"]:
        # Separate guaranteed draws: one of EACH piece, not a random choice.
        text += f'new subtable "1,1"\nobject category "I_{item}",1,0,0,0,0,0,0,0\n'
    return text
