from __future__ import annotations

import copy
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from .model import validate, version64, race_of, SAME_BODY, DEFAULT_PARENT_RACES, is_weapon, stats_id, stats_file
from .xmlio import save, node, attr, translated, write, attributes
from .material import assign_preset, settings as material_settings, dye_colors
from .loot import settings as loot_settings, container_template, container_stats, treasure_tables
from .reference import ROOT_TEMPLATE_FILES, ZERO, RaceMap, race_map, equipment_node
from .icons import icon_source, icon_name, container_icon_source, container_icon_name
from .logo import logo_source, NAME as LOGO_NAME
from .imagemeta import clean_bytes


def gustav_dependency(profile_dir: str) -> dict:
    profile = Path(profile_dir) / "modsettings.lsx"
    if not profile.is_file():
        raise ValueError(f"Profile missing: {profile}; launch BG3 once or set profile_dir in dirs.json")
    tree = ET.parse(profile)
    for entry in tree.findall(".//node[@id='ModuleShortDesc']"):
        data = attributes(entry)
        if data.get("Folder") == "GustavX":
            for required in ("UUID", "Name", "Folder", "Version64"):
                if not data.get(required):
                    raise ValueError(f"Local GustavX dependency lacks {required}")
            return data
    raise ValueError("GustavX is missing from the local profile; cannot guess its version")


def metadata(m: dict, dep: dict, extra_dependencies=()) -> ET.Element:
    document, root = save("Config", "root")
    node(root, "Conflicts")
    dependencies = node(root, "Dependencies")
    for entry in (dep, *extra_dependencies):
        dependency = node(dependencies, "ModuleShortDesc")
        for field in ("Folder", "Name", "UUID", "Version64"):
            attr(dependency, field, entry[field], "int64" if field == "Version64" else "guid" if field == "UUID" else "LSString")
        attr(dependency, "MD5", entry.get("MD5", ""), "LSString")
        attr(dependency, "PublishHandle", entry.get("PublishHandle", "0"), "uint64")
    info = node(root, "ModuleInfo")
    for field, value in (("Author", m["author"]), ("Name", m["name"]), ("Folder", m["module"]),
                         ("UUID", m["uuid"]), ("Description", m["description"]), ("Version64", version64(m["version"]))):
        attr(info, field, value, "int64" if field == "Version64" else "FixedString" if field == "UUID" else "LSString")
    for field in ("CharacterCreationLevelName", "LobbyLevelName", "MenuLevelName", "PhotoBooth", "StartupLevelName"):
        attr(info, field, "")
    attr(info, "FileSize", 0, "uint64")
    attr(info, "MD5", "", "LSString")
    attr(info, "NumPlayers", 4, "uint8")
    attr(info, "PublishHandle", 0, "uint64")
    attr(node(info, "PublishVersion"), "Version64", version64(m["version"]), "int64")
    node(info, "Scripts")
    modes = node(info, "TargetModes")
    attr(node(modes, "Target"), "Object", "Story")
    return document


def installed_dependency(settings: dict) -> dict:
    """Read installed game metadata; a reset profile may contain a placeholder version."""
    from tempfile import TemporaryDirectory
    from .tools import divine
    pak = Path(settings["game_dir"]) / "Data/GustavX.pak"
    with TemporaryDirectory(prefix="outfits-base-meta-") as temporary:
        meta = Path(temporary) / "meta.lsx"
        divine("-a", "extract-single-file", "-s", pak, "-d", meta, "-f", "Mods/GustavX/meta.lsx")
        info = ET.parse(meta).find(".//node[@id='ModuleInfo']")
        if info is None:
            raise ValueError("Installed GustavX metadata has no ModuleInfo")
        data = attributes(info)
        if data.get("Folder") != "GustavX" or not all(data.get(k) for k in ("Name", "UUID", "Version64")):
            raise ValueError("Installed GustavX metadata is incomplete")
        return data


def localization(m: dict, loot=None) -> ET.Element:
    document = ET.Element("contentList")
    for field, handle in (("name", "display_handle"), ("description", "description_handle")):
        entry = ET.SubElement(document, "content", contentuid=m[handle], version="1")
        entry.text = m[field]
    if loot and loot["delivery"] == "container":
        for field, handle in (("name", "display_handle"), ("description", "description_handle")):
            ET.SubElement(document, "content", contentuid=loot[handle], version="1").text = loot[field]
    return document


def race_entries(inherited: RaceMap, visuals: dict[str, str], keep_parent: bool = False) -> tuple[list, list]:
    """The parent's full race maps, with each fitted body's entry replaced by its own visual.

    Toolkit-built mods and vanilla templates both carry a complete map rather than only the
    races they change. Unfitted races keep the parent's visuals; fitted races missing from the
    parent's map are appended. With keep_parent, a fitted race lists its own visual and then the
    parent's (vanilla maps often give one race several visuals). ParentRace entries are copied, except
    that a fitted race's entry says "no parent" (the zero GUID): vanilla never pairs a race's own visual
    with a redirect to another race. A fitted race with a DefaultParent (DEFAULT_PARENT_RACES) that the
    parent's ParentRace doesn't list gets that entry too, after the parent's: without it the game
    follows DefaultParent and never reads the race's own visual (Derethee 1.1.0.19, the half-orc).

    A race with no body of its own (SAME_BODY: tieflings, elves, half-elves) wears its human body's fit
    wherever the parent lists it with its own visual. Where the parent doesn't list it, it reaches that
    fit through DefaultParent, so nothing is added for it. A skin twin (model.SKIN_TWINS, such as TIF_F) is
    a fitted body of its own here: its visual replaces the human one and gets its "no parent" entry.
    """
    listed = {race for race, _ in inherited.visuals}
    fitted = {race: visuals[body] for race, body in SAME_BODY.items() if body in visuals and race in listed}
    fitted.update({race_of(body): visual for body, visual in visuals.items()})
    entries = [(race, (fitted[race], *(values if keep_parent else ())) if race in fitted else values)
               for race, values in inherited.visuals]
    entries += [(race, (visual,)) for race, visual in fitted.items() if race not in listed]
    parents = [(race, ZERO if race in fitted else parent) for race, parent in inherited.parent_race]
    redirected = {race for race, _ in parents}
    parents += [(race, ZERO) for race, _ in entries
                if race in fitted and race in DEFAULT_PARENT_RACES and race not in redirected]
    return entries, parents


def root_template(m: dict, visuals: dict[str, str] | None = None, *, dye_preset=False,
                  inherited: RaceMap | None = None, icon: str | None = None,
                  equipment_copy: ET.Element | None = None, weapon_visual: str | None = None) -> ET.Element:
    if is_weapon(m):
        # A weapon has no race map: its one rigid visual is the template's VisualTemplate, as on vanilla's
        # WPN_HUM_Quarterstaff_A_0 (held, sheathed and dropped alike). Everything else comes from the parent.
        if visuals or equipment_copy is not None or dye_preset:
            raise ValueError("A weapon takes art/mesh/WPN.* only: no body meshes, equipment_from or dye preset")
        document, root = save("Templates")
        item = node(root, "GameObjects")
        fields = [("MapKey", m["template_uuid"]), ("Name", stats_id(m)), ("Type", "item"), ("Stats", stats_id(m)),
                  ("ParentTemplateId", m["parent_template"]), ("Icon", icon or m["icon"])]
        if weapon_visual:
            fields.append(("VisualTemplate", weapon_visual))
        for field, value in fields:
            attr(item, field, value, "LSString" if field == "Name" else "FixedString")
        translated(item, "DisplayName", m["display_handle"])
        translated(item, "Description", m["description_handle"])
        return document
    if visuals and inherited is None:
        raise ValueError("Custom visuals need the parent template's race map (reference.race_map)")
    document, root = save("Templates")
    item = node(root, "GameObjects")
    for field, value in (("MapKey", m["template_uuid"]), ("Name", stats_id(m)),
                         ("Type", "item"), ("Stats", stats_id(m)),
                         ("ParentTemplateId", m["parent_template"]), ("Icon", icon or m["icon"])):
        attr(item, field, value, "LSString" if field == "Name" else "FixedString")
    translated(item, "DisplayName", m["display_handle"])
    translated(item, "Description", m["description_handle"])
    if equipment_copy is not None:
        # An item with no mesh of its own that takes a vanilla template's Equipment node whole (equipment_from).
        if visuals:
            raise ValueError("equipment_from and custom visuals are exclusive: the copied Equipment node is the whole map")
        children = item.find("children")
        if children is None:
            children = ET.SubElement(item, "children")
        children.append(copy.deepcopy(equipment_copy))
        return document
    equipment = node(item, "Equipment")
    if dye_preset:
        assign_preset(equipment, m)
    if visuals:
        # VisualTemplate is the dropped/world item, not the equipped garment.
        # Keep the parent's folded clothes/shoe visual and physics together.
        entries, parents = race_entries(inherited, visuals, m.get("keep_parent_visuals", False))
        mappings = node(equipment, "Visuals")
        for race, values in entries:
            obj = node(mappings, "Object", key="MapKey")
            attr(obj, "MapKey", race, "guid")
            for value in values:
                attr(node(obj, "MapValue"), "Object", value)
        if parents:
            fallbacks = node(equipment, "ParentRace")
            for race, parent in parents:
                obj = node(fallbacks, "Object", key="MapKey")
                attr(obj, "MapKey", race, "guid")
                attr(obj, "MapValue", parent, "guid")
    return document


def stats(m: dict) -> str:
    if is_weapon(m):
        # The vanilla weapon's stats whole, through `using`: only the template, value, rarity and weight are ours.
        return "\n".join([f'new entry "{stats_id(m)}"', 'type "Weapon"', f'using "{m["using"]}"',
                          f'data "RootTemplate" "{m["template_uuid"]}"', f'data "ValueOverride" "{m["value"]}"',
                          f'data "Rarity" "{m["rarity"]}"', f'data "Weight" "{m["weight"]}"']) + "\n"
    lines = [f'new entry "{stats_id(m)}"', 'type "Armor"', f'using "{m["using"]}"',
             f'data "RootTemplate" "{m["template_uuid"]}"', f'data "ValueOverride" "{m["value"]}"',
             f'data "Rarity" "{m["rarity"]}"', f'data "Weight" "{m["weight"]}"']
    if m["armor_class"] is not None:
        lines.append(f'data "ArmorClass" "{m["armor_class"]}"')
    return "\n".join(lines) + "\n"


def write_generated(project: Path, m: dict, dep: dict, visuals: dict | None = None, *, weapon_visual: str | None = None,
                    root_templates: Path | tuple[Path, ...] = ROOT_TEMPLATE_FILES) -> Path:
    validate(m)
    # vanilla_visuals: a body with no mesh of ours wears one of the game's own visuals, named by its resource ID
    # (Harlequin Finery, Body Type 2: Larian's monocle beside our Body Type 1 glove). Nothing of Larian's is packed.
    if m.get("vanilla_visuals"):
        clash = sorted(set(m["vanilla_visuals"]) & set(visuals or {}))
        if clash:
            raise ValueError(f"vanilla_visuals and art/mesh both give a visual for {', '.join(clash)}")
        visuals = {**(visuals or {}), **m["vanilla_visuals"]}
    # Look the parent map up before touching src/, so a missing extract leaves it as it was.
    equipment_copy = None
    if m.get("equipment_from"):
        if visuals:
            raise ValueError("equipment_from is for an item with no mesh of its own; remove art/mesh or equipment_from")
        equipment_copy = equipment_node(m["equipment_from"], root_templates)
        # equipment_keep_hair: drop the copied node's "Hair" body part, so the wearer's own hair stays. In the Underwear
        # slot a Hair entry leaves the character bald: the per-hairstyle HelmetHair swap does not happen there
        # (Harlequin 1.0.0.39, in game 2026-12-10).
        if m.get("equipment_keep_hair"):
            for slot in [n for n in equipment_copy.iter("node") if n.get("id") == "Slot"]:
                if any(a.get("id") == "Object" and a.get("value") == "Hair" for a in slot.iter("attribute")):
                    for parent in equipment_copy.iter():
                        if slot in list(parent):
                            parent.remove(slot)
    inherited = race_map(m["parent_template"], root_templates) if visuals and not is_weapon(m) else None
    project = project.resolve()
    loot = loot_settings(project)
    src = project / "src"
    # Generated directories are replaceable only when owned by this generator.
    if src.exists():
        if src.resolve() != src or src.is_symlink() or (hasattr(src, "is_junction") and src.is_junction()):
            raise ValueError("Refusing to replace a linked src directory")
        if not (src / ".outfits-generated").is_file():
            raise ValueError("src exists without .outfits-generated; move hand-authored files before building")
        if not src.is_relative_to(project) or src.parent != project:
            raise ValueError("Generated src must stay within its project")
        shutil.rmtree(src)
    src.mkdir()
    (src / ".outfits-generated").write_text("Generated by outfit.py. Edit outfit.json and art/ instead.\n")
    module = m["module"]
    public = src / "Public" / module
    mods = src / "Mods" / module
    write(mods / "meta.lsx", metadata(m, dep, loot["dependencies"]))
    logo = logo_source(project)
    if logo:
        (mods / LOGO_NAME).write_bytes(clean_bytes(logo))     # the pak never carries the art's metadata
    write(mods / "Localization/English/english.xml", localization(m, loot))
    write(src / f"Localization/English/{module}.xml", localization(m, loot))
    write(public / f'RootTemplates/{m["template_uuid"]}.lsx',
          root_template(m, visuals, dye_preset=bool(dye_colors(material_settings(project))), inherited=inherited,
                        icon=icon_name(m) if icon_source(project) else None, equipment_copy=equipment_copy,
                        weapon_visual=weapon_visual))
    data = public / "Stats/Generated/Data" / stats_file(m)
    data.parent.mkdir(parents=True, exist_ok=True)
    data.write_text(stats(m), encoding="utf-8")
    if loot["delivery"] == "container":
        if loot["template_uuid"] in {m["uuid"], m["template_uuid"]}:
            raise ValueError("Container UUID must differ from garment and module UUIDs")
        bag_icon = container_icon_name(m) if container_icon_source(project) else None
        write(public / f'RootTemplates/{loot["template_uuid"]}.lsx', container_template(m, loot, bag_icon))
        (data.parent / "Object.txt").write_text(container_stats(m, loot), encoding="utf-8")
    treasure = public / "Stats/Generated/TreasureTable.txt"
    treasure.write_text(treasure_tables(m, loot), encoding="utf-8")
    return src
