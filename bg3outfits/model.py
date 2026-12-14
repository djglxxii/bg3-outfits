from __future__ import annotations

import json
import math
import re
import uuid
from pathlib import Path

from .tools import ROOT

# Facts checked against Shared.pak Stats/Generated/Data/Armor.txt and RootTemplates.
PRESETS = {
    "camp": ("ARM_Camp_Body", "f369f4fa-2da7-4693-a147-16cfaf02bca5", "body", 1),
    "camp-boots": ("ARM_Camp_Shoes", "6bb7a595-7646-48a9-9c44-d39f16c1c5cb", "boots", 1),
    "leather": ("ARM_Leather_Body", "02ae5d88-8044-43df-8363-02a2900776db", "body", 4.5),
    "chainmail": ("ARM_ChainMail_Body", "b973e3cb-c18d-4514-ba01-ebcabbf26968", "body", 18),
    "plate": ("ARM_Plate_Body", "95b4e2c4-759a-4d33-a2d1-4e0ee6ed4f29", "body", 20),
    "robe": ("ARM_Robe_Body", "168b9099-19f5-44e4-b55c-e64ceb60b71f", "body", 1.8),
    "gloves": ("ARM_Gloves_Leather", "8e34fd76-8b6d-48a5-89e3-942289bec31e", "gloves", 0.5),
    "head": ("ARM_Helmet_Leather", "c58a1f91-ec1b-49c8-96ab-d94d4be4b584", "head", 0.5),
    "cloak": ("ARM_Cloak", "a1978b4d-3d93-49ec-9a8b-d19171ed35d5", "cloak", 0.5),
    # The Underwear slot, for accessories worn with camp clothes (a headband, jewellery). ARM_Underwear's root
    # template, Underwear_Humans_A, is in SharedDev; its stats parent _Underwear sets Slot Underwear, Weight 0.1.
    "underwear": ("ARM_Underwear", "d40b567d-6b66-447e-8923-2bbd0d7aea00", "underwear", 0.1),
    # A weapon: its stats copy a vanilla weapon's whole (WPN_Quarterstaff: 1d6/1d8 versatile, Topple) and its template
    # takes Larian's WPN_HUM_Quarterstaff_A_0 as parent (physics, equipment type, sounds); only the look is ours, one
    # rigid mesh on the vanilla weapon's attach dummies (art/mesh/WPN.*). Read from Shared 2026-12-14 (bg3-data).
    "quarterstaff": ("WPN_Quarterstaff", "96e2abaf-78ff-4dcb-a6a3-a5f0c348bd9f", "weapon", 1.8),
}
WEAPON_KINDS = frozenset({"quarterstaff"})


def is_weapon(m: dict) -> bool:
    return m.get("kind") in WEAPON_KINDS


def stats_id(m: dict) -> str:
    """The item's stats entry and template name: WPN_<Module> for a weapon, ARM_<Module> for everything worn."""
    return ("WPN_" if is_weapon(m) else "ARM_") + m["module"]


def stats_file(m: dict) -> str:
    return "Weapon.txt" if is_weapon(m) else "Armor.txt"

# EquipmentRace Guid values from Mods/Shared[Dev]/EquipmentSettings/EquipmentRaces.lsx.
RACES = {
    "HUM_F": "71180b76-5752-4a97-b71f-911a69197f58",
    "HUM_M": "7d73f501-f65e-46af-a13b-2cacf3985d05",
    "HUM_FS": "47c0315c-7dc6-4862-b39b-8bf3a10f8b54",
    "HUM_MS": "e39505f7-f576-4e70-a99e-8e29cd381a11",
    "GTY_F": "06aaae02-bb9e-4fa3-ac00-b08e13a5b0fa",
    "GTY_M": "f07faafa-0c6f-4f79-a049-70e96b23d51b",
    "DWR_F": "b4a34ce7-41be-44d9-8486-938fe1472149",
    "DWR_M": "abf674d2-2ea4-4a74-ade0-125429f69f83",
    "HFL_F": "8f00cf38-4588-433a-8175-8acdbbf33f33",
    "HFL_M": "a933e2a8-aee1-4ecb-80d2-8f47b706f024",
    "GNO_F": "c491d027-4332-4fda-948f-4a3df6772baa",
    "GNO_M": "5640e766-aa53-428d-815b-6a0b4ef95aca",
    "DGB_F": "6d38f246-15cb-48b5-9b85-378016a7a78e",
    "DGB_M": "9a8bbeba-850c-402f-bac5-ff15696e6497",
    # Half-Orc Female, in SharedDev's EquipmentRacesDev.lsx (DefaultParent Human Strong Female). Her skeleton is
    # Human Strong Female's and her body is that body reshaped (projects/dorothy/review/halforc/look.png).
    "HRC_F": "eb81b1de-985e-4e3a-8573-5717dc1fa15c",
}
# Equipment races with no body of their own: they wear a human body's meshes through DefaultParent
# (EquipmentRaces.lsx), so a fit for that body is theirs too. The camp parents don't list them, and they reach the
# fitted visual through DefaultParent. The underwear parent, Underwear_Humans_A, lists the tieflings with their own
# vanilla underwear, so the builder must give them the fitted visual by name (Aerobics 1.0.0.20: tieflings drew the
# vanilla underwear instead of the bands). Githyanki, dragonborn and half-orcs also fall back to a human body, but
# have bodies of their own, so they are left out.
SAME_BODY = {
    "cf421f4e-107b-4ae6-86aa-090419c624a5": "HUM_F",   # Tiefling Female
    "6503c830-9200-409a-bd26-895738587a4a": "HUM_M",   # Tiefling Male
    "a5789cd3-ecd6-411b-a53a-368b659bc04a": "HUM_FS",  # Tiefling Female Strong
    "f625476d-29ec-4a6d-9086-42209af0cf6f": "HUM_MS",  # Tiefling Male Strong
    "6326d417-315c-4605-964e-d0fad73d719b": "HUM_FS",  # Tiefling Karlach, through Tiefling Female Strong
    "ad21d837-2db5-4e46-8393-7d875dd71287": "HUM_F",   # Elf/Drow Female
    "7dd0aa66-5177-4f65-b7d7-187c02531b0b": "HUM_M",   # Elf/Drow Male
    "541473b3-0bf3-4e68-b1ab-d85894d96d3e": "HUM_F",   # Half-Elf Female
    "a0737289-ca84-4fde-bd52-25bae4fe8dea": "HUM_M",   # Half-Elf Male
}
# Bodies drawn on another body's meshes but with a skin of their own: twin body -> (base body, equipment race). A fit
# for the base body with bare-skin pieces (material.json skin_suffix) gives each its own visual, the same GR2 with the
# skin pieces on the twin's skin material (material.py SKIN_MATERIALS), mapped to its race. Without one, the pieces draw
# the base body's skin: a tiefling's bare legs in the Sock Hop dress and shoes had human skin (2026-11-27). The Queen
# set (qmdrss) gives tieflings such visuals; vanilla's TIF_F_CLT_Elves_Underwear_A and its _Twitch share one GR2 so.
SKIN_TWINS = {"TIF_F": ("HUM_F", "cf421f4e-107b-4ae6-86aa-090419c624a5"),     # Tiefling Female on Body Type 1's meshes
              "TIF_FS": ("HUM_FS", "a5789cd3-ecd6-411b-a53a-368b659bc04a")}   # Tiefling Female Strong on Body Type 3's


def race_of(body: str) -> str:
    """The equipment race a fitted body, or a skin twin, is mapped to."""
    return RACES[body] if body in RACES else SKIN_TWINS[body][1]


# Equipment races with a DefaultParent (EquipmentRaces.lsx and SharedDev's EquipmentRacesDev.lsx, measured
# 2026-11-24): the SAME_BODY races above, plus the githyanki, dragonborn and half-orcs. Such a race draws its own
# entry in an item's Visuals only when the item's ParentRace lists it with no parent (the zero GUID); otherwise the
# game follows DefaultParent. All 514 vanilla templates with a race map pair them so (Derethee 1.1.0.19: the
# half-orc fit, appended without that entry, showed Body Type 3's mesh on her in game).
DEFAULT_PARENT_RACES = frozenset(SAME_BODY) | {
    RACES["GTY_F"], RACES["GTY_M"], RACES["DGB_F"], RACES["DGB_M"], RACES["HRC_F"],
    "6dd3db4f-e2db-4097-b82e-12f379f94c2e",  # Half-Orc Male
}
SLOTS = {"body": "Body", "boots": "Footwear", "gloves": "Gloves", "head": "Helmet", "cloak": "Cloak",
         "underwear": "Underwear"}
# Fields an outfit.json may leave out, with what leaving them out means.
# keep_parent_visuals: each fitted race draws the parent's own visuals beside the item's mesh (an Underwear-slot
# accessory keeps the vanilla underwear under it); unfitted races always draw the parent's.
OPTIONAL = {"keep_parent_visuals": False, "equipment_from": None, "equipment_keep_hair": False, "vanilla_visuals": None}
NO_ARMOR_CLASS = {"camp", "camp-boots", "gloves", "head", "cloak", "underwear", *WEAPON_KINDS}
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")
SYMBOL = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")
# A Toolkit project's folder: its name plus "_" and the module UUID (DeretheeOutfit_ffa3237f-...), as the
# Toolkit creates it and as the studied Toolkit-built mods ship. Only a bundle's own folder may take this
# form; item modules name stats IDs (ARM_<module>), where a UUID's hyphens do not belong.
FOLDER = re.compile(r"(?P<name>[A-Za-z][A-Za-z0-9_]*?)"
                    r"(?:_(?P<uuid>[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}))?\Z")
def stats_prefix(module: str) -> str:
    """The part of a module folder that may go into stats IDs and icon names: a Toolkit folder <Name>_<UUID> gives
    <Name> (a collection's container takes the Toolkit's folder; hyphens do not belong in a stats ID)."""
    return FOLDER.fullmatch(module)["name"]


RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def version64(version: list[int]) -> int:
    if not isinstance(version, list) or len(version) != 4 or any(type(v) is not int for v in version):
        raise ValueError("version must be four integers")
    limits = (255, 255, 65535, 2147483647)
    if any(v < 0 or v > limit for v, limit in zip(version, limits)):
        raise ValueError("version components exceed BG3's Version64 bit widths")
    packed = version[0] << 55 | version[1] << 47 | version[2] << 31 | version[3]
    if packed >= 1 << 63:
        raise ValueError("Version64 must fit a signed int64")
    return packed


def handle() -> str:
    return "h" + str(uuid.uuid4()).replace("-", "g")


def new_manifest(slug: str, name: str, kind: str = "camp", author: str = "djgLXXII") -> dict:
    if not SLUG.fullmatch(slug) or slug.upper() in RESERVED:
        raise ValueError("Use a lowercase slug such as ash-court-coat (no Windows device names)")
    using, parent, slot, weight = PRESETS[kind]
    module = "".join(part.capitalize() for part in slug.split("-"))
    return {"schema_version": 1, "module": module, "name": name, "author": author,
            "description": f"An original {kind} outfit.", "version": [1, 0, 0, 0],
            "uuid": str(uuid.uuid4()), "template_uuid": str(uuid.uuid4()),
            "display_handle": handle(), "description_handle": handle(),
            "kind": kind, "slot": slot, "using": using, "parent_template": parent,
            "rarity": "Common", "value": 1, "weight": weight,
            "armor_class": None, "icon": "Item_ARM_Leather_3",
            "treasure_table": "TUT_Chest_Potions", "bodies": [] if kind in WEAPON_KINDS else ["HUM_F", "HUM_M"]}


def validate(m: dict) -> dict:
    known = set(new_manifest("validation", "Validation"))
    unknown = set(m) - known - set(OPTIONAL)
    if unknown:
        raise ValueError("Unknown outfit.json fields: " + ", ".join(sorted(unknown)))
    missing = known - set(m)
    if missing:
        raise ValueError("Missing outfit.json fields: " + ", ".join(sorted(missing)))
    if m["schema_version"] != 1:
        raise ValueError("Unsupported schema_version")
    for field in ("module", "using", "icon", "treasure_table"):
        if not isinstance(m[field], str) or not SYMBOL.fullmatch(m[field]) or m[field].upper() in RESERVED:
            raise ValueError(f"Invalid {field}: use letters, numbers and underscores, starting with a letter")
    if m["module"] in {"Shared", "SharedDev", "Gustav", "GustavDev", "GustavX"}:
        raise ValueError("module must not replace a vanilla game module")
    for field in ("uuid", "template_uuid", "parent_template"):
        try:
            m[field] = str(uuid.UUID(m[field]))
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError(f"{field} must be a UUID") from exc
        if m[field] == str(uuid.UUID(int=0)):
            raise ValueError(f"{field} must not be the zero UUID")
    if m["uuid"] == m["template_uuid"]:
        raise ValueError("Mod UUID and template UUID must differ")
    for field in ("display_handle", "description_handle"):
        if not isinstance(m[field], str) or not re.fullmatch(r"h[0-9a-f]{8}g[0-9a-f]{4}g[0-9a-f]{4}g[0-9a-f]{4}g[0-9a-f]{12}", m[field]):
            raise ValueError(f"Invalid localization {field}")
    if m["display_handle"] == m["description_handle"]:
        raise ValueError("Name and description need distinct localization handles")
    for field in ("name", "description", "author"):
        if not isinstance(m[field], str) or not m[field].strip() or any(ord(c) < 32 and c not in "\n\t\r" for c in m[field]):
            raise ValueError(f"{field} must be nonempty XML-safe text")
    if m["kind"] not in PRESETS or m["slot"] != PRESETS[m["kind"]][2]:
        raise ValueError("kind and slot must match a supported preset")
    if m["rarity"] not in {"Common", "Uncommon", "Rare", "VeryRare", "Legendary"}:
        raise ValueError("Invalid rarity")
    for field in ("value", "weight"):
        value = m[field]
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError(f"{field} must be a finite nonnegative number")
    if type(m.get("keep_parent_visuals", False)) is not bool:
        raise ValueError("keep_parent_visuals must be true or false")
    if m.get("equipment_from") is not None:
        try:
            m["equipment_from"] = str(uuid.UUID(m["equipment_from"]))
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("equipment_from must be a vanilla root template MapKey (a UUID)") from exc
    if m.get("vanilla_visuals") is not None:
        try:
            m["vanilla_visuals"] = {str(body): str(uuid.UUID(v)) for body, v in dict(m["vanilla_visuals"]).items()}
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("vanilla_visuals maps a body (HUM_M) to a vanilla visual resource ID (a UUID)") from exc
    if m["armor_class"] is not None:
        if m["kind"] in NO_ARMOR_CLASS:
            raise ValueError("armor_class overrides are supported only on combat body armour/robes")
        if type(m["armor_class"]) is not int or not 0 <= m["armor_class"] <= 100:
            raise ValueError("armor_class must be an integer from 0 to 100, or null to inherit")
    if is_weapon(m):
        if m["bodies"] != []:
            raise ValueError("A weapon is worn by no body: bodies must be [] (its mesh is art/mesh/WPN.*)")
    elif not isinstance(m["bodies"], list) or not m["bodies"] or any(b not in RACES for b in m["bodies"]):
        raise ValueError("bodies must contain supported body prefixes")
    if len(m["bodies"]) != len(set(m["bodies"])):
        raise ValueError("Duplicate bodies")
    version64(m["version"])
    return m


def load(project: Path) -> dict:
    return validate(json.loads((project / "outfit.json").read_text(encoding="utf-8-sig")))


def project_path(value: str) -> Path:
    candidate = Path(value)
    if candidate.is_dir():
        return candidate.resolve()
    if not SLUG.fullmatch(value):
        raise ValueError("Project must be an existing directory or a valid slug under projects/")
    return (ROOT / "projects" / value).resolve()


def create_project(path: Path, manifest: dict) -> Path:
    validate(manifest)
    if path.exists():
        raise ValueError(f"Project already exists: {path}")
    path.mkdir(parents=True)
    for folder in ("art/mesh", "art/textures", "art/icon", "art/source"):
        dest = path / folder
        dest.mkdir(parents=True)
        (dest / ".gitkeep").touch()
    (path / "outfit.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return path
