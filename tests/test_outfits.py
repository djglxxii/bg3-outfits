import base64
import contextlib
import copy
import hashlib
import io
import itertools
import json
import shutil
import struct
import tempfile
import unittest
import uuid
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from unittest.mock import patch

from bg3outfits.cloth import settings as cloth_settings, add_cloth, closest_vertices, particles, slots
from bg3outfits.assets import (meshes, texture_source, content_dir, alpha_coverage, vertex_color_mask, asset_uuid,
                               visual_meshes, check_bound, add_objects, glass_objects, skin_objects, skin_twin, skin_twins, layer_objects, cloth_colliders, check_collider, add_cloth_collider,
                               build_assets)
from bg3outfits.build import required_paths, verify_pak, source_hash
from bg3outfits.deploy import enable_profile, disable_profile, renamed_paks
from bg3outfits.bundle import (load_bundle, members, assemble, required_bundle_paths, bundle_warnings, build_bundle,
                               SUMMARY_LIMIT, record_release, release_paks, assemble_collection, share_textures)
from bg3outfits.generate import (write_generated, root_template, race_entries, localization, metadata, stats,
                                 gustav_dependency)
from bg3outfits.model import (new_manifest, validate, version64, create_project, load as load_manifest, RACES, SLOTS,
                              SAME_BODY, SKIN_TWINS, DEFAULT_PARENT_RACES)
from bg3outfits.reference import race_map, RaceMap, ZERO, equipment_node
import bg3outfits.reference as reference_module
from bg3outfits.icons import (icon_source, icon_files, icon_name, load_icon, scaled, sheet_index, sheet_bank,
                               build_icon, LOOSE, container_icon_source, container_icon_name, icon_cells)
from bg3outfits.xmlio import attributes, attr
from bg3outfits.tools import decode
from bg3outfits.material import settings as material_settings, preset_uuid, shader_file, SKIN_MATERIALS
from bg3outfits.loot import (settings as loot_settings, bag_entry, bag_table, treasure_tables, container_template,
                              container_stats, BACKPACK_ICON)
from bg3outfits.toolkit import workspace, merged_meta, plan, sync
from bg3outfits.logo import logo_source, logo_path
from bg3outfits.dds import cap_texture, texture_info, level_size
from bg3outfits.imagemeta import strip, strip_file, images

import importlib.util
_spec = importlib.util.spec_from_file_location("build_listing_html",
                                               Path(__file__).resolve().parents[1] / "tools/build_listing_html.py")
listing_html = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(listing_html)

DEP = {"Folder": "GustavX", "Name": "GustavX", "UUID": "cb555efe-2d9e-131f-8195-a89329d218ea",
       "Version64": "145241946983300916"}


def fake(name: str) -> str:
    """A synthetic, obviously non-Larian ID for the root-template fixture."""
    return str(uuid.uuid5(uuid.NAMESPACE_OID, "outfits-test:" + name))


# A tiny synthetic RootTemplates.lsx in LSLib's shape. Race keys are the EquipmentRace GUIDs the
# builder already uses; every template and visual ID is made up.
MAPPED, CHILD = fake("ARM_Fixture_Map"), fake("ARM_Fixture_Child")
FIXTURE_VISUALS = ((RACES["HUM_M"], (fake("vis:HUM_M:a"), fake("vis:HUM_M:b"))),
                   (RACES["HUM_F"], (fake("vis:HUM_F:a"), fake("vis:HUM_F:b"))),
                   (RACES["GTY_F"], (fake("vis:GTY_F"),)))
FIXTURE_PARENT_RACE = ((RACES["GTY_F"], ZERO), (RACES["DGB_F"], RACES["DGB_M"]))


def fixture_template(name, key, parent="", equipment=""):
    children = f'<children><node id="Equipment"><children>{equipment}</children></node></children>' if equipment else ""
    return (f'<node id="GameObjects"><attribute id="MapKey" type="FixedString" value="{key}" />'
            f'<attribute id="Name" type="LSString" value="{name}" />'
            f'<attribute id="ParentTemplateId" type="FixedString" value="{parent}" />{children}</node>')


def fixture_map(name, entries, *, many):
    objects = "".join(
        f'<node id="Object"><attribute id="MapKey" type="guid" value="{race}" />' + (
            "<children>" + "".join(f'<node id="MapValue"><attribute id="Object" type="FixedString" value="{v}" /></node>'
                                   for v in value) + "</children>" if many else
            f'<attribute id="MapValue" type="guid" value="{value}" />') + "</node>"
        for race, value in entries)
    return f'<node id="{name}"><children>{objects}</children></node>'


def write_root_templates(path: Path) -> Path:
    base = fake("BASE_Fixture")
    templates = [
        fixture_template("BASE_Fixture", base),
        fixture_template("ARM_Fixture_Map", MAPPED, base,
                         fixture_map("ParentRace", FIXTURE_PARENT_RACE, many=False) +
                         '<node id="Slot"><attribute id="Object" type="FixedString" value="Body" /></node>' +
                         fixture_map("Visuals", FIXTURE_VISUALS, many=True)),
        fixture_template("ARM_Fixture_Child", CHILD, MAPPED,
                         '<node id="Slot"><attribute id="Object" type="FixedString" value="Body" /></node>'
                         '<node id="Visuals" />'),
        fixture_template("ARM_Fixture_NoMap", fake("ARM_Fixture_NoMap"), base,
                         '<node id="Slot"><attribute id="Object" type="FixedString" value="Body" /></node>'),
        fixture_template("ARM_Fixture_Orphan", fake("ARM_Fixture_Orphan"), fake("missing")),
        fixture_template("CycleA", fake("CycleA"), fake("CycleB")),
        fixture_template("CycleB", fake("CycleB"), fake("CycleA")),
        fixture_template("Twice", fake("Twice")),
        fixture_template("Twice", fake("Twice")),
        fixture_template("ARM_Fixture_Broken", fake("ARM_Fixture_Broken"), "",
                         fixture_map("Visuals", (("not-a-guid", (fake("vis:broken"),)),), many=True)),
    ]
    return write_templates(path, templates)


def write_templates(path: Path, templates: list[str]) -> Path:
    path.write_text('<?xml version="1.0" encoding="utf-8"?><save><version major="4" minor="0" revision="9" build="0" />'
                    '<region id="Templates"><node id="Templates"><children>' + "".join(templates) +
                    "</children></node></region></save>", encoding="utf-8")
    return path


def race_maps(template: ET.Element) -> tuple[list, list]:
    equipment = template.find(".//node[@id='Equipment']")
    visuals = [(attributes(o)["MapKey"], [attributes(v)["Object"] for v in o.findall("children/node[@id='MapValue']")])
               for o in equipment.findall("children/node[@id='Visuals']/children/node[@id='Object']")]
    parents = [(attributes(o)["MapKey"], attributes(o)["MapValue"])
               for o in equipment.findall("children/node[@id='ParentRace']/children/node[@id='Object']")]
    return visuals, parents


def png_with_metadata(path: Path) -> Path:
    """Add a generator record, C2PA, EXIF and a timestamp to a PNG, plus an ICC profile and a resolution to keep."""
    import zlib

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    data = path.read_bytes()
    end = 33                                          # after the signature and IHDR
    extra = (chunk(b"iCCP", b"sRGB\0\0" + zlib.compress(b"profile")) + chunk(b"pHYs", bytes(9))
             + chunk(b"tEXt", b"Generation\0{\"prompt\": \"a coat\"}") + chunk(b"iTXt", b"XML:com.adobe.xmp\0\0\0\0\0<x/>")
             + chunk(b"caBX", b"jumbc2pa") + chunk(b"eXIf", b"MM\0*") + chunk(b"tIME", bytes(7)))
    path.write_bytes(data[:end] + extra + data[end:])
    return path


def icon_png(path: Path, size=(512, 512), *, corner=0, haze=0, mode="RGBA") -> Path:
    """A synthetic icon: a red disc on a green background whose alpha is `corner`."""
    from PIL import Image, ImageDraw
    width, height = size
    image = Image.new("RGBA", size, (0, 255, 0, corner))
    ImageDraw.Draw(image).ellipse((width // 4, height // 4, 3 * width // 4, 3 * height // 4), fill=(200, 30, 40, 255))
    if haze:
        image.putpixel((width // 8, 3), (255, 255, 255, haze))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.convert(mode).save(path)
    return path


def fake_dds(image, target: Path, fmt, work) -> None:
    """Stands in for texconv: a bare DDS header with the image's size and one mip level."""
    header = bytearray(128)
    header[:4] = b"DDS "
    struct.pack_into("<II", header, 12, image.size[1], image.size[0])
    struct.pack_into("<I", header, 28, 1)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(bytes(header))


def dds_width(path: Path) -> int:
    return struct.unpack_from("<I", path.read_bytes(), 16)[0]


def staged(src: Path) -> set[str]:
    """What pack_sources packs from src: public LSX outside GUI, and GUI metadata, compile to LSF."""
    names = set()
    for path in src.rglob("*"):
        if path.is_file() and path.name != ".outfits-generated":
            name = path.relative_to(src).as_posix()
            public = name.startswith("Public/") and name.endswith(".lsx") and "/GUI/" not in name
            if public or (name.startswith("Mods/") and name.endswith("/GUI/metadata.lsx")):
                name = name[:-4] + ".lsf"
            names.add(name)
    return names


class OutfitTests(unittest.TestCase):
    def setUp(self):
        self.manifest = new_manifest("ash-court-coat", "Ash & Court <Coat>")
        self.temp = tempfile.TemporaryDirectory(prefix="outfits-test-")
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def test_version64_known_versions(self):
        self.assertEqual(version64([1, 0, 0, 0]), 36028797018963968)
        self.assertEqual(version64([1, 0, 0, 2]), 36028797018963970)
        for invalid in ([256, 0, 0, 0], [1, -1, 0, 0], [1, 0, 65536, 0], [1, 0, 0, 2**31], [1, 0], [True, 0, 0, 0]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                version64(invalid)

    def test_windows_names_and_stats_injection_are_rejected(self):
        for slug in ("../outside", "con", "lpt1", "Not-Slug", "a/b"):
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                new_manifest(slug, "Name")
        for field, value in (("module", "../Shared"), ("module", "Shared"), ("using", 'Parent"\ndata "Slot" "Breast'),
                             ("icon", 'Icon"'), ("parent_template", "not-a-uuid"), ("weight", float("nan"))):
            changed = copy.deepcopy(self.manifest)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(changed)

    def test_unknown_fields_fail_instead_of_silently_disappearing(self):
        self.manifest["armour_class"] = 19
        with self.assertRaisesRegex(ValueError, "Unknown"):
            validate(self.manifest)

    def test_camp_has_no_armour_overrides(self):
        result = stats(self.manifest)
        self.assertIn('using "ARM_Camp_Body"', result)
        for field in ("Slot", "ArmorType", "ArmorClass"):
            self.assertNotIn(f'data "{field}"', result)
        self.manifest["armor_class"] = 17
        with self.assertRaisesRegex(ValueError, "combat"):
            validate(self.manifest)

    def test_armour_inherits_and_can_override_ac(self):
        manifest = new_manifest("coat", "Coat", "leather")
        self.assertIn('using "ARM_Leather_Body"', stats(manifest))
        self.assertNotIn('data "ArmorClass"', stats(manifest))
        manifest["armor_class"] = 13
        validate(manifest)
        self.assertIn('data "ArmorClass" "13"', stats(manifest))

    def test_localization_text_and_handles_match_template(self):
        contents = {n.get("contentuid"): n.text for n in localization(self.manifest)}
        template = root_template(self.manifest)
        handles = {a.get("id"): a.get("handle") for a in template.findall(".//attribute") if a.get("handle")}
        self.assertEqual(contents[handles["DisplayName"]], self.manifest["name"])
        self.assertEqual(contents[handles["Description"]], self.manifest["description"])
        serialized = ET.tostring(localization(self.manifest))
        self.assertIn(b"&amp;", serialized)
        self.assertIn(b"&lt;Coat&gt;", serialized)

    def test_no_mesh_inherits_visuals(self):
        template = root_template(self.manifest)
        self.assertIsNone(template.find(".//attribute[@id='VisualTemplate']"))
        self.assertIsNotNone(template.find(".//node[@id='Equipment']"))
        self.assertIsNone(template.find(".//node[@id='Slot']"))
        # Without custom meshes nothing is copied, so the local extract is not needed.
        project = create_project(self.root / "coat", self.manifest)
        src = write_generated(project, self.manifest, DEP, root_templates=self.root / "absent.lsx")
        generated = ET.parse(src / f'Public/AshCourtCoat/RootTemplates/{self.manifest["template_uuid"]}.lsx')
        for name in ("Visuals", "ParentRace"):
            self.assertIsNone(generated.find(f".//node[@id='{name}']"))

    HAT = "545faeb8-78a1-447c-9a75-f1c23683e599"

    def write_hat_templates(self) -> Path:
        hat = ('<node id="Slot"><attribute id="Object" type="FixedString" value="Headwear" /></node>'
               '<node id="Slot"><attribute id="Object" type="FixedString" value="Hair" /></node>'
               '<node id="ShortHair"><children><node id="Object">'
               '<attribute id="MapKey" type="guid" value="7d73f501-f65e-46af-a13b-2cacf3985d05" />'
               '<attribute id="MapValue" type="FixedString" value="bd0513ae-dd7d-2af7-87db-9069da0c28f1" />'
               '</node></children></node>' + fixture_map("Visuals", FIXTURE_VISUALS, many=True))
        return write_templates(self.root / "Hats.lsx", [fixture_template("ARM_Hat_Fixture", self.HAT, "", hat),
                                                        fixture_template("ARM_Fixture_NoEquipment", fake("noeq"))])

    def test_equipment_from_copies_the_vanilla_equipment_node_verbatim(self):
        path = self.write_hat_templates()
        self.manifest["equipment_from"] = self.HAT
        validate(self.manifest)
        project = create_project(self.root / "hat", self.manifest)
        src = write_generated(project, self.manifest, DEP, root_templates=path)
        generated = ET.parse(src / f'Public/AshCourtCoat/RootTemplates/{self.manifest["template_uuid"]}.lsx')
        equipment = generated.findall(".//node[@id='Equipment']")
        self.assertEqual(len(equipment), 1)
        source = ET.parse(path).getroot().find(".//node[@id='Equipment']")
        def shape(e):
            return (e.tag, sorted(e.attrib.items()), [shape(c) for c in e])
        self.assertEqual(shape(equipment[0]), shape(source))
        self.assertEqual([attributes(n)["Object"] for n in equipment[0].findall("children/node[@id='Slot']")],
                         ["Headwear", "Hair"])
        self.assertIsNotNone(equipment[0].find("children/node[@id='ShortHair']"))
        fields = attributes(generated.find(".//node[@id='GameObjects']"))
        self.assertEqual(fields["MapKey"], self.manifest["template_uuid"])
        self.assertEqual(fields["ParentTemplateId"], self.manifest["parent_template"])

    def test_equipment_from_failures_name_the_problem(self):
        path = self.write_hat_templates()
        with self.assertRaisesRegex(ValueError, "not the MapKey"):
            equipment_node(fake("absent"), path)
        with self.assertRaisesRegex(ValueError, "no Equipment node"):
            equipment_node(fake("noeq"), path)
        with self.assertRaisesRegex(ValueError, "Missing"):
            equipment_node(self.HAT, self.root / "absent.lsx")
        self.manifest["equipment_from"] = "not-a-guid"
        with self.assertRaisesRegex(ValueError, "equipment_from"):
            validate(self.manifest)
        self.manifest["equipment_from"] = self.HAT
        project = create_project(self.root / "hat2", self.manifest)
        with self.assertRaisesRegex(ValueError, "no mesh"):
            write_generated(project, self.manifest, DEP, {"HUM_F": self.manifest["uuid"]}, root_templates=path)

    def test_equipment_mapping_matches_vanilla_shape(self):
        inherited = race_map(MAPPED, write_root_templates(self.root / "RootTemplates.lsx"))
        template = root_template(self.manifest, {"HUM_F": self.manifest["uuid"]}, inherited=inherited)
        self.assertIsNone(template.find(".//attribute[@id='VisualTemplate']"))
        objects = template.findall(".//node[@id='Visuals']/children/node[@id='Object']")
        obj = next(o for o in objects if attributes(o)["MapKey"] == "71180b76-5752-4a97-b71f-911a69197f58")
        self.assertEqual(obj.get("key"), "MapKey")
        self.assertEqual(obj.find("attribute[@id='MapKey']").get("type"), "guid")
        self.assertEqual([attributes(v)["Object"] for v in obj.findall("./children/node[@id='MapValue']")],
                         [self.manifest["uuid"]])
        self.assertIsNone(obj.find("./children/node[@id='MapValue']/children"))
        for parent in template.findall(".//node[@id='ParentRace']/children/node[@id='Object']"):
            self.assertEqual(parent.get("key"), "MapKey")
            self.assertEqual({a.get("type") for a in parent.findall("attribute")}, {"guid"})
        with self.assertRaisesRegex(ValueError, "race map"):
            root_template(self.manifest, {"HUM_F": self.manifest["uuid"]})

    def test_generated_template_carries_parent_race_map_with_fitted_body_replaced(self):
        self.manifest["parent_template"] = MAPPED
        project = create_project(self.root / "coat", self.manifest)
        fixture = write_root_templates(self.root / "RootTemplates.lsx")
        visual = asset_uuid(self.manifest, "visual:HUM_F")
        src = write_generated(project, self.manifest, DEP, {"HUM_F": visual}, root_templates=fixture)
        template = ET.parse(src / f'Public/AshCourtCoat/RootTemplates/{self.manifest["template_uuid"]}.lsx').getroot()
        visuals, parents = race_maps(template)
        # Same races in the parent's order; only HUM_F changes, to the one custom visual.
        self.assertEqual(visuals, [(RACES["HUM_M"], list(FIXTURE_VISUALS[0][1])), (RACES["HUM_F"], [visual]),
                                   (RACES["GTY_F"], list(FIXTURE_VISUALS[2][1]))])
        self.assertEqual(parents, list(FIXTURE_PARENT_RACE))
        item = attributes(template.find(".//node[@id='GameObjects']"))
        self.assertEqual(item["MapKey"], self.manifest["template_uuid"])
        self.assertEqual(item["ParentTemplateId"], MAPPED)
        handles = {a.get("id"): a.get("handle") for a in template.iter("attribute") if a.get("handle")}
        self.assertEqual(handles, {"DisplayName": self.manifest["display_handle"],
                                   "Description": self.manifest["description_handle"]})

    def test_race_map_walks_up_to_the_nearest_template_with_visuals(self):
        inherited = race_map(CHILD, write_root_templates(self.root / "RootTemplates.lsx"))
        self.assertEqual((inherited.visuals_from, inherited.parent_race_from), ("ARM_Fixture_Map", "ARM_Fixture_Map"))
        self.assertEqual(inherited.visuals, FIXTURE_VISUALS)
        self.assertEqual(inherited.parent_race, FIXTURE_PARENT_RACE)

    def test_fitted_race_missing_from_parent_is_appended_with_no_parent(self):
        inherited = race_map(MAPPED, write_root_templates(self.root / "RootTemplates.lsx"))
        entries, parents = race_entries(inherited, {"HUM_F": fake("mine:HUM_F"), "DGB_F": fake("mine:DGB_F")})
        self.assertEqual([race for race, _ in entries], [RACES[b] for b in ("HUM_M", "HUM_F", "GTY_F", "DGB_F")])
        self.assertEqual(entries[-1], (RACES["DGB_F"], (fake("mine:DGB_F"),)))
        # DGB_F now has its own visual, so its redirect to DGB_M becomes "no parent"; GTY_F's stays.
        self.assertEqual(parents, [(RACES["GTY_F"], ZERO), (RACES["DGB_F"], ZERO)])
        _, parents = race_entries(inherited, {"GTY_F": fake("mine:GTY_F")})
        self.assertEqual(parents, list(FIXTURE_PARENT_RACE))

    def test_half_orc_female_fit_is_appended_where_the_parent_has_no_entry(self):
        # Half-Orc Female falls back to Human Strong Female but has a body of her own, so she isn't a SAME_BODY
        # race; ARM_Camp_Body lists no half-orc, so her fitted visual is appended like any missing fitted race.
        self.assertEqual(RACES["HRC_F"], "eb81b1de-985e-4e3a-8573-5717dc1fa15c")
        self.assertNotIn(RACES["HRC_F"], SAME_BODY)
        inherited = race_map(MAPPED, write_root_templates(self.root / "RootTemplates.lsx"))
        entries, parents = race_entries(inherited, {"HUM_F": fake("mine:HUM_F"), "HRC_F": fake("mine:HRC_F")})
        self.assertEqual(entries[-1], (RACES["HRC_F"], (fake("mine:HRC_F"),)))
        self.assertEqual([race for race, _ in entries[:-1]], [race for race, _ in FIXTURE_VISUALS])
        # She has a DefaultParent (Human Strong Female): without a "no parent" entry the game follows it and
        # never reads her own visual (Derethee 1.1.0.19 showed Body Type 3's mesh on her in game).
        self.assertIn(RACES["HRC_F"], DEFAULT_PARENT_RACES)
        self.assertEqual(parents, [*FIXTURE_PARENT_RACE, (RACES["HRC_F"], ZERO)])
        # A fitted race without a DefaultParent (Body Type 1) gets no ParentRace entry.
        self.assertNotIn(RACES["HUM_F"], DEFAULT_PARENT_RACES)

    def test_races_on_a_human_body_wear_its_fit_where_the_parent_lists_them(self):
        # Underwear_Humans_A gives Tiefling Female her own underwear; she wears HUM_F's body, so she takes its fit.
        tiefling_f, tiefling_fs = "cf421f4e-107b-4ae6-86aa-090419c624a5", "a5789cd3-ecd6-411b-a53a-368b659bc04a"
        self.assertEqual((SAME_BODY[tiefling_f], SAME_BODY[tiefling_fs]), ("HUM_F", "HUM_FS"))
        self.assertNotIn(RACES["GTY_F"], SAME_BODY)                 # githyanki fall back to humans but have own bodies
        inherited = RaceMap("ARM_Fixture_Underwear",
                            ((RACES["HUM_F"], (fake("vis:HUM_F"),)), (tiefling_f, (fake("vis:TIF_F"),)),
                             (RACES["GTY_F"], (fake("vis:GTY_F"),)), (tiefling_fs, (fake("vis:TIF_FS"),))),
                            "ARM_Fixture_Underwear", ((tiefling_f, ZERO), (RACES["GTY_F"], ZERO)))
        mine = fake("mine:HUM_F")
        entries, parents = race_entries(inherited, {"HUM_F": mine})
        self.assertEqual(entries, [(RACES["HUM_F"], (mine,)), (tiefling_f, (mine,)),
                                   (RACES["GTY_F"], (fake("vis:GTY_F"),)), (tiefling_fs, (fake("vis:TIF_FS"),))])
        self.assertEqual(parents, list(inherited.parent_race))      # "no fallback" entries stay
        # A camp parent doesn't list her: she reaches the fit through DefaultParent, so nothing is appended.
        entries, _ = race_entries(race_map(MAPPED, write_root_templates(self.root / "RootTemplates.lsx")),
                                  {"HUM_F": mine})
        self.assertNotIn(tiefling_f, [race for race, _ in entries])

    def test_race_map_crosses_files_and_the_later_file_wins(self):
        # Shared, then SharedDev: Underwear_Humans_A is in SharedDev and its chain ends in Shared's BASE_ARMOR.
        shared = write_root_templates(self.root / "RootTemplates.lsx")
        dev_map = ((RACES["HUM_F"], (fake("vis:dev:HUM_F"),)),)
        dev = write_templates(self.root / "RootTemplatesDev.lsx", [
            fixture_template("ARM_Dev_Child", fake("ARM_Dev_Child"), MAPPED,
                             '<node id="Slot"><attribute id="Object" type="FixedString" value="Underwear" /></node>'),
            fixture_template("ARM_Fixture_NoMap", fake("ARM_Fixture_NoMap"), fake("BASE_Fixture"),
                             fixture_map("Visuals", dev_map, many=True))])
        inherited = race_map(fake("ARM_Dev_Child"), (shared, dev))
        self.assertEqual((inherited.visuals_from, inherited.visuals), ("ARM_Fixture_Map", FIXTURE_VISUALS))
        with self.assertRaisesRegex(ValueError, "not in RootTemplates.lsx"):
            race_map(fake("ARM_Dev_Child"), shared)
        # A template in both files is the later file's, as the game loads SharedDev after Shared.
        self.assertEqual(race_map(fake("ARM_Fixture_NoMap"), (shared, dev)).visuals, dev_map)
        with self.assertRaisesRegex(ValueError, "Equipment > Visuals"):
            race_map(fake("ARM_Fixture_NoMap"), shared)
        with self.assertRaisesRegex(ValueError, r"Missing .*absent\.lsx.*reference --root-templates"):
            race_map(MAPPED, (shared, self.root / "absent.lsx"))

    def test_underwear_accessory_has_no_armour_and_draws_in_the_underwear_slot(self):
        manifest = new_manifest("band", "Band", "underwear")
        self.assertEqual((manifest["slot"], SLOTS[manifest["slot"]], manifest["weight"]), ("underwear", "Underwear", 0.1))
        self.assertEqual(manifest["parent_template"], "d40b567d-6b66-447e-8923-2bbd0d7aea00")
        result = stats(manifest)
        self.assertIn('using "ARM_Underwear"', result)
        for field in ("Slot", "ArmorType", "ArmorClass"):
            self.assertNotIn(f'data "{field}"', result)
        manifest["armor_class"] = 1
        with self.assertRaisesRegex(ValueError, "combat"):
            validate(manifest)

    def test_keep_parent_visuals_lists_the_items_visual_then_the_parents(self):
        self.assertNotIn("keep_parent_visuals", self.manifest)       # optional: older manifests stay valid
        self.manifest.update(parent_template=MAPPED, keep_parent_visuals=True)
        validate(self.manifest)
        project = create_project(self.root / "coat", self.manifest)
        mine = {"HUM_M": fake("mine:HUM_M"), "DGB_F": fake("mine:DGB_F")}
        src = write_generated(project, self.manifest, DEP, mine,
                              root_templates=write_root_templates(self.root / "RootTemplates.lsx"))
        template = ET.parse(src / f'Public/AshCourtCoat/RootTemplates/{self.manifest["template_uuid"]}.lsx').getroot()
        visuals, parents = race_maps(template)
        # HUM_M draws its own mesh and both of the parent's; races not fitted keep the parent's; DGB_F, which the
        # parent doesn't list, has only its own.
        self.assertEqual(visuals, [(RACES["HUM_M"], [mine["HUM_M"], *FIXTURE_VISUALS[0][1]]),
                                   (RACES["HUM_F"], list(FIXTURE_VISUALS[1][1])),
                                   (RACES["GTY_F"], list(FIXTURE_VISUALS[2][1])), (RACES["DGB_F"], [mine["DGB_F"]])])
        # DGB_F's redirect to DGB_M becomes "no parent", so the game reads her own visual.
        self.assertEqual(parents, [(RACES["GTY_F"], ZERO), (RACES["DGB_F"], ZERO)])
        for value in ("yes", 1, None):
            self.manifest["keep_parent_visuals"] = value
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "keep_parent_visuals"):
                validate(self.manifest)

    def test_race_map_failures_name_the_problem_and_keep_src(self):
        fixture = write_root_templates(self.root / "RootTemplates.lsx")
        for parent, message in ((fake("ARM_Fixture_Orphan"), "not in"), (fake("unknown"), "Parent template .* not in"),
                                (fake("ARM_Fixture_NoMap"), "Equipment > Visuals"), (fake("CycleA"), "cycle"),
                                (fake("Twice"), "more than once"), (fake("ARM_Fixture_Broken"), "not a GUID")):
            with self.subTest(parent=parent), self.assertRaisesRegex(ValueError, message):
                race_map(parent, fixture)
        project = create_project(self.root / "coat", self.manifest)
        src = write_generated(project, self.manifest, DEP)
        before = sorted(p.relative_to(src) for p in src.rglob("*"))
        with self.assertRaisesRegex(ValueError, r"reference --root-templates"):
            write_generated(project, self.manifest, DEP, {"HUM_F": fake("mine")}, root_templates=self.root / "absent.lsx")
        self.assertEqual(sorted(p.relative_to(src) for p in src.rglob("*")), before)

    def test_meta_uses_local_dependency_and_story(self):
        meta = metadata(self.manifest, DEP)
        dependency = meta.find(".//node[@id='Dependencies']/children/node")
        self.assertEqual(attributes(dependency)["Version64"], DEP["Version64"])
        self.assertEqual(meta.find(".//node[@id='Target']/attribute").get("value"), "Story")
        version = meta.find("version")
        self.assertNotIn("lslib_meta", version.attrib)

    def test_meta_matches_module_info_structure_used_by_game(self):
        meta = metadata(self.manifest, DEP)
        info = meta.find(".//node[@id='ModuleInfo']")
        fields = attributes(info)
        self.assertEqual(fields["NumPlayers"], "4")
        self.assertEqual(fields["PublishHandle"], "0")
        self.assertIn("FileSize", fields)
        self.assertIn("MD5", fields)
        self.assertIsNotNone(info.find("children/node[@id='Scripts']"))
        publish = info.find("children/node[@id='PublishVersion']")
        self.assertEqual(attributes(publish)["Version64"], str(version64(self.manifest["version"])))
        self.assertIsNone(meta.find(".//node[@id='root']/children/node[@id='PublishVersion']"))
        dependency = meta.find(".//node[@id='Dependencies']/children/node")
        self.assertEqual(dependency.find("attribute[@id='UUID']").get("type"), "guid")
        self.assertEqual(attributes(dependency)["PublishHandle"], "0")

    def bundle_fixture(self):
        first = create_project(self.root / "coat", self.manifest)
        second_manifest = new_manifest("shoes", "Shoes", "camp-boots")
        second = create_project(self.root / "shoes", second_manifest)
        bundle = self.root / "pair"
        bundle.mkdir()
        data = {k: self.manifest[k] for k in ("name", "author", "description", "uuid", "version")}
        data.update(module="Pair", projects=["coat", "shoes"])
        (bundle / "bundle.json").write_text(json.dumps(data))
        for p, m in ((first, self.manifest), (second, second_manifest)):
            write_generated(p, m, DEP)
        return bundle, first, second, data

    def test_bundle_has_one_metadata_and_both_items_in_same_module(self):
        bundle, first, second, data = self.bundle_fixture()
        src = assemble(bundle, data, DEP)
        self.assertEqual(len(list(src.glob("Mods/*/meta.lsx"))), 1)
        self.assertEqual({p.name for p in (src / "Public").iterdir()}, {"Pair"})
        armor = (src / "Public/Pair/Stats/Generated/Data/Armor.txt").read_text()
        self.assertIn('new entry "ARM_AshCourtCoat"', armor)
        self.assertIn('new entry "ARM_Shoes"', armor)
        loc = ET.parse(src / "Mods/Pair/Localization/English/english.xml")
        self.assertEqual(len(loc.getroot()), 4)
        required = required_bundle_paths(bundle, data)
        self.assertIn(f'Public/Pair/RootTemplates/{load_manifest(second)["template_uuid"]}.lsf', required)

    def test_bundle_refuses_an_item_both_in_a_container_and_loose_in_the_chest(self):
        bundle, first, second, data = self.bundle_fixture()
        handles = new_manifest("bag", "Bag")
        bag = {"delivery": "container", "name": "Pair Bag", "description": "Coat and shoes.",
               "template_uuid": "1df494fd-e3e5-5c1c-9cb5-6bfa5c1a5b90", "display_handle": handles["display_handle"],
               "description_handle": handles["description_handle"], "items": ["ARM_AshCourtCoat", "ARM_Shoes"]}
        (first / "loot.json").write_text(json.dumps(bag))
        write_generated(first, self.manifest, DEP)
        with self.assertRaisesRegex(ValueError, "ARM_Shoes would be in the chest twice"):
            assemble(bundle, data, DEP)      # the shoes' project has no loot.json: loose in the chest by default
        (second / "loot.json").write_text('{"delivery":"none"}')
        write_generated(second, load_manifest(second), DEP)
        src = assemble(bundle, data, DEP)
        treasure = (src / "Public/Pair/Stats/Generated/TreasureTable.txt").read_text()
        chest = treasure.split('new treasuretable "TT_')[0]
        self.assertEqual(treasure.count('new treasuretable "TUT_Chest_Potions"'), 1)
        self.assertIn('"I_OBJ_', chest)
        self.assertNotIn('"I_ARM_', chest)

    def test_bundle_rewrites_asset_paths_without_resource_id_changes(self):
        bundle, first, second, data = self.bundle_fixture()
        source = first / "src/Public/AshCourtCoat"
        (source / "Content").mkdir()
        (source / "Assets").mkdir()
        (source / "Assets/test.GR2").write_bytes(b"original garment")
        (source / "Content/Visuals.lsx").write_text('<save><attribute id="ID" value="stable-id"/>'
            '<attribute id="SourceFile" value="Public/AshCourtCoat/Assets/test.GR2"/></save>')
        src = assemble(bundle, data, DEP)
        tree = ET.parse(src / "Public/Pair/Content/[PAK]_Pair/AshCourtCoat_Visuals.lsx")
        self.assertEqual(tree.find("attribute[@id='ID']").get("value"), "stable-id")
        self.assertEqual(tree.find("attribute[@id='SourceFile']").get("value"), "Public/Pair/Assets/AshCourtCoat/test.GR2")
        self.assertEqual((src / "Public/Pair/Assets/AshCourtCoat/test.GR2").read_bytes(), b"original garment")

    def toolkit_fixture(self):
        """A module named as the Toolkit names it, a Toolkit workspace and that workspace's own meta.lsx."""
        folder = f"Pair_{self.manifest['uuid']}"
        m = dict(self.manifest, module=folder)
        data = self.root / "Data"
        places = workspace(m, data)
        places["Projects"].mkdir(parents=True)
        (places["Projects"] / "meta.lsx").write_text(
            '<save><region id="MetaData"><node id="root">'
            f'<attribute id="Module" type="LSString" value="{m["uuid"]}" /></node></region></save>')
        toolkit = metadata(dict(m, name="Pair", author="", description="", version=[1, 0, 0, 0]),
                           dict(DEP, MD5="toolkit-md5"))
        info = toolkit.find(".//node[@id='ModuleInfo']")
        publish = info.find("children/node[@id='PublishVersion']/attribute[@id='Version64']")
        publish.set("value", "144255927718626661")
        places["Mods"].mkdir(parents=True)
        ET.ElementTree(toolkit).write(places["Mods"] / "meta.lsx", encoding="utf-8", xml_declaration=True)
        return m, data, places

    def test_toolkit_workspace_needs_the_toolkit_folder(self):
        with self.assertRaisesRegex(ValueError, "Toolkit"):
            workspace(dict(self.manifest, module="Pair"), self.root)
        with self.assertRaisesRegex(ValueError, "Toolkit"):
            workspace(dict(self.manifest, module=f"Pair_{uuid.uuid4()}"), self.root)
        m, data, places = self.toolkit_fixture()
        self.assertEqual(places["Public"], data / "Public" / m["module"])

    def test_toolkit_meta_keeps_the_toolkit_file_with_the_built_identity(self):
        m, data, places = self.toolkit_fixture()
        built = metadata(m, DEP)
        merged = merged_meta(ET.parse(places["Mods"] / "meta.lsx").getroot(), built)
        info = attributes(merged.find(".//node[@id='ModuleInfo']"))
        for field in ("Name", "Author", "Description", "Version64"):
            self.assertEqual(info[field], attributes(built.find(".//node[@id='ModuleInfo']"))[field])
        self.assertEqual(attributes(merged.find(".//node[@id='PublishVersion']"))["Version64"], "144255927718626661")
        self.assertEqual(attributes(merged.find(".//node[@id='ModuleShortDesc']"))["MD5"], "toolkit-md5")
        # A Publish Local raised the Toolkit's build number past the build's: never go back.
        newer = ET.parse(places["Mods"] / "meta.lsx").getroot()
        newer.find(".//node[@id='ModuleInfo']/attribute[@id='Version64']").set("value", str(version64([9, 0, 0, 0])))
        with self.assertRaisesRegex(ValueError, "newer"):
            merged_meta(newer, built)
        extra = dict(DEP, Folder="Other", Name="Other", UUID=str(uuid.uuid4()))
        with self.assertRaisesRegex(ValueError, "dependencies"):
            merged_meta(ET.parse(places["Mods"] / "meta.lsx").getroot(), metadata(m, DEP, [extra]))

    def test_toolkit_plan_copies_what_the_pak_ships_and_reports_extras(self):
        m, data, places = self.toolkit_fixture()
        folder = m["module"]
        pak = {f"Public/{folder}/RootTemplates/{self.manifest['template_uuid']}.lsf": b"template",
               f"Public/{folder}/Stats/Generated/Data/Armor.txt": b"armor",
               f"Public/{folder}/GUI/Pair_Icons.lsx": b"index",
               f"Mods/{folder}/GUI/metadata.lsf": b"metadata",
               f"Localization/English/{folder}.loca": b"loca"}
        def extract(*args):
            scratch = Path(args[args.index("-d") + 1])
            for name, content in pak.items():
                (scratch / name).parent.mkdir(parents=True, exist_ok=True)
                (scratch / name).write_bytes(content)
            ET.ElementTree(metadata(m, DEP)).write(scratch / f"Mods/{folder}/meta.lsx")
        (places["Public"] / "Stats/Generated/Data").mkdir(parents=True)
        (places["Public"] / "Stats/Generated/Data/Armor.txt").write_bytes(b"armor")
        (places["Public"] / "GUI").mkdir()
        (places["Public"] / "GUI/Pair_Icons.lsx").write_bytes(b"older index")
        (places["Public"] / "GUI/Stale_Icons.lsx").write_bytes(b"stale")
        with patch("bg3outfits.toolkit.divine", side_effect=extract):
            copies, extras, meta = plan(m, self.root / "pak.pak", places, self.root / "scratch")
        states = {target.relative_to(data).as_posix(): state for _, target, state in copies}
        self.assertEqual(states, {
            f"Public/{folder}/RootTemplates/{self.manifest['template_uuid']}.lsf": "new",
            f"Public/{folder}/Stats/Generated/Data/Armor.txt": "same",
            f"Public/{folder}/GUI/Pair_Icons.lsx": "changed",
            f"Mods/{folder}/GUI/metadata.lsf": "new"})
        self.assertEqual(extras, [places["Public"] / "GUI/Stale_Icons.lsx"])
        self.assertEqual(attributes(meta.find(".//node[@id='ModuleInfo']"))["Name"], self.manifest["name"])
        pak["Public/Other/stray.txt"] = b"stray"
        with patch("bg3outfits.toolkit.divine", side_effect=extract), self.assertRaisesRegex(ValueError, "Unexpected"):
            plan(m, self.root / "pak.pak", places, self.root / "scratch2")

    def test_publish_logo_is_one_16_9_png_within_modio_limits(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertIsNone(logo_source(project))
        logo = icon_png(project / "art/modio/Coat-logo.png", (640, 360), mode="RGB")
        self.assertEqual(logo_source(project), logo)
        icon_png(project / "art/modio/Coat-logo.png", (1672, 941), mode="RGB")   # Bagception's size
        self.assertEqual(logo_source(project), logo)
        for size, message in (((640, 480), "16:9"), ((480, 270), "512")):
            with self.subTest(size), self.assertRaisesRegex(ValueError, message):
                icon_png(logo, size, mode="RGB")
                logo_source(project)
        icon_png(logo, (640, 360), mode="RGB")
        (project / "art/modio/draft.png").write_bytes(logo.read_bytes())
        with self.assertRaisesRegex(ValueError, "exactly one PNG"):
            logo_source(project)
        (project / "art/modio/draft.png").unlink()
        logo.rename(logo.with_suffix(".jpg"))
        with self.assertRaisesRegex(ValueError, "exactly one PNG"):
            logo_source(project)

    def test_publish_logo_ships_in_the_module_folder(self):
        project = create_project(self.root / "coat", self.manifest)
        logo = icon_png(project / "art/modio/Coat-logo.png", (640, 360), mode="RGB")
        src = write_generated(project, self.manifest, DEP)
        self.assertEqual((src / "Mods/AshCourtCoat/mod_publish_logo.png").read_bytes(), logo.read_bytes())
        clean = logo.read_bytes()
        png_with_metadata(logo)                       # the pak never carries the art's metadata
        src = write_generated(project, self.manifest, DEP)
        self.assertEqual((src / "Mods/AshCourtCoat/mod_publish_logo.png").read_bytes()[:33], clean[:33])
        self.assertNotIn(b"Generation", (src / "Mods/AshCourtCoat/mod_publish_logo.png").read_bytes())
        icon_png(logo, (640, 360), mode="RGB")
        self.assertEqual(logo_path(self.manifest), "Mods/AshCourtCoat/mod_publish_logo.png")
        paths = required_paths(self.manifest, loot_settings(project))
        with patch("bg3outfits.build.package_paths", return_value=paths), self.assertRaisesRegex(ValueError, "mod_publish_logo"):
            verify_pak(self.root / "fake.pak", self.manifest, project=project)
        with patch("bg3outfits.build.package_paths", return_value=paths | {logo_path(self.manifest)}):
            verify_pak(self.root / "fake.pak", self.manifest, project=project)

    def test_bundle_ships_its_own_logo_and_hashes_only_that_art(self):
        bundle, first, second, data = self.bundle_fixture()
        before = source_hash(bundle)
        icon_png(bundle / "art/promo/draft.png", (640, 360), mode="RGB")     # promo drafts never ship
        self.assertEqual(source_hash(bundle), before)
        logo = icon_png(bundle / "art/modio/Pair-logo.png", (640, 360), mode="RGB")
        self.assertNotEqual(source_hash(bundle), before)
        icon_png(first / "art/modio/Coat-logo.png", (1280, 720), mode="RGB")  # a member's own stays with it
        write_generated(first, self.manifest, DEP)
        src = assemble(bundle, load_bundle(bundle), DEP)
        self.assertEqual([p.relative_to(src).as_posix() for p in src.rglob("mod_publish_logo.png")],
                         ["Mods/Pair/mod_publish_logo.png"])
        self.assertEqual((src / "Mods/Pair/mod_publish_logo.png").read_bytes(), logo.read_bytes())
        png_with_metadata(logo)
        src = assemble(bundle, load_bundle(bundle), DEP)
        self.assertNotIn(b"caBX", (src / "Mods/Pair/mod_publish_logo.png").read_bytes())

    def test_strip_metadata_drops_records_and_keeps_pixels_and_colour(self):
        from PIL import Image
        path = png_with_metadata(icon_png(self.root / "art/sheet.png", (64, 48)))
        before = path.read_bytes()
        dropped = strip_file(path, check=True)
        self.assertEqual([name for name, _ in dropped], ["tEXt", "iTXt", "caBX", "eXIf", "tIME"])
        self.assertEqual(path.read_bytes(), before)    # check only reports
        self.assertEqual(strip_file(path), dropped)
        data = path.read_bytes()
        for kept in (b"IHDR", b"iCCP", b"pHYs", b"IDAT", b"IEND"):
            self.assertIn(kept, data)
        for gone in (b"Generation", b"caBX", b"eXIf", b"tIME", b"xmp"):
            self.assertNotIn(gone, data)
        with Image.open(path) as image:
            self.assertEqual(image.size, (64, 48))
        self.assertEqual(strip_file(path), [])         # a clean file is left byte for byte
        self.assertEqual(path.read_bytes(), data)
        self.assertEqual(images([self.root / "art"]), [path])

    def test_strip_metadata_on_jpeg_keeps_icc_and_refuses_a_turned_image(self):
        from PIL import Image
        image = Image.new("RGB", (32, 16), (200, 30, 40))
        exif = Image.Exif()
        exif[0x0131] = "Some Generator 2.0"
        out = io.BytesIO()
        image.save(out, "JPEG", exif=exif, icc_profile=b"\0" * 128, comment=b"made by a tool")
        data = out.getvalue()
        clean, dropped = strip(data, ".jpg")
        self.assertEqual(sorted(name for name, _ in dropped), ["APP1 Exif", "COM"])
        self.assertIn(b"ICC_PROFILE", clean)
        self.assertNotIn(b"Some Generator", clean)
        self.assertNotIn(b"made by a tool", clean)
        with Image.open(io.BytesIO(clean)) as a, Image.open(io.BytesIO(data)) as b:
            self.assertEqual(a.tobytes(), b.tobytes())
        exif[0x0112] = 6
        out = io.BytesIO()
        image.save(out, "JPEG", exif=exif)
        with self.assertRaisesRegex(ValueError, "orientation"):
            strip(out.getvalue(), ".jpg")

    def test_toolkit_plan_gives_the_project_the_logo_as_its_thumbnail(self):
        m, data, places = self.toolkit_fixture()
        folder = m["module"]
        def extract(*args):
            scratch = Path(args[args.index("-d") + 1])
            (scratch / f"Mods/{folder}").mkdir(parents=True, exist_ok=True)
            (scratch / f"Mods/{folder}/mod_publish_logo.png").write_bytes(b"logo")
            ET.ElementTree(metadata(m, DEP)).write(scratch / f"Mods/{folder}/meta.lsx")
        with patch("bg3outfits.toolkit.divine", side_effect=extract):
            copies, extras, meta = plan(m, self.root / "pak.pak", places, self.root / "scratch")
        self.assertEqual({target.relative_to(data).as_posix(): state for _, target, state in copies},
                         {f"Mods/{folder}/mod_publish_logo.png": "new", f"Projects/{folder}/thumbnail.png": "new"})

    def test_bundle_takes_its_toolkit_folder_only_with_its_own_uuid(self):
        bundle, first, second, data = self.bundle_fixture()
        toolkit = f'Pair_{data["uuid"]}'
        data["module"] = toolkit
        (bundle / "bundle.json").write_text(json.dumps(data))
        self.assertEqual(load_bundle(bundle)["module"], toolkit)
        self.assertEqual(content_dir(toolkit), f"Public/{toolkit}/Content/[PAK]_Pair")
        src = assemble(bundle, load_bundle(bundle), DEP)
        self.assertEqual(attributes(ET.parse(src / f"Mods/{toolkit}/meta.lsx").find(".//node[@id='ModuleInfo']"))["Folder"],
                         toolkit)
        self.assertIn(f'Public/{toolkit}/RootTemplates/{self.manifest["template_uuid"]}.lsf',
                      required_bundle_paths(bundle, load_bundle(bundle)))
        for module in (f"Pair_{uuid.uuid4()}", "Pair-Outfit", f"GustavX_{data['uuid']}"):
            with self.subTest(module), self.assertRaisesRegex(ValueError, "bundle"):
                (bundle / "bundle.json").write_text(json.dumps(dict(data, module=module)))
                load_bundle(bundle)

    def test_resource_banks_live_in_a_pak_folder_the_game_loads(self):
        self.assertEqual(content_dir("AshCourtCoat"), "Public/AshCourtCoat/Content/[PAK]_AshCourtCoat")

    def test_bundle_build_and_sync_warn_when_the_description_outgrows_the_modio_summary(self):
        bundle, first, second, data = self.bundle_fixture()
        self.assertEqual(SUMMARY_LIMIT, 250)
        toolkit = f"Pair_{data['uuid']}"
        for count, warned in ((SUMMARY_LIMIT, False), (SUMMARY_LIMIT + 1, True)):
            with self.subTest(count):
                # Characters, not bytes: the accented letter counts once.
                data = dict(data, module=toolkit, description=chr(0xE9) + "x" * (count - 1))
                (bundle / "bundle.json").write_text(json.dumps(data), encoding="utf-8")
                self.assertEqual(len(bundle_warnings(load_bundle(bundle))), int(warned))
                # The build says so on stderr and goes on.
                errors = io.StringIO()
                with (patch("bg3outfits.bundle.installed_dependency", return_value=DEP),
                      patch("bg3outfits.build.build"), contextlib.redirect_stderr(errors)):
                    src = build_bundle(bundle, source_only=True, settings={})
                self.assertTrue((src / f"Mods/{toolkit}/meta.lsx").is_file())
                self.assertEqual("251 characters" in errors.getvalue(), warned)
                if not warned:
                    self.assertEqual(errors.getvalue(), "")
                # So does the Toolkit sync, in its list.
                with (patch("bg3outfits.deploy.verified_build", return_value=(data, bundle / "pair.pak")),
                      patch("bg3outfits.toolkit.config", return_value={"game_dir": str(self.root)}),
                      patch("bg3outfits.toolkit.plan", return_value=([], [], metadata(data, DEP)))):
                    self.assertEqual("251 characters" in sync(bundle), warned)

    def test_bundle_hash_detects_member_changes_and_rejects_escape(self):
        bundle, first, second, data = self.bundle_fixture()
        before = source_hash(bundle)
        (second / "art/source/edit.blend").write_bytes(b"edit")
        self.assertNotEqual(before, source_hash(bundle))
        data["projects"] = ["../outside"]
        (bundle / "bundle.json").write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            members(bundle)

    def collection_fixture(self):
        """Two released outfits (coat + shoes in a bag; a loose hat) gathered by a collection. Each release is the
        outfit's assembled src, as an extracted pak with its resources converted to LSX would be."""
        bundle, first, second, _ = self.bundle_fixture()
        handles = new_manifest("bag", "Bag")
        bag = {"delivery": "container", "name": "Pair Bag", "description": "Coat and shoes.",
               "template_uuid": "1df494fd-e3e5-5c1c-9cb5-6bfa5c1a5b90", "display_handle": handles["display_handle"],
               "description_handle": handles["description_handle"], "items": ["ARM_AshCourtCoat", "ARM_Shoes"]}
        (first / "loot.json").write_text(json.dumps(bag))
        (second / "loot.json").write_text('{"delivery":"none"}')
        hat_manifest = new_manifest("hat", "Hat", "head")
        hat = create_project(self.root / "hat", hat_manifest)
        solo = self.root / "solo"
        solo.mkdir()
        (solo / "bundle.json").write_text(json.dumps(dict(load_bundle(bundle), module="Solo", projects=["hat"],
                                                          uuid=str(uuid.uuid4()))))
        for p in (first, second, hat):
            write_generated(p, load_manifest(p), DEP)
        collection = self.root / "everything"
        collection.mkdir()
        box = new_manifest("box", "Box")
        data = {"module": "Everything", "name": "Everything Outfit", "author": "Tester",
                "description": "Every outfit.", "uuid": str(uuid.uuid4()), "version": [1, 0, 0, 1],
                "bundles": ["pair", "solo"],
                "container": {"name": "Wardrobe", "description": "Every outfit bag.",
                              "template_uuid": str(uuid.uuid4()), "display_handle": box["display_handle"],
                              "description_handle": box["description_handle"]},
                "released": {name: {"version": "1.0.0.1", "pak": f"releases/{name}-1.0.0.1.pak", "sha256": "0" * 64}
                             for name in ("pair", "solo")}}
        (collection / "collection.json").write_text(json.dumps(data))
        return collection, data, first, hat

    def releases(self, *names):
        """Each named outfit's release as the collection reads it: (root, module folder)."""
        found = {}
        for name in names:
            bundle = self.root / name
            m = load_bundle(bundle)
            src = assemble(bundle, m, DEP)
            root = self.root / "build-releases" / name
            shutil.copytree(src, root, ignore=shutil.ignore_patterns(".outfits-generated"))
            found[name] = (root, m["module"])
        return found

    def test_collection_puts_each_released_outfit_bag_in_one_container_and_keeps_identities(self):
        collection, data, first, hat = self.collection_fixture()
        m = load_bundle(collection)
        releases = self.releases("pair", "solo")
        # A mesh and the bank naming it, as a release with its own meshes carries them.
        pair = releases["pair"][0] / "Public/Pair"
        (pair / "Assets/AshCourtCoat").mkdir(parents=True)
        (pair / "Assets/AshCourtCoat/HUM_F_Coat.GR2").write_bytes(b"mesh")
        bank = pair / "Content/[PAK]_Pair/AshCourtCoat_Visuals.lsx"
        bank.parent.mkdir(parents=True)
        bank.write_text('<save><node id="Resource"><attribute id="SourceFile" type="LSString" '
                        'value="Public/Pair/Assets/AshCourtCoat/HUM_F_Coat.GR2" /></node></save>')
        src = assemble_collection(collection, m, DEP, releases)
        public = src / "Public/Everything"
        self.assertEqual((public / "Assets/AshCourtCoat/HUM_F_Coat.GR2").read_bytes(), b"mesh")
        self.assertEqual(len(list(src.glob("Mods/*/meta.lsx"))), 1)
        self.assertEqual({p.name for p in (src / "Public").iterdir()}, {"Everything"})
        # The items and the outfit bag keep their own template UUIDs; the wardrobe has its own.
        for key in (load_manifest(first)["template_uuid"], load_manifest(hat)["template_uuid"],
                    "1df494fd-e3e5-5c1c-9cb5-6bfa5c1a5b90", data["container"]["template_uuid"]):
            self.assertTrue((public / f"RootTemplates/{key}.lsx").is_file(), key)
        # Every resource path names the collection's folder, and each release's banks join its [PAK]_ folder.
        text = "".join(p.read_text(encoding="utf-8") for p in src.rglob("*.lsx"))
        self.assertNotIn("Public/Pair/", text)
        self.assertNotIn("Public/Solo/", text)
        self.assertIn("Public/Everything/Assets/AshCourtCoat/", text)
        self.assertTrue((src / content_dir("Everything") / "AshCourtCoat_Visuals.lsx").is_file())
        wardrobe = attributes(ET.parse(public / f'RootTemplates/{data["container"]["template_uuid"]}.lsx')
                              .find(".//node[@id='GameObjects']"))
        self.assertEqual(wardrobe["Stats"], "OBJ_Everything_CampwearBag")
        objects = (public / "Stats/Generated/Data/Object.txt").read_text()
        self.assertIn('new entry "OBJ_AshCourtCoat_CampwearBag"', objects)
        self.assertIn('new entry "OBJ_Everything_CampwearBag"', objects)
        treasure = (public / "Stats/Generated/TreasureTable.txt").read_text()
        # The chest holds only the wardrobe; the wardrobe holds the bag and the loose hat; the bag its pieces.
        chest = treasure.split('new treasuretable "TT_Everything_CampwearBag"')[0]
        self.assertEqual(chest.count("object category"), 1)
        self.assertIn('"I_OBJ_Everything_CampwearBag"', chest)
        self.assertEqual(treasure.count('new treasuretable "TUT_Chest_Potions"'), 1)
        wardrobe_table = treasure.split('new treasuretable "TT_Everything_CampwearBag"')[1].split("new treasuretable")[0]
        self.assertIn('"I_OBJ_AshCourtCoat_CampwearBag"', wardrobe_table)
        self.assertIn('"I_ARM_Hat"', wardrobe_table)
        bag_table_text = treasure.split('new treasuretable "TT_AshCourtCoat_CampwearBag"')[1]
        self.assertIn('"I_ARM_AshCourtCoat"', bag_table_text)
        self.assertIn('"I_ARM_Shoes"', bag_table_text)
        loc = {n.get("contentuid"): n.text for n in ET.parse(src / "Mods/Everything/Localization/English/english.xml").getroot()}
        self.assertEqual(loc[data["container"]["display_handle"]], "Wardrobe")
        self.assertEqual(loc[load_manifest(first)["display_handle"]], load_manifest(first)["name"])
        with self.assertRaisesRegex(ValueError, "from its releases"):
            assemble(collection, m, DEP)

    @staticmethod
    def dds(size, fourcc=b"DXT1", dxgi=None, mips=None):
        """A block-compressed DDS whose every mip level is filled with its own index, so a level can be recognised."""
        block = 8 if (fourcc == b"DXT1" or dxgi in (71, 72)) else 16
        mips = mips or size.bit_length()
        header = bytearray(128)
        header[:4] = b"DDS "
        struct.pack_into("<IIIIII", header, 4, 124, 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000, size, size,
                         level_size(size, size, block), 0)
        struct.pack_into("<I", header, 28, mips)
        struct.pack_into("<II", header, 76, 32, 0x4)
        header[84:88] = b"DX10" if dxgi else fourcc
        if dxgi:
            header += struct.pack("<IIIII", dxgi, 3, 0, 1, 0)
        body = b"".join(bytes([i]) * level_size(max(size >> i, 1), max(size >> i, 1), block) for i in range(mips))
        return bytes(header) + body

    def test_cap_texture_keeps_the_fitting_mip_levels_byte_for_byte(self):
        for fourcc, dxgi in ((b"DXT1", None), (b"DXT5", None), (b"DX10", 78)):
            with self.subTest(fourcc=fourcc, dxgi=dxgi):
                path = self.root / "t.dds"
                original = self.dds(1024, fourcc, dxgi)
                path.write_bytes(original)
                self.assertTrue(cap_texture(path, 256))
                data = path.read_bytes()
                width, height, mips, block, offset = texture_info(data)
                self.assertEqual((width, height, mips), (256, 256, 9))
                self.assertEqual(struct.unpack_from("<I", data, 20)[0], level_size(256, 256, block))
                self.assertEqual(data[offset:], b"".join(bytes([i]) * level_size(1024 >> i, 1024 >> i, block)
                                                         for i in range(2, 11)))
                self.assertEqual(data[offset - (20 if dxgi else 0):offset], original[128:offset] if dxgi else b"")
                self.assertFalse(cap_texture(path, 256))           # already fits: untouched
                self.assertEqual(path.read_bytes(), data)
        path.write_bytes(self.dds(1024, mips=1))
        with self.assertRaisesRegex(ValueError, "no level fits"):
            cap_texture(path, 256)
        raw = bytearray(self.dds(512))
        struct.pack_into("<I", raw, 80, 0x40)                       # uncompressed RGB
        path.write_bytes(bytes(raw))
        with self.assertRaisesRegex(ValueError, "uncompressed"):
            cap_texture(path, 256)

    def test_collection_max_texture_caps_public_textures_only(self):
        collection, data, _, _ = self.collection_fixture()
        for bad in (2000, 128, True, "2048"):
            (collection / "collection.json").write_text(json.dumps(dict(data, max_texture=bad)))
            with self.subTest(max_texture=bad), self.assertRaisesRegex(ValueError, "max_texture"):
                load_bundle(collection)
        (collection / "collection.json").write_text(json.dumps(dict(data, max_texture=256)))
        m = load_bundle(collection)
        releases = self.releases("pair", "solo")
        pair = releases["pair"][0]
        (pair / "Public/Pair/Assets/AshCourtCoat").mkdir(parents=True)
        (pair / "Public/Pair/Assets/AshCourtCoat/HUM_F_BM.DDS").write_bytes(self.dds(1024, b"DX10", 78))
        (pair / "Public/Pair/Assets/AshCourtCoat/HUM_F_NM.DDS").write_bytes(self.dds(256, b"DXT5"))
        icons = pair / "Mods/Pair/GUI/Assets/Tooltips/Icons"
        icons.mkdir(parents=True, exist_ok=True)
        (icons / "Big.DDS").write_bytes(self.dds(512, mips=1))
        src = assemble_collection(collection, m, DEP, releases)
        public = src / "Public/Everything/Assets/AshCourtCoat"
        self.assertEqual(texture_info((public / "HUM_F_BM.DDS").read_bytes())[:3], (256, 256, 9))
        self.assertEqual((public / "HUM_F_NM.DDS").read_bytes(), self.dds(256, b"DXT5"))
        self.assertEqual((src / "Mods/Everything/GUI/Assets/Tooltips/Icons/Big.DDS").read_bytes(), self.dds(512, mips=1))

    def test_collection_takes_the_release_not_the_outfits_current_source(self):
        collection, data, first, _ = self.collection_fixture()
        releases = self.releases("pair", "solo")
        # Work after the release (a renamed coat) stays out of the collection until its next release.
        (first / "outfit.json").write_text(json.dumps(dict(load_manifest(first), name="Renamed Coat")))
        src = assemble_collection(collection, load_bundle(collection), DEP, releases)
        loc = {n.get("contentuid"): n.text for n in ET.parse(src / "Mods/Everything/Localization/English/english.xml").getroot()}
        self.assertEqual(loc[load_manifest(first)["display_handle"]], self.manifest["name"])
        # Its hash follows its manifest (where each release's pak is pinned) and its own art, not the outfits.
        before = source_hash(collection)
        (first / "art/source/edit.blend").write_bytes(b"edit")
        self.assertEqual(before, source_hash(collection))
        released = dict(data["released"], pair={"version": "1.0.0.2", "pak": "releases/pair-1.0.0.2.pak",
                                                 "sha256": "1" * 64})
        (collection / "collection.json").write_text(json.dumps(dict(data, released=released)))
        self.assertNotEqual(before, source_hash(collection))

    def test_collection_refuses_bad_records_shared_items_and_two_manifests(self):
        collection, data, _, _ = self.collection_fixture()
        released = data["released"]
        for bad in ({"pair": released["pair"]}, dict(released, extra=released["pair"]),
                    dict(released, pair=dict(released["pair"], version="1.0")),
                    dict(released, pair=dict(released["pair"], sha256="abc")),
                    dict(released, pair=dict(released["pair"], pak="../pair.pak")),
                    dict(released, pair=dict(released["pair"], extra=1))):
            (collection / "collection.json").write_text(json.dumps(dict(data, released=bad)))
            with self.subTest(released=bad), self.assertRaises(ValueError):
                load_bundle(collection)
        for bundles in (["pair", "pair"], ["everything"]):
            (collection / "collection.json").write_text(json.dumps(dict(data, bundles=bundles)))
            with self.subTest(bundles=bundles), self.assertRaises(ValueError):
                load_bundle(collection)
        (collection / "collection.json").write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "missing"):
            release_paks(collection, load_bundle(collection))
        (collection / "releases").mkdir()
        for name in ("pair", "solo"):
            (collection / f"releases/{name}-1.0.0.1.pak").write_bytes(b"not the recorded pak")
        with self.assertRaisesRegex(ValueError, "not the pak recorded"):
            release_paks(collection, load_bundle(collection))
        # Two releases carrying the same item collide.
        twin = self.root / "twin"
        twin.mkdir()
        (twin / "bundle.json").write_text(json.dumps(dict(load_bundle(self.root / "pair"), module="Twin",
                                                          uuid=str(uuid.uuid4()))))
        released = dict(released, twin=dict(released["pair"], pak="releases/twin-1.0.0.1.pak"))
        (collection / "collection.json").write_text(json.dumps(dict(data, bundles=["pair", "twin"],
                                                                    released={k: released[k] for k in ("pair", "twin")})))
        with self.assertRaisesRegex(ValueError, "collision"):
            assemble_collection(collection, load_bundle(collection), DEP, self.releases("pair", "twin"))
        (collection / "collection.json").write_text(json.dumps(data))
        (collection / "bundle.json").write_text("{}")
        with self.assertRaises(ValueError):
            load_bundle(collection)

    def test_made_before_lists_released_builds_the_table_does_not_cover(self):
        from bg3outfits.madebefore import covered, owed, notice
        collection = self.root / "pack"
        collection.mkdir()
        (collection / "collection.json").write_text(json.dumps({"released": {
            "tee": {"version": "1.0.0.4"}, "boots": {"version": "1.0.0.9"}}}))
        table = self.root / "made-before.md"
        self.assertEqual(owed(collection, table), [("tee", "1.0.0.4"), ("boots", "1.0.0.9")])
        table.write_text("# Made before\n\n- tee 1.0.0.4\n\n## Releases covered\n\nText.\n\n- tee 1.0.0.3\n"
                         "- `boots 1.0.0.9`: boots only\n\n## Later\n\n- tee 1.0.0.4\n", encoding="utf-8")
        self.assertEqual(covered(table), {("tee", "1.0.0.3"), ("boots", "1.0.0.9")})
        self.assertEqual(owed(collection, table), [("tee", "1.0.0.4")])
        self.assertIn("tee 1.0.0.4", notice(owed(collection, table)))

    def test_made_before_checks_every_piece_has_a_route_against_the_table(self):
        from bg3outfits.madebefore import route_faults
        table = self.root / "made-before.md"
        table.write_text("## Close knit tops\n\n| Piece | Outfit | Script(s) |\n| --- | --- | --- |\n"
                         "| Tee | Y2K | `tools/create_y2k_tee.py` |\n\n## Capes\n\n## Releases covered\n\n- y2k 1.0.0.23\n",
                         encoding="utf-8")
        pieces = self.root / "pieces.json"

        def faults(**routes):
            pieces.write_text(json.dumps({"pieces": {name: ({"route": route} if route else {})
                                                     for name, route in routes.items()}}))
            return route_faults(pieces, table)

        tops = "Close knit tops"
        self.assertEqual(faults(tee={"by": "ours", "kind": tops, "from": "tools/create_y2k_tee.py"},
                                band={"by": "with", "from": "tee"},
                                cape={"by": "md", "kind": "Capes"},
                                vest={"by": "cut", "kind": tops, "from": "HUM_F_CLT_Shirt_D",
                                      "why_not_ours": "woven, with a collar"}), [])
        self.assertEqual(len(faults(tee=None)), 1)
        self.assertEqual(len(faults(tee={"by": "ours", "kind": tops, "from": "tools/create_other.py"})), 1)
        self.assertEqual(len(faults(tee={"by": "md", "kind": tops})), 1)
        self.assertEqual(len(faults(tee={"by": "cut", "kind": "Capes"})), 1)
        self.assertEqual(len(faults(tee={"by": "ours", "kind": "Releases covered", "from": "x"})), 1)
        self.assertEqual(len(faults(band={"by": "with", "from": "band"})), 1)

    def test_pack_release_keeps_the_released_pak_and_checks_it_is_the_outfit(self):
        collection, data, _, _ = self.collection_fixture()
        create_project(self.root / "cape", new_manifest("cape", "Cape"))
        extra = self.root / "extra"
        extra.mkdir()
        own = dict(load_bundle(self.root / "pair"), module="Extra", projects=["cape"], uuid=str(uuid.uuid4()))
        (extra / "bundle.json").write_text(json.dumps(own))
        pak = self.root / "Extra.pak"
        pak.write_bytes(b"released extra")
        meta = ("Extra", own["uuid"], version64([1, 0, 0, 4]))
        with patch("bg3outfits.bundle.release_meta", return_value=meta):
            record = record_release(collection, "extra", "1.0.0.4", pak)
            m = load_bundle(collection)
            self.assertEqual(m["bundles"], ["pair", "solo", "extra"])
            self.assertEqual(record, {"version": "1.0.0.4", "pak": "releases/extra-1.0.0.4.pak",
                                      "sha256": hashlib.sha256(b"released extra").hexdigest()})
            self.assertEqual((collection / record["pak"]).read_bytes(), b"released extra")
            before = (collection / "collection.json").read_text()
            for bundle, version in (("extra", "next"), ("extra", "1.0.0.5"), ("cape", "1.0.0.4"),
                                    ("missing", "1.0.0.4")):
                with self.subTest(bundle=bundle, version=version), self.assertRaises(ValueError):
                    record_release(collection, bundle, version, pak)
            pak.write_bytes(b"another build")
            with self.assertRaisesRegex(ValueError, "different pak"):
                record_release(collection, "extra", "1.0.0.4", pak)
            self.assertEqual((collection / "collection.json").read_text(), before)
        with patch("bg3outfits.bundle.release_meta", return_value=("Extra", str(uuid.uuid4()), meta[2])):
            with self.assertRaisesRegex(ValueError, "module"):
                record_release(collection, "extra", "1.0.0.4", pak)
        with self.assertRaisesRegex(ValueError, "not a collection"):
            record_release(self.root / "pair", "extra", "1.0.0.4", pak)

    def test_collection_container_takes_its_own_framed_icon(self):
        collection, data, _, _ = self.collection_fixture()
        releases = self.releases("pair", "solo")
        data["container"]["icon_frame"] = "#CE84A2"
        (collection / "collection.json").write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "no icon"):
            assemble_collection(collection, load_bundle(collection), DEP, releases)
        before = source_hash(collection)
        icon_png(collection / "art/container-icon/Wardrobe.png")
        self.assertNotEqual(before, source_hash(collection))
        m = load_bundle(collection)
        with patch("bg3outfits.icons.write_dds", side_effect=fake_dds):
            src = assemble_collection(collection, m, DEP, releases)
        name = "Item_LOOT_Everything_Bag"
        self.assertLessEqual(icon_files(m, names=[name]), staged(src))
        box = src / f'Public/Everything/RootTemplates/{data["container"]["template_uuid"]}.lsx'
        self.assertEqual(attributes(ET.parse(box).find(".//node[@id='GameObjects']"))["Icon"], name)
        keys = {attributes(o)["MapKey"] for o in ET.parse(src / "Mods/Everything/GUI/metadata.lsx").iter("node")
                if o.get("id") == "Object"}
        self.assertIn(f"Assets/Tooltips/ItemIcons/{name}.png", keys)
        data["container"]["icon_frame"] = "pink"
        (collection / "collection.json").write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "icon_frame"):
            load_bundle(collection)

    def test_collection_in_a_toolkit_folder_keeps_the_uuid_out_of_stats_names(self):
        collection, data, _, _ = self.collection_fixture()
        data["module"] = "Everything_" + data["uuid"]
        (collection / "collection.json").write_text(json.dumps(data))
        m = load_bundle(collection)
        src = assemble_collection(collection, m, DEP, self.releases("pair", "solo"))
        objects = (src / f'Public/{m["module"]}/Stats/Generated/Data/Object.txt').read_text()
        self.assertIn('new entry "OBJ_Everything_CampwearBag"', objects)
        treasure = (src / f'Public/{m["module"]}/Stats/Generated/TreasureTable.txt').read_text()
        self.assertIn('new treasuretable "TT_Everything_CampwearBag"', treasure)
        self.assertNotIn(data["uuid"], objects + treasure)

    def test_pose_checks_take_the_loops_of_every_animation_set_that_wears_the_mesh(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
        import anim_poses
        self.assertEqual(anim_poses.motion_sets("HUM_F"), ("HUM_F", "ELF_F"))
        self.assertEqual(anim_poses.motion_sets("GNO_F"), ("GNO_F",))
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            for rig in ("HUM_F", "ELF_F"):
                for name in ("IDLE_Still_Peace_01", "LOCO_Run_F_Peace_01"):
                    (folder / f"{rig}_Rig_DFLT_{name}.dae").write_text("", encoding="utf-8")
            found = anim_poses.loop_files("HUM_F", ["idle", "run", "jump"], folder=folder)
            self.assertEqual([row[0] for row in found], ["idle", "run", "ELF_F:idle", "ELF_F:run"])
            (folder / "ELF_F_Rig_DFLT_LOCO_Run_F_Peace_01.dae").unlink()
            with self.assertRaisesRegex(FileNotFoundError, "ELF_F_Rig_DFLT_LOCO_Run_F_Peace_01"):
                anim_poses.loop_files("HUM_F", ["idle", "run"], folder=folder)

    def test_garment_review_is_due_until_filled_in_and_stamped_and_again_when_the_mesh_changes(self):
        from bg3outfits import audit
        project = self.root / "reviewed"
        (project / "art/mesh").mkdir(parents=True)
        self.assertEqual(audit.problems(project), [])               # no mesh of its own: nothing to review
        mesh = project / "art/mesh/HUM_F.glb"
        mesh.write_bytes(b"one")
        self.assertIn("no garment review", audit.problems(project)[0])
        path = audit.new(project, "Reviewed")
        with self.assertRaisesRegex(ValueError, "not finished"):
            audit.stamp(project)
        path.write_text(path.read_text(encoding="utf-8").replace("TODO", "answered"), encoding="utf-8")
        self.assertEqual(audit.problems(project), ["HUM_F.glb is not stamped"])
        audit.stamp(project)
        self.assertEqual(audit.problems(project), [])
        audit.stamp(project)                                        # stamping twice keeps one stamp
        self.assertEqual(path.read_text(encoding="utf-8").count("audited-meshes"), 1)
        mesh.write_bytes(b"two")
        self.assertEqual(audit.problems(project), ["HUM_F.glb changed since the review was stamped"])
        self.assertIn("reviewed: ", audit.report(project)[0])

    def test_retiring_companion_preserves_unrelated_profile_entries(self):
        profile = ET.fromstring('<save><node id="Mods"><children><node id="ModuleShortDesc">'
            '<attribute id="UUID" value="retired"/></node><node id="ModuleShortDesc">'
            '<attribute id="UUID" value="keep"/></node></children></node><node id="ModOrder"><children>'
            '<node id="Module"><attribute id="UUID" value="retired"/></node>'
            '<node id="Module"><attribute id="UUID" value="keep"/></node></children></node></save>')
        disable_profile(profile, "retired")
        for parent in profile.findall(".//children"):
            self.assertEqual([attributes(n)["UUID"] for n in parent], ["keep"])

    def test_renamed_module_retires_its_old_pak_only(self):
        uuid_ = self.manifest["uuid"]
        entry = ('<node id="ModuleShortDesc"><attribute id="UUID" type="guid" value="{}" />'
                 '<attribute id="Folder" type="LSString" value="{}" /></node>')
        profile = ET.fromstring('<save><node id="Mods"><children>' + entry.format(uuid_.upper(), "OldName")
                                + entry.format("other-mod", "OtherMod") + '</children></node></save>')
        mod_dir = self.root / "Mods"
        mod_dir.mkdir()
        for name in ("OldName", "OtherMod", self.manifest["module"]):
            (mod_dir / f"{name}.pak").write_bytes(b"pak")
        self.assertEqual(renamed_paks(profile, self.manifest, mod_dir),
                         [(mod_dir / "OldName.pak", {"module": "OldName", "uuid": uuid_})])
        same = ET.fromstring('<save><node id="Mods"><children>' + entry.format(uuid_, self.manifest["module"])
                             + '</children></node></save>')
        self.assertEqual(renamed_paks(same, self.manifest, mod_dir), [])
        (mod_dir / "OldName.pak").unlink()
        self.assertEqual(renamed_paks(profile, self.manifest, mod_dir), [])
        escape = ET.fromstring('<save><node id="Mods"><children>' + entry.format(uuid_, "../Escape")
                               + '</children></node></save>')
        with self.assertRaises(ValueError):
            renamed_paks(escape, self.manifest, mod_dir)

    def test_generator_rewrites_only_owned_src(self):
        project = create_project(self.root / "coat", self.manifest)
        art = project / "art/source/design.blend"
        art.write_bytes(b"authored source")
        src = write_generated(project, self.manifest, DEP)
        (src / "stale.txt").write_text("stale")
        write_generated(project, self.manifest, DEP)
        self.assertFalse((src / "stale.txt").exists())
        self.assertEqual(art.read_bytes(), b"authored source")
        self.assertEqual((src / "Mods/AshCourtCoat/Localization/English/english.xml").read_bytes(),
                         (src / "Localization/English/AshCourtCoat.xml").read_bytes())

    def test_generator_protects_unowned_src(self):
        (self.root / "src").mkdir()
        authored = self.root / "src/authored.txt"
        authored.write_text("keep me")
        with self.assertRaisesRegex(ValueError, "without .outfits-generated"):
            write_generated(self.root, self.manifest, DEP)
        self.assertEqual(authored.read_text(), "keep me")

    def test_profile_update_is_idempotent_and_preserves_existing_mods(self):
        profile = ET.fromstring('<save><region id="ModuleSettings"><node id="root"><children>'
            '<node id="Mods"><children><node id="ModuleShortDesc">'
            '<attribute id="UUID" type="guid" value="other-mod" />'
            '<attribute id="Folder" type="LSString" value="OtherMod" /></node></children></node>'
            '<node id="ModOrder"><children><node id="Module"><attribute id="UUID" '
            'type="guid" value="other-mod" /></node></children></node></children></node></region></save>')
        enable_profile(profile, self.manifest)
        self.manifest["version"][3] = 2
        enable_profile(profile, self.manifest)
        mods = profile.findall(".//node[@id='ModuleShortDesc']")
        self.assertEqual(len(mods), 2)
        self.assertEqual(attributes(mods[0])["Folder"], "OtherMod")
        self.assertEqual(attributes(mods[1])["Version64"], "36028797018963970")
        order = profile.findall(".//node[@id='ModOrder']/children/node")
        self.assertEqual(len(order), 2)
        self.assertEqual(attributes(order[1])["UUID"], self.manifest["uuid"])
        self.assertEqual(mods[1].find("attribute[@id='UUID']").get("type"), "guid")

    def test_cannot_enable_a_broken_profile(self):
        with self.assertRaises(ValueError):
            enable_profile(ET.fromstring("<save/>"), self.manifest)

    def test_dependency_must_come_from_profile(self):
        profile = self.root / "modsettings.lsx"
        with self.assertRaises(ValueError):
            gustav_dependency(str(self.root))
        profile.write_text('<save><node id="ModuleShortDesc">' + ''.join(
            f'<attribute id="{k}" value="{v}"/>' for k,v in DEP.items()) + '</node></save>')
        self.assertEqual(gustav_dependency(str(self.root))["Version64"], DEP["Version64"])

    def test_mesh_requirements_and_ambiguous_sources(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertEqual(meshes(project, self.manifest), {})
        (project / "art/mesh/HUM_F.glb").touch()
        with self.assertRaisesRegex(ValueError, "HUM_M"):
            meshes(project, self.manifest)
        (project / "art/mesh/HUM_M.gr2").touch()
        self.assertEqual(set(meshes(project, self.manifest)), {"HUM_F", "HUM_M"})
        (project / "art/mesh/HUM_F.gr2").touch()
        with self.assertRaisesRegex(ValueError, "one source"):
            meshes(project, self.manifest)

    def test_texture_fallback_prefers_body_and_rejects_ambiguity(self):
        project = create_project(self.root / "coat", self.manifest)
        shared = project / "art/textures/BM.png"
        shared.touch()
        self.assertEqual(texture_source(project, "HUM_F", "BM"), shared)
        specific = project / "art/textures/HUM_F_BM.tga"
        specific.touch()
        self.assertEqual(texture_source(project, "HUM_F", "BM"), specific)
        (project / "art/textures/HUM_F_BM.png").touch()
        with self.assertRaises(ValueError):
            texture_source(project, "HUM_F", "BM")

    def test_bodies_that_read_one_texture_share_its_dds_and_resource(self):
        """A body refitted on the same UV layout (Derethee's Body Type 3) adds no texture to the pak: one DDS and
        one TextureBank resource per texture file, named after the first body; a body's own map stays its own."""
        from PIL import Image
        self.manifest["bodies"] = ["HUM_F", "HUM_FS"]
        project = create_project(self.root / "coat", self.manifest)
        for name in ("BM", "NM", "PM", "HUM_FS_PM"):
            Image.new("RGBA", (8, 8)).save(project / f"art/textures/{name}.png")
        for body in self.manifest["bodies"]:
            (project / f"art/mesh/{body}.glb").write_bytes(b"glb")

        def divine(*args):
            target = Path(args[args.index("-d") + 1])
            if args[args.index("-o") + 1] == "gr2":
                target.write_bytes(b"gr2")
                return
            target.write_text(json.dumps({
                "meshes": [{"name": "Body", "primitives": [{"attributes": {"POSITION": 0, "JOINTS_0": 1, "WEIGHTS_0": 2}}]}],
                "accessors": [{"min": [0, 0, 0], "max": [1, 1, 1]}, {}, {}], "skins": [{}], "nodes": [],
                "scenes": [{"extensions": {"EXT_lslib_profile": {"ModelName": "Rig"}}}]}), encoding="utf-8")

        def texconv(command):
            texture = Path(command[-1])
            with Image.open(texture) as image:
                fake_dds(image, Path(command[command.index("-o") + 1]) / (texture.stem + ".DDS"), None, None)

        src, scratch = self.root / "src", self.root / "scratch"
        scratch.mkdir()
        with patch("bg3outfits.assets.divine", side_effect=divine), patch("bg3outfits.assets.run", side_effect=texconv),                 patch("bg3outfits.assets.check_bound") as bound:
            build_assets(project, self.manifest, src, scratch, meshes(project, self.manifest))
        self.assertEqual([c.args[2] for c in bound.call_args_list], ["HUM_F", "HUM_FS"])
        module = self.manifest["module"]
        self.assertEqual(sorted(p.name for p in (src / f"Public/{module}/Assets").glob("*.DDS")),
                         ["HUM_FS_PM.DDS", "HUM_F_BM.DDS", "HUM_F_NM.DDS", "HUM_F_PM.DDS"])
        content = src / content_dir(module)
        textures = {attributes(r)["Name"]: attributes(r)["ID"]
                    for r in ET.parse(content / "Textures.lsx").iter("node") if r.get("id") == "Resource"}
        self.assertEqual(textures, {f"{body}_{kind}": asset_uuid(self.manifest, f"texture:{body}:{kind}")
                                    for body, kind in (("HUM_F", "BM"), ("HUM_F", "NM"), ("HUM_F", "PM"),
                                                       ("HUM_FS", "PM"))})
        used = {attributes(r)["Name"]: {attributes(t)["ParameterName"]: attributes(t)["ID"]
                                        for t in r.findall("children/node[@id='Texture2DParameters']")}
                for r in ET.parse(content / "Materials.lsx").iter("node") if r.get("id") == "Resource"}
        shared = {"basecolor": textures["HUM_F_BM"], "normalmap": textures["HUM_F_NM"]}
        self.assertEqual(used, {f"HUM_F_ARM_{module}_Body_Material": {**shared, "physicalmap": textures["HUM_F_PM"]},
                                f"HUM_FS_ARM_{module}_Body_Material": {**shared, "physicalmap": textures["HUM_FS_PM"]}})

    def test_a_body_may_set_its_own_mask_slots_and_colours(self):
        """Two garments in one item, cut for different bodies (the Harlequin Costume: Body Type 1's bodysuit, Body Type
        2's suit, 2026-12-10): material.json "bodies" gives one body's visual its own mask slots and its material its
        own colours; the item's one dye preset holds every body's channels."""
        from PIL import Image
        self.manifest["bodies"] = ["HUM_F", "HUM_M"]
        project = create_project(self.root / "coat", self.manifest)
        for name in ("BM", "NM", "PM", "HUM_M_BM", "HUM_M_NM", "HUM_M_PM"):
            Image.new("RGBA", (8, 8)).save(project / f"art/textures/{name}.png")
        for body in self.manifest["bodies"]:
            (project / f"art/mesh/{body}.glb").write_bytes(b"glb")
        (project / "art/material.json").write_text(json.dumps({
            "mask_slots": ["Underwear_Bra"], "colors": {"Cloth_Primary": [0.5, 0.2, 0.3], "Cloth_Tertiary": [1, 1, 1]},
            "bodies": {"HUM_M": {"mask_slots": ["Torso", "Thighs"],
                                 "colors": {"Cloth_Primary": [0.5, 0.2, 0.3], "Custom_1": [0.1, 0.1, 0.1]}}}}))

        def divine(*args):
            target = Path(args[args.index("-d") + 1])
            if args[args.index("-o") + 1] == "gr2":
                target.write_bytes(b"gr2")
                return
            target.write_text(json.dumps({
                "meshes": [{"name": "Body", "primitives": [{"attributes": {"POSITION": 0, "JOINTS_0": 1, "WEIGHTS_0": 2}}]}],
                "accessors": [{"min": [0, 0, 0], "max": [1, 1, 1]}, {}, {}], "skins": [{}], "nodes": [],
                "scenes": [{"extensions": {"EXT_lslib_profile": {"ModelName": "Rig"}}}]}), encoding="utf-8")

        def texconv(command):
            texture = Path(command[-1])
            with Image.open(texture) as image:
                fake_dds(image, Path(command[command.index("-o") + 1]) / (texture.stem + ".DDS"), None, None)

        src, scratch = self.root / "src", self.root / "scratch"
        scratch.mkdir()
        with patch("bg3outfits.assets.divine", side_effect=divine), patch("bg3outfits.assets.run", side_effect=texconv), \
                patch("bg3outfits.assets.check_bound"):
            build_assets(project, self.manifest, src, scratch, meshes(project, self.manifest))
        module = self.manifest["module"]
        content = src / content_dir(module)
        visuals = {attributes(r)["Name"]: [attributes(s)["Object"] for s in r.findall("children/node[@id='VertexColorMaskSlots']")]
                   for r in ET.parse(content / "Visuals.lsx").iter("node") if r.get("id") == "Resource"}
        self.assertEqual(visuals, {f"HUM_F_ARM_{module}_Body": ["Underwear_Bra"],
                                   f"HUM_M_ARM_{module}_Body": ["Torso", "Thighs"]})
        bank = ET.parse(content / "Materials.lsx")
        colours = {attributes(r)["Name"]: {attributes(v)["ParameterName"] for v in r.findall("children/node[@id='Vector3Parameters']")}
                   for r in bank.iter("node") if r.get("id") == "Resource" and attributes(r).get("SourceFile")}
        self.assertEqual(colours, {f"HUM_F_ARM_{module}_Body_Material": {"Cloth_Primary", "Cloth_Tertiary"},
                                   f"HUM_M_ARM_{module}_Body_Material": {"Cloth_Primary", "Custom_1"}})
        textures = {attributes(r)["Name"]: {attributes(t)["ParameterName"]: attributes(t)["ID"]
                                            for t in r.findall("children/node[@id='Texture2DParameters']")}
                    for r in bank.iter("node") if r.get("id") == "Resource" and attributes(r).get("SourceFile")}
        for body in ("HUM_F", "HUM_M"):              # each body on its own maps
            self.assertEqual(textures[f"{body}_ARM_{module}_Body_Material"]["basecolor"],
                             asset_uuid(self.manifest, f"texture:{body}:BM"))
        preset = next(r for r in bank.iter("node") if r.get("id") == "Resource" and not attributes(r).get("SourceFile"))
        self.assertEqual({attributes(v)["Parameter"] for v in preset.iter("node") if v.get("id") == "Vector3Parameters"},
                         {"Cloth_Primary", "Cloth_Tertiary", "Custom_1"})

    def test_per_body_material_settings_validate_and_refuse_two_defaults_for_one_channel(self):
        from bg3outfits.material import for_body, dye_colors
        project = create_project(self.root / "coat", self.manifest)
        path = project / "art/material.json"
        self.assertEqual(material_settings(project)["bodies"], {})
        path.write_text(json.dumps({"mask_slots": ["feet", "shins"], "colors": {"Metal_Primary": [1, 0.6, 0.2]},
                                    "bodies": {"HUM_M": {"mask_slots": ["feet"]}}}))
        data = material_settings(project)
        self.assertEqual(for_body(data, "HUM_M")["mask_slots"], ["feet"])
        self.assertEqual(for_body(data, "HUM_M")["colors"], {"Metal_Primary": [1, 0.6, 0.2]})     # not set: the item's
        self.assertEqual(for_body(data, "HUM_F")["mask_slots"], ["feet", "shins"])
        path.write_text(json.dumps({"mask_slots": ["feet"], "bodies": {"HUM_F": {"mask_slots": ["knees"]}}}))
        self.assertEqual(for_body(material_settings(project), "TIF_F")["mask_slots"], ["knees"])   # a twin: its base's
        path.write_text(json.dumps({"colors": {"Cloth_Primary": [1, 0, 0]},
                                    "bodies": {"HUM_M": {"colors": {"Leather_Tertiary": [0, 0, 1]}}},
                                    "locked_colors": ["Leather_Tertiary"]}))
        self.assertEqual(set(dye_colors(material_settings(project))), {"Cloth_Primary", "Leather_Tertiary"})
        for label, bodies, message in (
                ("clash", {"HUM_M": {"colors": {"Cloth_Primary": [0, 1, 0]}}}, "two default colours"),
                ("unknown body", {"ELF_Q": {"mask_slots": []}}, "not a supported body"),
                ("shared field", {"HUM_M": {"shader": "CHAR_BASE"}}, "may set only"),
                ("empty", {"HUM_M": {}}, "may set only"),
                ("bad slot", {"HUM_M": {"mask_slots": ["torso"]}}, "mask slot"),
                ("bad colour", {"HUM_M": {"colors": {"Color01": [1, 0, 0]}}}, "colour parameter")):
            with self.subTest(label), self.assertRaisesRegex(ValueError, message):
                path.write_text(json.dumps({"colors": {"Cloth_Primary": [1, 0, 0]}, "bodies": bodies}))
                material_settings(project)

    def test_a_body_may_keep_its_own_garment_review(self):
        from bg3outfits import audit
        project = self.root / "reviewed"
        (project / "art/mesh").mkdir(parents=True)
        (project / "art/mesh/HUM_F.glb").write_bytes(b"female")
        male = project / "art/mesh/HUM_M.glb"
        male.write_bytes(b"male")
        main = audit.new(project, "Reviewed")
        main.write_text(main.read_text(encoding="utf-8").replace("TODO", "answered"), encoding="utf-8")
        audit.stamp(project)
        self.assertEqual(audit.problems(project), [])               # one review may cover both meshes
        own = audit.new(project, "Reviewed", "HUM_M")
        self.assertEqual(own.name, "audit-HUM_M.md")
        self.assertIn("Reviewed (HUM_M)", own.read_text(encoding="utf-8"))
        self.assertIn("audit-HUM_M.md: HUM_M.glb is not stamped", audit.problems(project))
        own.write_text(own.read_text(encoding="utf-8").replace("TODO", "answered"), encoding="utf-8")
        audit.stamp(project, "HUM_M")
        audit.stamp(project)                                        # audit.md now stamps HUM_F.glb alone
        self.assertEqual(audit.problems(project), [])
        self.assertNotIn("HUM_M.glb", main.read_text(encoding="utf-8"))
        male.write_bytes(b"changed")
        self.assertEqual(audit.problems(project), ["audit-HUM_M.md: HUM_M.glb changed since the review was stamped"])
        male.unlink()
        self.assertEqual(audit.problems(project), ["audit-HUM_M.md reviews HUM_M, which has no mesh"])
        with self.assertRaisesRegex(ValueError, "no mesh for audit-HUM_M.md"):
            audit.stamp(project, "HUM_M")

    def build_glass(self, lens_alpha=160, textures=("BM", "NM", "PM", "Glass_BM", "Glass_NM", "Glass_PM"),
                    names=("Frame", "Glasses_Lens"), settings=None, cloth=()):
        """Build a two-mesh item (a frame and a see-through lens) with stand-ins for Divine and texconv."""
        from PIL import Image
        self.manifest["bodies"] = ["HUM_F"]
        project = self.root / "coat"
        if not project.exists():
            create_project(project, self.manifest)
        for old in (project / "art/textures").glob("*.png"):
            old.unlink()
        for name in textures:
            alpha = lens_alpha if name.endswith("Glass_BM") else 255
            Image.new("RGBA", (8, 8), (120, 90, 60, alpha)).save(project / f"art/textures/{name}.png")
        (project / "art/mesh/HUM_F.glb").write_bytes(b"glb")
        (project / "art/material.json").write_text(json.dumps(
            {"glass_suffix": "_Lens"} if settings is None else settings), encoding="utf-8")

        def divine(*args):
            target = Path(args[args.index("-d") + 1])
            if args[args.index("-o") + 1] == "gr2":
                target.write_bytes(b"gr2")
                return
            profile = {name: {"Cloth": name in cloth} for name in names}
            gltf = self.readback(*[(name, self.SKINNED + (("COLOR_0",) if name in cloth else ()), profile[name],
                                    [0, 0, 0], [1, 1, 1]) for name in names])
            gltf["scenes"] = [{"extensions": {"EXT_lslib_profile": {"ModelName": "Rig"}}}]
            gltf["nodes"] = []
            target.write_text(json.dumps(gltf), encoding="utf-8")

        def texconv(command):
            texture = Path(command[-1])
            with Image.open(texture) as image:
                target = Path(command[command.index("-o") + 1]) / (texture.stem + ".DDS")
                fake_dds(image, target, None, None)
                if command[command.index("-f") + 1] == "R8G8B8A8_UNORM":
                    target.write_bytes(target.read_bytes() + image.convert("RGBA").tobytes())

        scratch = Path(tempfile.mkdtemp(dir=self.root))
        src = scratch / "src"
        with patch("bg3outfits.assets.divine", side_effect=divine), patch("bg3outfits.assets.run", side_effect=texconv),                 patch("bg3outfits.assets.check_bound"):
            build_assets(project, self.manifest, src, scratch, meshes(project, self.manifest))
        content = src / content_dir(self.manifest["module"])

        def resources(bank):
            return [r for r in ET.parse(content / f"{bank}.lsx").iter("node") if r.get("id") == "Resource"]
        return src, resources

    def test_a_lens_draws_on_its_own_glass_material(self):
        """A mesh named for the glass takes the vanilla monocle's material with its own textures; the frame stays on
        the item's material, whose IDs don't move."""
        src, resources = self.build_glass()
        module = self.manifest["module"]
        self.assertEqual(sorted(p.name for p in (src / f"Public/{module}/Assets").glob("*.DDS")),
                         ["HUM_F_BM.DDS", "HUM_F_Glass_BM.DDS", "HUM_F_Glass_NM.DDS", "HUM_F_Glass_PM.DDS",
                          "HUM_F_NM.DDS", "HUM_F_PM.DDS"])
        textures = {attributes(r)["Name"]: attributes(r) for r in resources("Textures")}
        self.assertEqual({name: t["ID"] for name, t in textures.items()},
                         {f"HUM_F_{kind}": asset_uuid(self.manifest, f"texture:HUM_F:{kind}")
                          for kind in ("BM", "NM", "PM", "Glass_BM", "Glass_NM", "Glass_PM")})
        self.assertEqual({name for name, t in textures.items() if t["SRGB"] == "True"}, {"HUM_F_BM", "HUM_F_Glass_BM"})
        materials = {attributes(r)["ID"]: r for r in resources("Materials")}
        main, glass = (asset_uuid(self.manifest, key + ":HUM_F") for key in ("material", "glass-material"))
        self.assertEqual(set(materials), {main, glass})
        self.assertEqual([attributes(materials[i])["MaterialType"] for i in (main, glass)], ["4", "27"])
        self.assertEqual(attributes(materials[glass])["SourceFile"],
                         "Public/Shared/Assets/Materials/Base/Base_Glass_Simple.lsf")
        for material, prefix in ((main, ""), (glass, "Glass_")):
            self.assertEqual({attributes(t)["GroupName"] for t in materials[material].findall(
                "children/node[@id='Texture2DParameters']")}, {"Texture Map" if prefix else "01 Texture Map"})
            bound = {attributes(t)["ParameterName"]: attributes(t)["ID"]
                     for t in materials[material].findall("children/node[@id='Texture2DParameters']")}
            self.assertEqual(bound, {parameter: textures[f"HUM_F_{prefix}{kind}"]["ID"] for parameter, kind in
                                     (("basecolor", "BM"), ("normalmap", "NM"), ("physicalmap", "PM"))})
        visual = next(r for r in resources("Visuals") if attributes(r).get("Template"))
        self.assertEqual([attributes(o)["MaterialID"] for o in visual.findall("children/node[@id='Objects']")],
                         [main, glass])

    def test_glass_needs_its_setting_its_textures_and_a_see_through_lens(self):
        for name, options, message in (
                ("textures without the setting", {"settings": {}}, "no glass_suffix"),
                ("setting without textures", {"textures": ("BM", "NM", "PM")}, "Glass_BM"),
                ("no lens mesh", {"names": ("Frame", "Temple")}, "no mesh name ends in it"),
                ("only lens meshes", {"names": ("Left_Lens", "Right_Lens")}, "every mesh is glass"),
                ("cloth lens", {"cloth": ("Glasses_Lens",)}, "cannot be cloth"),
                ("opaque lens", {"lens_alpha": 255}, "see-through"),
                ("invisible lens", {"lens_alpha": 0}, "see-through")):
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                self.build_glass(**options)
        _, resources = self.build_glass(settings={}, textures=("BM", "NM", "PM"), names=("Frame", "Glasses_Lens"))
        self.assertEqual(len(resources("Materials")), 1)

    def test_one_body_may_have_glass_the_other_none(self):
        """material.json "bodies" may give one body's visual a glass lens (the Harlequin Finery: Body Type 2's monocle
        beside Body Type 1's glove, 2026-12-10): that body needs its lens mesh and Glass_ maps, the other neither."""
        from PIL import Image
        self.manifest["bodies"] = ["HUM_F", "HUM_M"]
        project = create_project(self.root / "coat", self.manifest)
        for name in ("BM", "NM", "PM", "HUM_M_Glass_BM", "HUM_M_Glass_NM", "HUM_M_Glass_PM"):
            Image.new("RGBA", (8, 8), (120, 90, 60, 160 if name.endswith("Glass_BM") else 255)).save(
                project / f"art/textures/{name}.png")
        for body in self.manifest["bodies"]:
            (project / f"art/mesh/{body}.glb").write_bytes(b"glb")
        path = project / "art/material.json"
        path.write_text(json.dumps({"bodies": {"HUM_M": {"glass_suffix": "_Lens"}}}), encoding="utf-8")
        names = {"HUM_F": ("Glove",), "HUM_M": ("Monocle", "Monocle_Lens")}

        def divine(*args):
            target = Path(args[args.index("-d") + 1])
            if args[args.index("-o") + 1] == "gr2":
                target.write_bytes(b"gr2")
                return
            body = Path(args[args.index("-s") + 1]).stem[:5]
            gltf = self.readback(*[(n, self.SKINNED, {"Cloth": False}, [0, 0, 0], [1, 1, 1]) for n in names[body]])
            gltf["scenes"] = [{"extensions": {"EXT_lslib_profile": {"ModelName": "Rig"}}}]
            gltf["nodes"] = []
            target.write_text(json.dumps(gltf), encoding="utf-8")

        def texconv(command):
            texture = Path(command[-1])
            with Image.open(texture) as image:
                target = Path(command[command.index("-o") + 1]) / (texture.stem + ".DDS")
                fake_dds(image, target, None, None)
                if command[command.index("-f") + 1] == "R8G8B8A8_UNORM":
                    target.write_bytes(target.read_bytes() + image.convert("RGBA").tobytes())

        def build():
            scratch = Path(tempfile.mkdtemp(dir=self.root))
            with patch("bg3outfits.assets.divine", side_effect=divine), patch("bg3outfits.assets.run", side_effect=texconv), \
                    patch("bg3outfits.assets.check_bound"):
                build_assets(project, self.manifest, scratch / "src", scratch, meshes(project, self.manifest))
            return scratch / "src" / content_dir(self.manifest["module"])
        content = build()
        materials = {attributes(r)["ID"] for r in ET.parse(content / "Materials.lsx").iter("node")
                     if r.get("id") == "Resource" and attributes(r).get("SourceFile")}
        main = {b: asset_uuid(self.manifest, "material:" + b) for b in ("HUM_F", "HUM_M")}
        glass = asset_uuid(self.manifest, "glass-material:HUM_M")
        self.assertEqual(materials, {*main.values(), glass})
        self.assertNotIn(asset_uuid(self.manifest, "glass-material:HUM_F"), materials)
        visuals = {attributes(r)["Name"]: [attributes(o)["MaterialID"] for o in r.findall("children/node[@id='Objects']")]
                   for r in ET.parse(content / "Visuals.lsx").iter("node") if r.get("id") == "Resource"}
        module = self.manifest["module"]
        self.assertEqual(visuals, {f"HUM_F_ARM_{module}_Body": [main["HUM_F"]],
                                   f"HUM_M_ARM_{module}_Body": [main["HUM_M"], glass]})
        names["HUM_M"] = ("Monocle",)                    # the body that has the setting needs its lens mesh
        with self.assertRaisesRegex(ValueError, "HUM_M: glass_suffix is _Lens but no mesh name ends in it"):
            build()
        names["HUM_M"] = ("Monocle", "Monocle_Lens")
        for kind in ("BM", "NM", "PM"):                  # and its Glass_ maps
            (project / f"art/textures/HUM_M_Glass_{kind}.png").unlink()
        with self.assertRaisesRegex(ValueError, "HUM_M has glass meshes"):
            build()
        for label, glass_suffix, message in (("not a word", "Lens", "underscore"),
                                             ("another suffix's", "_Skin", "differ")):
            with self.subTest(label), self.assertRaisesRegex(ValueError, message):
                path.write_text(json.dumps({"skin_suffix": "_Skin", "bodies": {"HUM_M": {"glass_suffix": glass_suffix}}}))
                material_settings(project)

    def test_a_two_sided_mesh_draws_on_the_items_material_with_the_two_sided_shader(self):
        """A mesh named for two_sided_suffix takes a copy of the item's material (its colours and maps) on
        CHAR_BASE_AlphaTest_2S; the others keep the item's material, whose IDs don't move."""
        settings = {"shader": "CHAR_BASE_AlphaTest", "two_sided_suffix": "_Skirt",
                    "colors": {"Cloth_Primary": [0.5, 0.2, 0.3]}}
        cutout = patch("bg3outfits.assets.check_cutout")              # the stand-in maps are solid; covered elsewhere
        cutout.start()
        self.addCleanup(cutout.stop)
        _, resources = self.build_glass(settings=settings, textures=("BM", "NM", "PM"), names=("Body", "Dress_Skirt"),
                                        cloth=("Dress_Skirt",))
        materials = {attributes(r)["ID"]: r for r in resources("Materials") if attributes(r)["ID"] != preset_uuid(self.manifest)}
        main, two = (asset_uuid(self.manifest, key + ":HUM_F") for key in ("material", "two-sided-material"))
        self.assertEqual(set(materials), {main, two})
        self.assertEqual([attributes(materials[i])["SourceFile"] for i in (main, two)],
                         [shader_file("CHAR_BASE_AlphaTest"), shader_file("CHAR_BASE_AlphaTest_2S")])

        def body(r):
            return [(n.get("id"), sorted(attributes(n).items())) for n in r.findall("children/node")]
        self.assertEqual(body(materials[main]), body(materials[two]))
        self.assertEqual(len(body(materials[main])), 4)                # one colour and three maps
        visual = next(r for r in resources("Visuals") if attributes(r).get("Template"))
        self.assertEqual([attributes(o)["MaterialID"] for o in visual.findall("children/node[@id='Objects']")],
                         [main, two])
        for name, options, message in (
                ("no such mesh", {"names": ("Body", "Hem")}, "no mesh name ends in it"),
                ("every mesh", {"names": ("Dress_Skirt",)}, "every mesh is two-sided")):
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                self.build_glass(settings=settings, textures=("BM", "NM", "PM"), **options)

    def test_two_sided_suffix_needs_the_alpha_test_shader_and_its_own_ending(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertIsNone(material_settings(project)["two_sided_suffix"])
        path = project / "art/material.json"
        path.write_text(json.dumps({"shader": "CHAR_BASE_AlphaTest", "two_sided_suffix": "_Skirt"}))
        self.assertEqual(material_settings(project)["two_sided_suffix"], "_Skirt")
        for label, data in {"opaque shader": {"two_sided_suffix": "_Skirt"},
                            "already two-sided": {"shader": "CHAR_BASE_AlphaTest_2S", "two_sided_suffix": "_Skirt"},
                            "skin's ending": {"shader": "CHAR_BASE_AlphaTest", "two_sided_suffix": "_Skin",
                                              "skin_suffix": "_Skin"},
                            "not a word": {"shader": "CHAR_BASE_AlphaTest", "two_sided_suffix": "Skirt"}}.items():
            with self.subTest(label), self.assertRaises(ValueError):
                path.write_text(json.dumps(data))
                material_settings(project)

    def test_glass_suffix_is_an_underscore_and_a_word(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertIsNone(material_settings(project)["glass_suffix"])
        path = project / "art/material.json"
        path.write_text(json.dumps({"glass_suffix": "_Lens"}))
        self.assertEqual(material_settings(project)["glass_suffix"], "_Lens")
        for invalid in ("Lens", "", "_", "_Le ns", 3, True, "_Lens\n"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                path.write_text(json.dumps({"glass_suffix": invalid}))
                material_settings(project)

    def test_pak_requires_compiled_files(self):
        paths = required_paths(self.manifest)
        with patch("bg3outfits.build.package_paths", return_value=paths):
            self.assertEqual(verify_pak(Path("sample.pak"), self.manifest), paths)
        missing = {p for p in paths if not p.endswith(".loca")}
        with patch("bg3outfits.build.package_paths", return_value=missing), self.assertRaisesRegex(ValueError, "loca"):
            verify_pak(Path("sample.pak"), self.manifest)

    def test_source_hash_detects_art_and_manifest_changes(self):
        project = create_project(self.root / "coat", self.manifest)
        before = source_hash(project)
        (project / "art/source/design.blend").write_bytes(b"design")
        after = source_hash(project)
        self.assertNotEqual(before, after)
        write_generated(project, self.manifest, DEP)
        self.assertEqual(after, source_hash(project))

    def test_divine_output_encodings(self):
        text = "Public/Module/item.lsf\t128\t0\r\r\n"
        self.assertEqual(decode(text.encode("utf-16")), text.replace("\r\r\n", "\n"))
        self.assertEqual(decode(text.encode("utf-8")), text.replace("\r\r\n", "\n"))

    def test_dye_preset_replaces_inherited_colour_group(self):
        inherited = race_map(MAPPED, write_root_templates(self.root / "RootTemplates.lsx"))
        template = root_template(self.manifest, {"HUM_F": self.manifest["uuid"]}, dye_preset=True, inherited=inherited)
        preset = template.find(".//node[@id='MaterialPresets']/children/node")
        self.assertEqual(attributes(preset)["MaterialPresetResource"], preset_uuid(self.manifest))
        self.assertEqual(attributes(preset)["MapKey"], "02 Colour")
        self.assertEqual(attributes(preset)["ForcePresetValues"], "False")

    def test_material_settings_validate_exact_game_mask_names_and_colours(self):
        project = create_project(self.root / "coat", self.manifest)
        path = project / "art/material.json"
        path.write_text(json.dumps({"normal_encoding": "bg3-ag", "colors": {"Cloth_Secondary": [1, 0.02, 0.2]},
                                    "mask_slots": ["Underwear_Bra", "Nipple Covers"]}))
        result = material_settings(project)
        self.assertEqual(result["normal_encoding"], "bg3-ag")
        for invalid in ({"mask_slots": ["underwear_bra"]}, {"colors": {"Color01": [1, 0, 0]}},
                        {"colors": {"Cloth_Secondary": [1, float('nan'), 0]}}, {"normal_encoding": "typo"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                path.write_text(json.dumps(invalid))
                material_settings(project)

    def test_locked_colors_must_be_set_colours(self):
        project = create_project(self.root / "coat", self.manifest)
        path = project / "art/material.json"
        self.assertEqual(material_settings(project)["locked_colors"], [])
        path.write_text(json.dumps({"colors": {"Metal_Tertiary": [1, 1, 1]}, "locked_colors": ["Metal_Tertiary"]}))
        self.assertEqual(material_settings(project)["locked_colors"], ["Metal_Tertiary"])
        for invalid in (["Cloth_Primary"], "Metal_Tertiary"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                path.write_text(json.dumps({"colors": {"Metal_Tertiary": [1, 1, 1]}, "locked_colors": invalid}))
                material_settings(project)

    def test_material_shader_defaults_to_char_base_and_rejects_unknown(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertEqual(material_settings(project)["shader"], "CHAR_BASE")
        path = project / "art/material.json"
        path.write_text(json.dumps({"shader": "CHAR_BASE_AlphaTest_2S"}))
        self.assertEqual(material_settings(project)["shader"], "CHAR_BASE_AlphaTest_2S")
        self.assertEqual(shader_file("CHAR_BASE_AlphaTest_2S"),
                         "Public/Shared/Assets/Materials/Characters/CHAR_BASE_AlphaTest_2S.lsf")
        for invalid in ("CHAR_BASE_AlphaTest_2S_VT", "char_base", ""):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                path.write_text(json.dumps({"shader": invalid}))
                material_settings(project)

    def test_vertex_color_mask_is_opt_in_and_needs_colour_data(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertFalse(material_settings(project)["vertex_color_mask"])
        path = project / "art/material.json"
        path.write_text(json.dumps({"shader": "CHAR_BASE"}))
        authored = material_settings(project)
        self.assertFalse(authored["vertex_color_mask"])
        with_colour = {"attributes": {"POSITION": 0, "COLOR_0": 3}}
        self.assertEqual(vertex_color_mask(authored, with_colour, "HUM_F"), "False")
        path.write_text(json.dumps({"vertex_color_mask": True}))
        authored = material_settings(project)
        self.assertEqual(vertex_color_mask(authored, with_colour, "HUM_F"), "True")
        with self.assertRaisesRegex(ValueError, "COLOR_0"):
            vertex_color_mask(authored, {"attributes": {"POSITION": 0}}, "HUM_F")
        for invalid in ("true", 1, None):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                path.write_text(json.dumps({"vertex_color_mask": invalid}))
                material_settings(project)

    SKINNED = ("JOINTS_0", "WEIGHTS_0")

    @staticmethod
    def readback(*meshes, skins=True):
        """The shape of LSLib's glTF export of a GR2: meshes as (name, attributes, profile, min, max)."""
        accessors, out = [], []
        for name, names, profile, lo, hi in meshes:
            accessors.append({"min": lo, "max": hi})
            attrs = {a: 9 for a in names}
            attrs["POSITION"] = len(accessors) - 1
            out.append({"name": name, "primitives": [{"attributes": attrs}],
                        "extensions": {"EXT_lslib_profile": profile}})
        return {"meshes": out, "accessors": accessors, "skins": [{}] if skins else []}

    def test_one_skinned_mesh_keeps_its_object_id(self):
        gltf = self.readback(("Coat", self.SKINNED, {"Cloth": False, "LOD": 0}, [-1, 0, -1], [1, 2, 1]))
        found = visual_meshes(gltf, "HUM_F_ARM_Coat_Body", "HUM_F")
        self.assertEqual(found["objects"], [("HUM_F_ARM_Coat_Body.Coat.0", False)])
        self.assertEqual(found["bounds"], ([-1, 0, -1], [1, 2, 1]))

    def test_cloth_meshes_are_indexed_in_gr2_order_with_shared_bounds(self):
        gltf = self.readback(("Body", self.SKINNED, {"Cloth": False}, [-0.2, 0.1, -0.2], [0.2, 1.6, 0.1]),
                             ("Ribbons", self.SKINNED + ("COLOR_0",), {"Cloth": True}, [-0.3, 0.5, -0.1],
                              [0.3, 1.5, 0.2]))
        found = visual_meshes(gltf, "G", "HUM_F")
        self.assertEqual(found["objects"], [("G.Body.0", False), ("G.Ribbons.1", True)])
        self.assertEqual(found["bounds"], ([-0.3, 0.1, -0.2], [0.3, 1.6, 0.2]))
        self.assertEqual(len(found["primitives"]), 2)

    def test_visual_meshes_reject_what_the_builder_cannot_map(self):
        body = ("Body", self.SKINNED, {"Cloth": False}, [0, 0, 0], [1, 1, 1])
        two = self.readback(body)
        two["meshes"][0]["primitives"].append({"attributes": {"POSITION": 0}})
        cases = {
            "no mesh": ({"meshes": [], "skins": [{}]}, "no mesh"),
            "no skin": (self.readback(body, skins=False), "no skin"),
            "unskinned mesh": (self.readback(("Body", (), {}, [0, 0, 0], [1, 1, 1])), "no skin"),
            "two materials": (two, "several primitives"),
            "lod without its close-up mesh": (self.readback(("Body", self.SKINNED, {"LOD": 1}, [0, 0, 0], [1, 1, 1])),
                                              "repeat every LOD 0 mesh"),
            "lod distance": (self.readback(("Body", self.SKINNED, {"LODDistance": 8}, [0, 0, 0], [1, 1, 1])),
                             "no LOD 1"),
            "unpainted cloth": (self.readback(body, ("R", self.SKINNED, {"Cloth": True}, [0, 0, 0], [1, 1, 1])),
                                "COLOR_0"),
            "only cloth": (self.readback(("R", self.SKINNED + ("COLOR_0",), {"Cloth": True}, [0, 0, 0], [1, 1, 1])),
                           "every mesh is cloth"),
        }
        for name, (gltf, message) in cases.items():
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                visual_meshes(gltf, "G", "HUM_F")

    def lod_set(self, *rows):
        """A read-back GR2 of plain meshes: (name, LOD, LODDistance)."""
        return self.readback(*((name, self.SKINNED, {"LOD": lod, "LODDistance": far}, [0, 0, 0], [1, 1, 1])
                               for name, lod, far in rows))

    LENSES = (("Frame", 0, 6), ("Lens", 0, 6), ("Frame_LOD1", 1, 12), ("Lens_LOD1", 1, 12), ("Frame_LOD2", 2, 0),
              ("Lens_LOD2", 2, 0))

    def test_distance_versions_follow_the_close_up_meshes_like_vanilla(self):
        found = visual_meshes(self.lod_set(*self.LENSES), "G", "HUM_F")
        self.assertEqual(found["lods"], [0, 0, 1, 1, 2, 2])
        self.assertEqual([o for o, _ in found["objects"]],
                         ["G.Frame.0", "G.Lens.1", "G.Frame_LOD1.2", "G.Lens_LOD1.3", "G.Frame_LOD2.4", "G.Lens_LOD2.5"])
        glass = glass_objects(found, "Lens", "HUM_F")
        self.assertEqual(glass, {"G.Lens.1", "G.Lens_LOD1.3", "G.Lens_LOD2.5"})
        visual = ET.Element("node", id="Resource")
        add_objects(visual, found["objects"], "mat", {o: "glass" for o in glass}, found["lods"])
        objects = [attributes(n) for n in visual.findall("children/node")]
        self.assertEqual([o["LOD"] for o in objects], ["0", "0", "1", "1", "2", "2"])
        self.assertEqual([o["MaterialID"] for o in objects], ["mat", "glass"] * 3)
        self.assertEqual(visual_meshes(self.lod_set(("Body", 0, 0)), "G", "HUM_F")["lods"], [0])

    def test_distance_versions_the_game_would_not_follow_are_refused(self):
        rows = list(self.LENSES)
        cases = {
            "a missing mesh": (rows[:5], "repeat every LOD 0 mesh"),
            "another name": (rows[:2] + [("Rim_LOD1", 1, 12)] + rows[3:], "repeat every LOD 0 mesh"),
            "out of order": (rows[:2] + rows[4:] + rows[2:4], "repeat every LOD 0 mesh"),
            "a skipped level": (rows[:2] + rows[4:], "repeat every LOD 0 mesh"),
            "distances within a level": (rows[:3] + [("Lens_LOD1", 1, 14)] + rows[4:], "LOD 1 have different"),
            "a last level that ends": (rows[:4] + [("Frame_LOD2", 2, 25), ("Lens_LOD2", 2, 25)], "0 at the last"),
            "a falling distance": ([("A", 0, 12), ("A_LOD1", 1, 6), ("A_LOD2", 2, 0)], "must rise"),
            "no distance": ([("A", 0, 0), ("A_LOD1", 1, 0)], "must rise"),
        }
        for name, (meshes, message) in cases.items():
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                visual_meshes(self.lod_set(*meshes), "G", "HUM_F")
        cloth = self.readback(("A", self.SKINNED, {"LODDistance": 6}, [0, 0, 0], [1, 1, 1]),
                              ("R", self.SKINNED + ("COLOR_0",), {"Cloth": True, "LODDistance": 6}, [0, 0, 0], [1, 1, 1]),
                              ("A_LOD1", self.SKINNED, {"LOD": 1}, [0, 0, 0], [1, 1, 1]),
                              ("R_LOD1", self.SKINNED + ("COLOR_0",), {"Cloth": True, "LOD": 1}, [0, 0, 0], [1, 1, 1]))
        with self.assertRaisesRegex(ValueError, "not been tested"):
            visual_meshes(cloth, "G", "HUM_F")

    def bound(self, *meshes):
        """A converted glTF and its folder: meshes as (name, joints per vertex, weights per vertex, profile)."""
        binary, gltf = b"", {"meshes": [], "accessors": [], "bufferViews": [], "buffers": [{"uri": "mesh.bin"}]}
        for name, joints, weights, profile in meshes:
            attributes = {}
            for key, rows, code, kind in (("JOINTS_0", joints, "4H", 5123), ("WEIGHTS_0", weights, "4f", 5126)):
                data = b"".join(struct.pack("<" + code, *row) for row in rows)
                gltf["bufferViews"].append({"byteOffset": len(binary), "byteLength": len(data)})
                gltf["accessors"].append({"bufferView": len(gltf["bufferViews"]) - 1, "componentType": kind,
                                          "type": "VEC4", "count": len(rows)})
                attributes[key] = len(gltf["accessors"]) - 1
                binary += data
            gltf["meshes"].append({"name": name, "primitives": [{"attributes": attributes}],
                                   "extensions": {"EXT_lslib_profile": profile}})
        (self.root / "mesh.bin").write_bytes(binary)
        return gltf, self.root

    def test_a_mesh_on_one_bone_is_refused_as_the_game_would_leave_it_at_rest(self):
        one = ("Lens", [(7, 0, 0, 0)] * 3, [(1, 0, 0, 0)] * 3, {"Rigid": False})
        two = ("Frame", [(7, 3, 0, 0)] * 3, [(1, 0, 0, 0)] * 2 + [(.99, .01, 0, 0)], {"Rigid": False})
        check_bound(*self.bound(two), "HUM_F")
        check_bound(*self.bound(("Monocle",) + one[1:3] + ({"Rigid": True},)), "HUM_F")
        with self.assertRaisesRegex(ValueError, "HUM_F: every vertex of Lens follows the same bone"):
            check_bound(*self.bound(two, one), "HUM_F")

    def test_cloth_proxy_mapping_names_each_cloth_mesh_like_the_deathstalker(self):
        visual = ET.Element("node", id="Resource")
        objects = [("G.Body.0", False), ("G.Ribbons.1", True)]
        add_objects(visual, objects, "mat")
        add_cloth(visual, objects, {}, {}, ["Body", "Ribbons"], {}, "HUM_F")
        children = list(visual.find("children"))
        self.assertEqual([n.get("id") for n in children], ["Objects", "Objects", "ClothProxyMapping"])
        objects = [attributes(n) for n in children[:2]]
        self.assertEqual([o["ObjectID"] for o in objects], ["G.Body.0", "G.Ribbons.1"])
        self.assertTrue(all(o["MaterialID"] == "mat" and o["LOD"] == "0" for o in objects))
        mapped = children[2].findall("children/node")
        self.assertEqual([(n.get("id"), attributes(n)) for n in mapped], [("Object", {"MapKey": "G.Ribbons.1"})])
        plain = ET.Element("node", id="Resource")
        add_objects(plain, [("G.Body.0", False)], "mat")
        add_cloth(plain, [("G.Body.0", False)], {}, {}, ["Body"], {}, "HUM_F")
        self.assertEqual([n.get("id") for n in plain.find("children")], ["Objects"])

    CLOTH = {"Cloth": True, "ClothPhysics": False}
    PROXY = {"Cloth": True, "ClothPhysics": True}

    def skirt(self, visible=None, proxy=None, name="Skirt_Proxy"):
        painted = self.SKINNED + ("COLOR_0",)
        return self.readback(("Belt", self.SKINNED, {}, [0, 0, 0], [1, 1, 1]),
                             ("Skirt", painted, visible or self.CLOTH, [0, 0, 0], [1, 1, 1]),
                             (name, painted, proxy or self.PROXY, [0, 0, 0], [1, 1, 1]))

    def test_a_proxy_moves_the_mesh_it_is_named_for_and_is_not_drawn(self):
        found = visual_meshes(self.skirt(), "G", "HUM_F")
        self.assertEqual(found["proxies"], {1: 2})
        visual = ET.Element("node", id="Resource")
        add_objects(visual, found["objects"], "mat", {}, found["lods"], {"G.Skirt_Proxy.2"})
        add_cloth(visual, found["objects"], found["proxies"], {1: [0, 4, 65535]}, found["names"],
                  {"Skirt": {"AnimDriveSpringForce": 225, "Damping": [.1, .1, .1]}}, "HUM_F")
        children = list(visual.find("children"))
        self.assertEqual([n.get("id") for n in children], ["Objects", "Objects", "ClothParams", "ClothProxyMapping"])
        self.assertEqual([attributes(n)["ObjectID"] for n in children[:2]], ["G.Belt.0", "G.Skirt.1"])
        params = attributes(children[2])
        self.assertEqual((params["UUID"], params["AnimDriveSpringForce"], params["Damping"], params["StretchLimit"]),
                         ("G.Skirt_Proxy.2", "225", "0.1 0.1 0.1", "1.2"))
        self.assertEqual(len(params), 38)
        mapped = children[3].find("children/node")
        self.assertEqual(attributes(mapped), {"MapKey": "G.Skirt_Proxy.2"})
        moved = mapped.find("children/node[@id='MapValue']/children/node")
        self.assertEqual((attributes(moved)["Name"], attributes(moved)["NbClosestVertices"]), ("G.Skirt.1", "3"))
        table = zlib.decompress(base64.b64decode(attributes(moved)["ClosestVertices"]))
        self.assertEqual(struct.unpack("<3H", table), (0, 4, 65535))
        self.assertEqual({a.get("id"): a.get("type") for a in moved.findall("attribute")},
                         {"ClosestVertices": "ScratchBuffer", "Name": "FixedString", "NbClosestVertices": "int32"})

    def test_proxies_the_game_would_not_use_are_refused(self):
        cases = {"not flagged": (self.skirt(proxy=self.CLOTH), "both or neither"),
                 "not named": (self.skirt(name="Coarse"), "both or neither"),
                 "moves nothing": (self.skirt(name="Dress_Proxy"), "must both be flagged Cloth"),
                 "moves a skinned mesh": (self.skirt(visible={"Cloth": False}), "must both be flagged Cloth"),
                 "not simulated": (self.skirt(proxy={"Cloth": False, "ClothPhysics": True}), "must both be flagged Cloth")}
        painted = self.SKINNED + ("COLOR_0",)
        cases["drawn after it"] = (self.readback(("Belt", self.SKINNED, {}, [0, 0, 0], [1, 1, 1]),
                                                 ("Skirt", painted, self.CLOTH, [0, 0, 0], [1, 1, 1]),
                                                 ("Skirt_Proxy", painted, self.PROXY, [0, 0, 0], [1, 1, 1]),
                                                 ("Skin", self.SKINNED, {}, [0, 0, 0], [1, 1, 1])),
                                   "Skin come after a cloth proxy")
        for name, (gltf, message) in cases.items():
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                visual_meshes(gltf, "G", "HUM_F")
        # an entry no mesh of this body takes is left for build_assets to check across all bodies (cloth on one body only)
        self.assertEqual(add_cloth(ET.Element("node", id="Resource"), [("G.Skirt.0", True)], {}, {}, ["Skirt"],
                                   {"Cape": {}, "Skirt": {}}, "HUM_F"), {"Skirt"})
        self.assertEqual(add_cloth(ET.Element("node", id="Resource"), [("G.Body.0", False)], {}, {}, ["Body"],
                                   {"Skirt": {}}, "HUM_F"), set())

    def test_cloth_settings_take_only_the_games_parameters(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertEqual(cloth_settings(project), {})
        path = project / "art/cloth.json"
        sets = {"Skirt": {"AnimDriveSpringForce": 225, "EnableCCD": True, "Damping": [.1, .1, .1]}, "Cape": {}}
        path.write_text(json.dumps({"comment": "tested", "meshes": sets}))
        self.assertEqual(cloth_settings(project), sets)
        for label, data in {"unknown": {"meshes": {"Skirt": {"Spring": 2}}}, "text": {"meshes": {"Skirt": {"Friction": "1"}}},
                            "number for a switch": {"meshes": {"Skirt": {"EnableCCD": 1}}},
                            "two numbers": {"meshes": {"Skirt": {"Damping": [1, 1]}}}, "none": {"meshes": {}},
                            "nan": {"meshes": {"Skirt": {"Friction": float("nan")}}}, "list": [], "extra": {"meshes": sets, "x": 1},
                            "no set": {"meshes": {"Skirt": 3}}}.items():
            with self.subTest(label), self.assertRaises(ValueError):
                path.write_text(json.dumps(data))
                cloth_settings(project)

    def test_closest_vertices_follow_the_games_numbering(self):
        """A strip of five squares, its last two rows free: the particles stop two rings above the free ones, number by
        first appearance in the triangle list, and split vertices at a seam are one particle."""
        rows = 8
        points = [(x, float(z), 0.0) for z in range(rows) for x in (0.0, 1.0)]
        red = [False] * 2 * (rows - 2) + [True] * 4
        triangles = [t for z in range(rows - 1) for a in [2 * z] for t in ((a + 2, a, a + 1), (a + 2, a + 1, a + 3))]
        sim = particles(points, red, triangles)
        self.assertEqual(sim[:3], [(0.0, 5.0, 0.0), (0.0, 4.0, 0.0), (1.0, 4.0, 0.0)])
        self.assertEqual(len(sim), 8)                                  # rows 4 to 7: two rings above row 6
        seam = points + [points[-1]]
        split = triangles[:-1] + [(triangles[-1][0], triangles[-1][1], len(points))]
        self.assertEqual(len(particles(seam, red + [True], split)), 8)
        on, near, between, far = (1.0, 7.0, 0.0), (0.1, 6.0, 0.0), (0.45, 6.5, 0.0), (0.0, 0.0, 0.0)
        visible = ([on, near, between, far], [True, True, True, False], [(0, 1, 2)])
        table = closest_vertices(visible, (points, red, triangles))
        self.assertEqual(len(table), 9)                                # far is in no triangle with a free vertex
        self.assertEqual([sim[table[0]], table[1:3]], [on, [65535, 65535]])
        self.assertEqual([sim[table[3]], table[4:6]], [(0.0, 6.0, 0.0), [65535, 65535]])
        self.assertEqual([sim[n][0] for n in table[6:9]], [0.0, 0.0, 1.0])

    def test_closest_vertices_rows_follow_the_simulated_slots(self):
        """The game moves the simulated vertices to the front: a slot whose vertex isn't simulated takes the next one behind."""
        self.assertEqual(slots([True, True, True, False]), [0, 1, 2])
        self.assertEqual(slots([False, False, True, True, True]), [3, 4, 2])
        self.assertEqual(slots([False, True, False, False, True, False, True]), [4, 1, 6])
        self.assertEqual(slots([False, False]), [])
        for n in range(1, 7):
            for flags in itertools.product([False, True], repeat=n):
                self.assertEqual(sorted(slots(list(flags))), [i for i, f in enumerate(flags) if f])
        line = [(float(i), 0.0, 0.0) for i in range(3)]                # a proxy of one triangle, free
        proxy = (line, [True] * 3, [(0, 1, 2)])
        pinned_first = [(9.0, 9.0, 9.0)] + line[::-1]                  # its own ring is free, the far vertex is in no triangle
        table = closest_vertices((pinned_first, [False] + [True] * 3, [(1, 2, 3)]), proxy)
        sim = particles(*proxy)
        self.assertEqual([sim[n] for n in table[::3]], [line[0], line[2], line[1]])   # slot 0 is vertex 3, then 1 and 2

    def test_bare_skin_meshes_take_the_bodys_own_material(self):
        found = visual_meshes(self.lod_set(("Shoe", 0, 0), ("Leg_Skin", 0, 0)), "G", "HUM_F")
        skin = skin_objects(found, "_Skin", "HUM_F")
        self.assertEqual(skin, {"G.Leg_Skin.1": "5e46e917-0c94-44ae-a41e-96428aa5ea32"})
        visual = ET.Element("node", id="Resource")
        add_objects(visual, found["objects"], "mat", skin, found["lods"])
        self.assertEqual([attributes(n)["MaterialID"] for n in visual.findall("children/node")],
                         ["mat", "5e46e917-0c94-44ae-a41e-96428aa5ea32"])
        self.assertEqual(skin_objects(visual_meshes(self.lod_set(("Shoe", 0, 0)), "G", "HUM_F"), None, "GNO_F"), {})
        for label, (suffix, body, message) in {"another ending": ("_Leg", "HUM_F", "no mesh name ends in it"),
                                               "unrecorded body": ("_Skin", "GNO_F", "not recorded")}.items():
            with self.subTest(label), self.assertRaisesRegex(ValueError, message):
                skin_objects(found, suffix, body)
        with self.assertRaisesRegex(ValueError, "every mesh is skin"):
            skin_objects(visual_meshes(self.lod_set(("Leg_Skin", 0, 0)), "G", "HUM_F"), "_Skin", "HUM_F")

    def test_a_skin_mesh_without_skin_suffix_is_refused(self):
        # Without skin_suffix a ..._Skin mesh is drawn in the item's own material and dye (Kunoichi 1.0.0.17's red feet).
        for rows in ((("Shoe", 0, 0), ("Leg_Skin", 0, 0)),
                     (("Shoe", 0, 6), ("Leg_Skin", 0, 6), ("Shoe_LOD1", 1, 0), ("Leg_Skin_LOD1", 1, 0))):
            found = visual_meshes(self.lod_set(*rows), "G", "HUM_F")
            with self.subTest(meshes=len(rows)), self.assertRaisesRegex(ValueError, 'Leg_Skin.*"skin_suffix": "_Skin"'):
                skin_objects(found, None, "HUM_F")

    def test_a_skin_twin_shares_the_mesh_and_draws_its_own_skin(self):
        # Tiefling Female wears Body Type 1's meshes with her own skin: her visual is a copy on the same GR2.
        found = visual_meshes(self.lod_set(("Shoe", 0, 0), ("Leg_Skin", 0, 0)), "G", "HUM_F")
        skin = skin_objects(found, "_Skin", "HUM_F")
        visual = ET.Element("node", id="Resource")
        for field, value in (("ID", "vis-hum"), ("Name", "HUM_F_ARM_Coat_Body"), ("SourceFile", "Assets/HUM_F.GR2")):
            attr(visual, field, value)
        add_objects(visual, found["objects"], "mat", skin, found["lods"])
        twin = skin_twin(visual, "vis-tif", "TIF_F_ARM_Coat_Body", skin, "TIF_F")
        self.assertEqual(attributes(twin), {"ID": "vis-tif", "Name": "TIF_F_ARM_Coat_Body", "SourceFile": "Assets/HUM_F.GR2"})
        self.assertEqual([attributes(n)["MaterialID"] for n in twin.findall("children/node")],
                         ["mat", "b3b205a0-3570-c06c-65a9-df9b95afc435"])
        self.assertEqual(attributes(visual)["ID"], "vis-hum")                        # the original is untouched
        self.assertEqual(attributes(visual.findall("children/node")[1])["MaterialID"], SKIN_MATERIALS["HUM_F"])
        project = create_project(self.root / "coat", self.manifest)
        self.assertEqual(skin_twins(project, {"HUM_F": None}), {})                   # no bare skin, no twin
        (project / "art/material.json").write_text(json.dumps({"skin_suffix": "_Skin"}))
        self.assertEqual(skin_twins(project, {"HUM_F": None}), {"TIF_F": "HUM_F"})
        self.assertEqual(skin_twins(project, {"GNO_F": None}), {})
        # Body Type 3 has its own skin, and the strong tiefling is its twin (Dragon Officer, 2026-12-03)
        self.assertEqual(skin_twins(project, {"HUM_F": None, "HUM_FS": None}), {"TIF_F": "HUM_F", "TIF_FS": "HUM_FS"})
        self.assertEqual(SKIN_TWINS["TIF_FS"], ("HUM_FS", "a5789cd3-ecd6-411b-a53a-368b659bc04a"))
        self.assertEqual(skin_objects(found, "_Skin", "HUM_FS"), {k: SKIN_MATERIALS["HUM_FS"] for k in skin})

    def test_a_skin_twin_takes_its_race_from_the_human_fit(self):
        tiefling_f = "cf421f4e-107b-4ae6-86aa-090419c624a5"
        self.assertEqual(SKIN_TWINS["TIF_F"], ("HUM_F", tiefling_f))
        mine, twin = fake("mine:HUM_F"), fake("mine:TIF_F")
        # A camp parent doesn't list her: her visual is appended, with "no parent" so the game skips DefaultParent.
        entries, parents = race_entries(race_map(MAPPED, write_root_templates(self.root / "RootTemplates.lsx")),
                                        {"HUM_F": mine, "TIF_F": twin})
        self.assertEqual(entries[-1], (tiefling_f, (twin,)))
        self.assertIn((tiefling_f, ZERO), parents)
        # The underwear parent lists her: her own visual replaces the human fit there.
        inherited = RaceMap("ARM_Fixture_Underwear", ((RACES["HUM_F"], (fake("vis:HUM_F"),)), (tiefling_f, (fake("vis:TIF_F"),))),
                            "ARM_Fixture_Underwear", ((tiefling_f, ZERO),))
        entries, parents = race_entries(inherited, {"HUM_F": mine, "TIF_F": twin})
        self.assertEqual(entries, [(RACES["HUM_F"], (mine,)), (tiefling_f, (twin,))])
        self.assertEqual(parents, [(tiefling_f, ZERO)])

    def test_a_skin_twin_may_have_its_own_mesh(self):
        # TIF_F.glb beside HUM_F.glb: Tiefling Female draws it in place of the human fit (the Kunoichi top without the
        # fan her tail would pass through, 2026-12-06). Alone it is refused, and it may leave the item's layer out.
        project = create_project(self.root / "coat", self.manifest)
        folder = project / "art/mesh"
        (folder / "TIF_F.glb").write_bytes(b"glb")
        with self.assertRaisesRegex(ValueError, "TIF_F needs HUM_F's mesh"):
            meshes(project, load_manifest(project))
        (folder / "HUM_F.glb").write_bytes(b"glb")
        (folder / "HUM_M.glb").write_bytes(b"glb")
        self.assertEqual(set(meshes(project, load_manifest(project))), {"HUM_F", "HUM_M", "TIF_F"})
        (folder / "ELF_F.glb").write_bytes(b"glb")
        with self.assertRaisesRegex(ValueError, "supported body prefixes: ELF_F.glb"):
            meshes(project, load_manifest(project))
        (folder / "ELF_F.glb").unlink()
        self.assertEqual(skin_twins(project, {"HUM_F": None, "TIF_F": None}), {})
        rows = (("Top", 0, 0), ("Top_Fan", 0, 0))
        self.assertEqual(len(layer_objects(visual_meshes(self.lod_set(*rows), "G", "HUM_F"), "_Fan", "HUM_F")), 1)
        bare = visual_meshes(self.lod_set(("Top", 0, 0)), "G", "TIF_F")
        self.assertEqual(layer_objects(bare, "_Fan", "TIF_F"), set())
        with self.assertRaisesRegex(ValueError, "no mesh name ends in it"):
            layer_objects(visual_meshes(self.lod_set(("Top", 0, 0)), "G", "HUM_F"), "_Fan", "HUM_F")
        (project / "art/cloth_collider.json").write_text(json.dumps({"bodies": {"TIF_F": {"spheres": self.ARM}}}))
        self.assertEqual(set(cloth_colliders(project)), {"TIF_F"})

    ARM = [{"name": "Shoulder_L", "bone": "Shoulder_L", "position": [0.0, 0.004, -0.002], "radius": 0.054},
           {"name": "Elbow_L", "bone": "Elbow_L", "position": [0.001, 0.0, 0.003], "radius": 0.0396,
            "links": ["Shoulder_L"]}]

    def test_cloth_colliders_read_and_validate(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertEqual(cloth_colliders(project), {})
        path = project / "art/cloth_collider.json"
        path.write_text(json.dumps({"comment": "fitted", "bodies": {"HUM_F": {"spheres": self.ARM}}}))
        self.assertEqual(cloth_colliders(project), {"HUM_F": self.ARM})
        bad_link = copy.deepcopy(self.ARM)
        bad_link[1]["links"] = ["Wrist_L"]
        own_link = copy.deepcopy(self.ARM)
        own_link[0]["links"] = ["Shoulder_L"]
        twin = copy.deepcopy(self.ARM)
        twin[1]["name"] = "Shoulder_L"
        for label, spheres in {
            "no radius": [dict(self.ARM[0], radius=None)], "zero radius": [dict(self.ARM[0], radius=0)],
            "centimetres": [dict(self.ARM[0], radius=5.4)], "nan position": [dict(self.ARM[0], position=[0, float("nan"), 0])],
            "two coordinates": [dict(self.ARM[0], position=[0, 0])], "no bone": [dict(self.ARM[0], bone="")],
            "unknown link": bad_link, "self link": own_link, "duplicate name": twin, "empty": [],
        }.items():
            with self.subTest(label), self.assertRaises(ValueError):
                path.write_text(json.dumps({"bodies": {"HUM_F": {"spheres": spheres}}}))
                cloth_colliders(project)
        for label, data in {"no bodies": {}, "unknown body": {"bodies": {"ELF_Q": {"spheres": self.ARM}}},
                            "list": [self.ARM]}.items():
            with self.subTest(label), self.assertRaises(ValueError):
                path.write_text(json.dumps(data))
                cloth_colliders(project)

    def test_cloth_collider_bank_has_the_vanilla_form(self):
        bank = ET.Element("node", id="ClothColliderBank")
        add_cloth_collider(bank, "id-1", "HUM_F_ARM_Coat_Body_ClothCollider", self.ARM)
        resource = bank.find("children/node")
        self.assertEqual(resource.get("id"), "Resource")
        self.assertEqual(attributes(resource), {"ID": "id-1", "Name": "HUM_F_ARM_Coat_Body_ClothCollider"})
        spheres = resource.findall("children/node")
        self.assertEqual([s.get("id") for s in spheres], ["Spheres", "Spheres"])
        self.assertEqual(attributes(spheres[0]), {"AttachedName": "Shoulder_L", "Name": "Shoulder_L",
                                                  "Position": "0.0 0.004 -0.002", "Radius": "0.054"})
        types = {a.get("id"): a.get("type") for a in spheres[0].findall("attribute")}
        self.assertEqual(types, {"AttachedName": "FixedString", "Name": "FixedString", "Position": "fvec3",
                                 "Radius": "float"})
        self.assertIsNone(spheres[0].find("children"))
        links = spheres[1].findall("children/node")
        self.assertEqual([(n.get("id"), attributes(n)) for n in links], [("Links", {"Link": "Shoulder_L"})])

    def test_a_collider_needs_cloth_and_the_skeleton_bones(self):
        cloth = [("G.Body.0", False), ("G.Ribbons.1", True)]
        check_collider("HUM_F", self.ARM, cloth, {"Root_M", "Shoulder_L", "Elbow_L"})
        with self.assertRaisesRegex(ValueError, "no cloth"):
            check_collider("HUM_F", self.ARM, [("G.Body.0", False)], {"Shoulder_L", "Elbow_L"})
        with self.assertRaisesRegex(ValueError, "Elbow_L"):
            check_collider("HUM_F", self.ARM, cloth, {"Shoulder_L"})

    @staticmethod
    def rgba_dds(pixels, width, height):
        header = bytearray(124)
        struct.pack_into("<IIII", header, 0, 124, 0x100F, height, width)
        struct.pack_into("<I", header, 72, 32)  # pixel format size; no FourCC
        return b"DDS " + bytes(header) + bytes(pixels)

    def test_alpha_coverage_counts_cutout_and_colour_beneath(self):
        fur = [90, 70, 50, 0] * 6 + [120, 100, 80, 255] * 10
        coverage = alpha_coverage(self.rgba_dds(fur, 4, 4))
        self.assertAlmostEqual(coverage["clear"], 6 / 16)
        self.assertAlmostEqual(coverage["solid"], 10 / 16)
        self.assertAlmostEqual(coverage["colour_under_clear"], 90 / 255)
        black = alpha_coverage(self.rgba_dds([0, 0, 0, 0] * 8 + [255, 255, 255, 255] * 8, 4, 4))
        self.assertEqual(black["colour_under_clear"], 0)
        opaque = alpha_coverage(self.rgba_dds([200, 200, 200, 255] * 16, 4, 4))
        self.assertEqual(opaque["clear"], 0)
        self.assertIsNone(opaque["colour_under_clear"])

    def test_alpha_coverage_samples_a_narrow_clear_block_in_a_large_map(self):
        # The sampling stride here is 4 texels. A fixed stride sampled only columns 0, 4, ... 1020 and
        # missed the clear columns 1021-1023; Dorothy's 4096 boots lost their 160 px block that way.
        row = bytes([120, 100, 80, 255] * 1021 + [90, 70, 50, 0] * 3)
        coverage = alpha_coverage(self.rgba_dds(row * 256, 1024, 256))
        self.assertAlmostEqual(coverage["clear"], 3 / 1024)
        self.assertAlmostEqual(coverage["colour_under_clear"], 90 / 255)

    def container_config(self):
        return {"delivery": "container", "name": "Neon Campwear Bag", "description": "Both outfit pieces.",
                "template_uuid": "1df494fd-e3e5-5c1c-9cb5-6bfa5c1a5b90",
                "display_handle": new_manifest("bag", "Bag")["display_handle"],
                "description_handle": new_manifest("bag", "Bag")["description_handle"],
                "items": ["ARM_AshCourtCoat", "ARM_NeonLeggings"],
                "dependencies": [{"Folder": "NeonLeggings", "Name": "Neon Leggings and Sneakers",
                                  "UUID": "47ebabeb-3c18-4d99-8ea5-ca3ea872807b", "Version64": "36028797018963969"}]}

    def test_chest_contains_bag_and_bag_guarantees_both_pieces(self):
        loot = self.container_config()
        text = treasure_tables(self.manifest, loot)
        chest, contents = text.split(f'new treasuretable "{bag_table(self.manifest)}"')
        self.assertIn("CanMerge 1", chest)
        self.assertIn(f'I_{bag_entry(self.manifest)}', chest)
        self.assertNotIn("I_ARM_", chest)
        self.assertEqual(contents.count('new subtable "1,1"'), 2)
        for item in loot["items"]:
            self.assertEqual(contents.count(f'"I_{item}"'), 1)
        template = container_template(self.manifest, loot)
        self.assertEqual(template.find(".//node[@id='InventoryItem']/attribute").get("value"), bag_table(self.manifest))

    def test_container_localization_and_dependency_are_generated_together(self):
        project = create_project(self.root / "coat", self.manifest)
        loot = self.container_config()
        (project / "loot.json").write_text(json.dumps(loot))
        src = write_generated(project, self.manifest, DEP)
        bank = ET.parse(src / "Mods/AshCourtCoat/Localization/English/english.xml")
        contents = {n.get("contentuid"): n.text for n in bank.getroot()}
        self.assertEqual(contents[loot["display_handle"]], loot["name"])
        self.assertEqual(contents[loot["description_handle"]], loot["description"])
        meta = ET.parse(src / "Mods/AshCourtCoat/meta.lsx")
        dependencies = meta.findall(".//node[@id='Dependencies']/children/node")
        self.assertEqual([attributes(d)["Folder"] for d in dependencies], ["GustavX", "NeonLeggings"])
        self.assertTrue((src / f'Public/AshCourtCoat/RootTemplates/{loot["template_uuid"]}.lsx').exists())
        self.assertTrue((src / "Public/AshCourtCoat/Stats/Generated/Data/Object.txt").exists())

    def test_companion_can_disable_loose_chest_delivery(self):
        project = create_project(self.root / "coat", self.manifest)
        (project / "loot.json").write_text('{"delivery":"none"}')
        src = write_generated(project, self.manifest, DEP)
        treasure = src / "Public/AshCourtCoat/Stats/Generated/TreasureTable.txt"
        self.assertFalse(treasure.read_text().strip())

    def test_loot_changes_invalidate_the_build_receipt(self):
        project = create_project(self.root / "coat", self.manifest)
        original = source_hash(project)
        (project / "loot.json").write_text(json.dumps(self.container_config()))
        self.assertNotEqual(original, source_hash(project))

    def test_container_required_paths_include_object_and_bag_template(self):
        loot = self.container_config()
        paths = required_paths(self.manifest, loot)
        self.assertEqual(len(paths), 8)
        self.assertIn(f'Public/AshCourtCoat/RootTemplates/{loot["template_uuid"]}.lsf', paths)
        self.assertIn("Public/AshCourtCoat/Stats/Generated/Data/Object.txt", paths)

    def test_loot_config_rejects_duplicate_or_injected_contents(self):
        project = create_project(self.root / "coat", self.manifest)
        path = project / "loot.json"
        for items in (["ARM_Coat", "ARM_Coat"], ['ARM_Coat"\nnew treasuretable "Other'], []):
            loot = self.container_config()
            loot["items"] = items
            path.write_text(json.dumps(loot))
            with self.subTest(items=items), self.assertRaises(ValueError):
                loot_settings(project)


    def test_icon_art_is_the_one_png_in_art_icon(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertIsNone(icon_source(project))
        first = icon_png(project / "art/icon/Coat.png")
        self.assertEqual(icon_source(project), first)
        icon_png(project / "art/icon/Coat2.png")
        with self.assertRaisesRegex(ValueError, "one PNG"):
            icon_source(project)
        (project / "art/icon/Coat2.png").unlink()
        (project / "art/icon/Coat.jpg").write_bytes(b"jpeg")
        with self.assertRaisesRegex(ValueError, "PNG with real alpha"):
            icon_source(project)

    def test_icon_art_must_be_square_large_and_truly_transparent(self):
        for name, kwargs, message in (("wide", {"size": (512, 400)}, "square"), ("small", {"size": (256, 256)}, "512"),
                                      ("flat", {"mode": "RGB"}, "alpha"), ("green", {"corner": 255}, "corners")):
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                load_icon(icon_png(self.root / f"{name}.png", **kwargs))
        # Background-removal haze (alpha below 16) is cleared; the item is untouched.
        image = load_icon(icon_png(self.root / "haze.png", corner=10, haze=12))
        self.assertEqual(image.getpixel((0, 0))[3], 0)
        self.assertEqual(image.getpixel((64, 3))[3], 0)
        self.assertEqual(image.getpixel((256, 256)), (200, 30, 40, 255))

    def test_scaled_icons_fill_clear_pixels_with_the_object_colour(self):
        small = scaled(load_icon(icon_png(self.root / "disc.png")), 64)
        red, green, blue, alpha = small.getpixel((0, 0))
        self.assertEqual(alpha, 0)
        self.assertGreater(red, 150)       # the disc's colour, not black or the old green background
        self.assertLess(green, 80)
        red, green, blue, alpha = small.getpixel((32, 32))
        self.assertEqual(alpha, 255)
        self.assertLess(max(abs(red - 200), abs(green - 30), abs(blue - 40)), 6)

    def test_icon_index_and_bank_name_the_same_sheet(self):
        sheet_id = asset_uuid(self.manifest, "icon-sheet")
        index, bank = sheet_index(self.manifest, sheet_id), sheet_bank(self.manifest, sheet_id)
        self.assertEqual([r.get("id") for r in index.findall("region")], ["TextureAtlasInfo", "IconUVList"])
        uv = attributes(index.find(".//node[@id='IconUV']"))
        self.assertEqual(uv["MapKey"], "Item_ARM_AshCourtCoat")
        self.assertEqual([float(uv[k]) for k in ("U1", "U2", "V1", "V2")], [0.5 / 64, 63.5 / 64, 0.5 / 64, 63.5 / 64])
        path = attributes(index.find(".//node[@id='TextureAtlasPath']"))
        self.assertEqual(path["Path"], "Assets/Textures/Icons/AshCourtCoat_Icons.dds")
        resource = attributes(bank.find(".//node[@id='Resource']"))
        self.assertEqual(path["UUID"], resource["ID"])
        self.assertEqual(resource["SourceFile"], "Public/AshCourtCoat/" + path["Path"])
        self.assertEqual((resource["SRGB"], resource["Type"]), ("True", "0"))

    def test_root_template_names_the_custom_icon_only_with_icon_art(self):
        project = create_project(self.root / "coat", self.manifest)
        template = project / f'src/Public/AshCourtCoat/RootTemplates/{self.manifest["template_uuid"]}.lsx'
        icon = lambda: attributes(ET.parse(template).find(".//node[@id='GameObjects']"))["Icon"]
        write_generated(project, self.manifest, DEP)
        self.assertEqual(icon(), self.manifest["icon"])
        icon_png(project / "art/icon/Coat.png")
        write_generated(project, self.manifest, DEP)
        self.assertEqual(icon(), icon_name(self.manifest))

    def test_pak_requires_icon_files_when_the_item_has_icon_art(self):
        project = create_project(self.root / "coat", self.manifest)
        icon_png(project / "art/icon/Coat.png")
        expected = {"Public/AshCourtCoat/Assets/Textures/Icons/AshCourtCoat_Icons.dds",
                    "Public/AshCourtCoat/GUI/AshCourtCoat_Icons.lsx",
                    "Public/AshCourtCoat/Content/UI/[PAK]_UI/Icons.lsf"}
        expected |= {f"Mods/AshCourtCoat/GUI/{folder}/Item_ARM_AshCourtCoat.DDS" for folder, _, _ in LOOSE}
        expected.add("Mods/AshCourtCoat/GUI/metadata.lsf")
        self.assertEqual(icon_files(self.manifest), expected)
        paths = required_paths(self.manifest)
        with patch("bg3outfits.build.package_paths", return_value=paths), self.assertRaisesRegex(ValueError, "Icons"):
            verify_pak(Path("sample.pak"), self.manifest, project=project)
        with patch("bg3outfits.build.package_paths", return_value=paths | expected):
            verify_pak(Path("sample.pak"), self.manifest, project=project)

    def test_built_icon_files_match_their_pak_paths_alone_and_in_a_bundle(self):
        bundle, first, second, data = self.bundle_fixture()
        icon_png(first / "art/icon/Coat.png")
        write_generated(first, self.manifest, DEP)
        scratch = self.root / "scratch"
        scratch.mkdir()
        with patch("bg3outfits.icons.write_dds", side_effect=fake_dds):
            self.assertEqual(build_icon(first, self.manifest, first / "src", scratch), ["Item_ARM_AshCourtCoat"])
        self.assertLessEqual(icon_files(self.manifest), staged(first / "src"))
        src = assemble(bundle, data, DEP)
        member_paths = icon_files(self.manifest, bundle="Pair")
        self.assertLessEqual(member_paths, staged(src))
        self.assertLessEqual(member_paths, required_bundle_paths(bundle, data))
        shared = {"Mods/Pair/GUI/metadata.lsf"}      # one file for every member's loose icons
        self.assertFalse((icon_files(load_manifest(second), bundle="Pair") - shared) & required_bundle_paths(bundle, data))
        index = ET.parse(src / "Public/Pair/GUI/AshCourtCoat_Icons.lsx")
        bank = ET.parse(src / "Public/Pair/Content/UI/[PAK]_UI/AshCourtCoat_Icons.lsx")
        path = attributes(index.find(".//node[@id='TextureAtlasPath']"))
        resource = attributes(bank.find(".//node[@id='Resource']"))
        self.assertEqual(path["Path"], "Assets/AshCourtCoat/Textures/Icons/AshCourtCoat_Icons.dds")
        self.assertEqual(resource["SourceFile"], "Public/Pair/" + path["Path"])
        self.assertEqual(path["UUID"], resource["ID"])
        self.assertEqual(path["UUID"], asset_uuid(self.manifest, "icon-sheet"))
        self.assertEqual(dds_width(src / "Public/Pair/Assets/AshCourtCoat/Textures/Icons/AshCourtCoat_Icons.dds"), 64)
        for folder, size, _ in LOOSE:
            self.assertEqual(dds_width(src / f"Mods/Pair/GUI/{folder}/Item_ARM_AshCourtCoat.DDS"), size)
        # One metadata file for the bundle, listing the high-res loose icons only, as vanilla's does.
        self.assertEqual(len(list(src.rglob("metadata.lsx"))), 1)
        entries = {attributes(o)["MapKey"]: attributes(o.find("children/node[@id='entries']"))
                   for o in ET.parse(src / "Mods/Pair/GUI/metadata.lsx").iter("node") if o.get("id") == "Object"}
        self.assertEqual(entries, {
            "Assets/Tooltips/ItemIcons/Item_ARM_AshCourtCoat.png": {"h": "380", "mipcount": "1", "w": "380"},
            "Assets/ControllerUIIcons/items_png/Item_ARM_AshCourtCoat.png": {"h": "144", "mipcount": "1", "w": "144"}})

    def test_container_icon_art_needs_a_container(self):
        project = create_project(self.root / "coat", self.manifest)
        self.assertIsNone(container_icon_source(project))
        art = icon_png(project / "art/container-icon/Bag.png")
        with self.assertRaisesRegex(ValueError, "delivers no container"):
            container_icon_source(project)
        (project / "loot.json").write_text(json.dumps(self.container_config()))
        self.assertEqual(container_icon_source(project), art)
        icon_png(project / "art/container-icon/Bag2.png")
        with self.assertRaisesRegex(ValueError, "one PNG"):
            container_icon_source(project)
        (project / "art/container-icon/Bag2.png").unlink()
        # The sheet holds the item's icon first, then its container's; either can stand alone.
        self.assertEqual(icon_cells(project, self.manifest), [("Item_LOOT_AshCourtCoat_Bag", art)])
        item = icon_png(project / "art/icon/Coat.png")
        self.assertEqual(icon_cells(project, self.manifest),
                         [("Item_ARM_AshCourtCoat", item), ("Item_LOOT_AshCourtCoat_Bag", art)])

    def test_new_items_and_containers_have_no_rarity(self):
        # An Uncommon slot is framed in green in game.
        self.assertEqual(new_manifest("coat", "Coat")["rarity"], "Common")
        self.assertIn('data "Rarity" "Common"', stats(new_manifest("coat", "Coat")))
        self.assertNotIn("Rarity", container_stats(self.manifest, self.container_config()))

    def test_container_frame_is_drawn_into_the_slot_icons(self):
        project = create_project(self.root / "coat", self.manifest)
        loot = self.container_config()
        loot["icon_frame"] = "#CE84A2"
        (project / "loot.json").write_text(json.dumps(loot))
        with self.assertRaisesRegex(ValueError, "no icon to draw it in"):
            icon_cells(project, self.manifest)
        icon_png(project / "art/icon/Coat.png")
        icon_png(project / "art/container-icon/Bag.png")
        images = {}

        def keep(image, target, fmt, work):
            images[target.relative_to(project / "src").as_posix()] = image
            fake_dds(image, target, fmt, work)
        write_generated(project, self.manifest, DEP)
        scratch = self.root / "scratch"
        scratch.mkdir()
        with patch("bg3outfits.icons.write_dds", side_effect=keep):
            build_icon(project, self.manifest, project / "src", scratch)
        sheet = next(i for p, i in images.items() if p.endswith("_Icons.dds"))
        self.assertEqual(sheet.getpixel((0, 32))[3], 0)            # the item's cell has no frame
        self.assertEqual(sheet.getpixel((64, 32)), (0xCE, 0x84, 0xA2, 191))
        self.assertEqual(sheet.getpixel((127, 63)), (0xCE, 0x84, 0xA2, 191))
        for path, image in images.items():
            if "Bag" in path:
                self.assertEqual(image.getpixel((0, image.height // 2))[3], 191 if "Controller" in path else 0)
        for bad in ("pink", "#CE84A", 5):
            loot["icon_frame"] = bad
            (project / "loot.json").write_text(json.dumps(loot))
            with self.assertRaisesRegex(ValueError, "icon_frame"):
                loot_settings(project)
        (project / "loot.json").write_text(json.dumps({"delivery": "none", "icon_frame": "#CE84A2"}))
        with self.assertRaisesRegex(ValueError, "icon_frame"):
            loot_settings(project)

    def test_sheet_index_gives_each_icon_its_own_cell(self):
        names = [icon_name(self.manifest), container_icon_name(self.manifest)]
        index = sheet_index(self.manifest, asset_uuid(self.manifest, "icon-sheet"), names)
        size = attributes(index.find(".//node[@id='TextureAtlasTextureSize']"))
        self.assertEqual((size["Width"], size["Height"]), ("128", "64"))
        cell = attributes(index.find(".//node[@id='TextureAtlasIconSize']"))
        self.assertEqual((cell["Width"], cell["Height"]), ("64", "64"))
        uvs = [attributes(n) for n in index.iter("node") if n.get("id") == "IconUV"]
        self.assertEqual([uv["MapKey"] for uv in uvs], names)
        # Inset half a texel inside each cell, as Bagception's verified sheet and vanilla's are.
        self.assertEqual([[float(uv[k]) for k in ("U1", "U2", "V1", "V2")] for uv in uvs],
                         [[0.5 / 128, 63.5 / 128, 0.5 / 64, 63.5 / 64], [64.5 / 128, 127.5 / 128, 0.5 / 64, 63.5 / 64]])

    def test_container_template_names_the_custom_icon_only_with_art(self):
        project = create_project(self.root / "coat", self.manifest)
        loot = self.container_config()
        (project / "loot.json").write_text(json.dumps(loot))
        template = project / f'src/Public/AshCourtCoat/RootTemplates/{loot["template_uuid"]}.lsx'
        icon = lambda: attributes(ET.parse(template).find(".//node[@id='GameObjects']"))["Icon"]
        write_generated(project, self.manifest, DEP)
        self.assertEqual(icon(), BACKPACK_ICON)
        icon_png(project / "art/container-icon/Bag.png")
        write_generated(project, self.manifest, DEP)
        self.assertEqual(icon(), "Item_LOOT_AshCourtCoat_Bag")
        item = project / f'src/Public/AshCourtCoat/RootTemplates/{self.manifest["template_uuid"]}.lsx'
        self.assertEqual(attributes(ET.parse(item).find(".//node[@id='GameObjects']"))["Icon"], self.manifest["icon"])

    def test_container_icon_shares_the_sheet_alone_and_in_a_bundle(self):
        bundle, first, second, data = self.bundle_fixture()
        (first / "loot.json").write_text(json.dumps(self.container_config()))
        icon_png(first / "art/icon/Coat.png")
        icon_png(first / "art/container-icon/Bag.png")
        write_generated(first, self.manifest, DEP)
        scratch = self.root / "scratch"
        scratch.mkdir()
        names = ["Item_ARM_AshCourtCoat", "Item_LOOT_AshCourtCoat_Bag"]
        with patch("bg3outfits.icons.write_dds", side_effect=fake_dds):
            self.assertEqual(build_icon(first, self.manifest, first / "src", scratch), names)
        alone = icon_files(self.manifest, names=names)
        self.assertLessEqual({f"Mods/AshCourtCoat/GUI/{folder}/Item_LOOT_AshCourtCoat_Bag.DDS" for folder, _, _ in LOOSE},
                             alone)
        self.assertLessEqual(alone, staged(first / "src"))
        self.assertEqual(dds_width(first / "src/Public/AshCourtCoat/Assets/Textures/Icons/AshCourtCoat_Icons.dds"), 128)
        paths = required_paths(self.manifest, loot_settings(first))
        with patch("bg3outfits.build.package_paths", return_value=paths | icon_files(self.manifest)), \
                self.assertRaisesRegex(ValueError, "Item_LOOT_AshCourtCoat_Bag"):
            verify_pak(Path("sample.pak"), self.manifest, project=first)
        with patch("bg3outfits.build.package_paths", return_value=paths | alone):
            verify_pak(Path("sample.pak"), self.manifest, project=first)
        src = assemble(bundle, data, DEP)
        member_paths = icon_files(self.manifest, bundle="Pair", names=names)
        self.assertLessEqual(member_paths, staged(src))
        self.assertLessEqual(member_paths, required_bundle_paths(bundle, data))
        for folder, size, _ in LOOSE:
            self.assertEqual(dds_width(src / f"Mods/Pair/GUI/{folder}/Item_LOOT_AshCourtCoat_Bag.DDS"), size)
        uvs = [attributes(n)["MapKey"] for n in ET.parse(src / "Public/Pair/GUI/AshCourtCoat_Icons.lsx").iter("node")
               if n.get("id") == "IconUV"]
        self.assertEqual(uvs, names)
        bag = src / f'Public/Pair/RootTemplates/{self.container_config()["template_uuid"]}.lsx'
        self.assertEqual(attributes(ET.parse(bag).find(".//node[@id='GameObjects']"))["Icon"], names[1])
        keys = {attributes(o)["MapKey"] for o in ET.parse(src / "Mods/Pair/GUI/metadata.lsx").iter("node")
                if o.get("id") == "Object"}
        self.assertEqual(keys, {f"Assets/{folder}/{name}.png" for folder in ("Tooltips/ItemIcons", "ControllerUIIcons/items_png")
                                for name in names})

    def test_listing_html_takes_the_full_description_only(self):
        listing = ("# Listing\n\n## Short summary\n\nNot in the page.\n\n## Full description\n\n"
                   "### Credits\n\nBy **The Wizard of Odd**: [the shorts](https://www.youtube.com/@wizzardofodd), "
                   "*all* credit <theirs> & more.\n\n- one\n  continued\n- two\n\n## Images\n\nNot in the page.\n")
        page = listing_html.to_html(listing_html.description(listing))
        self.assertEqual(page, '<h2>Credits</h2>\n<p>By <strong>The Wizard of Odd</strong>: '
                               '<a href="https://www.youtube.com/@wizzardofodd">the shorts</a>, <em>all</em> credit '
                               '&lt;theirs&gt; &amp; more.</p>\n<ul>\n  <li>one continued</li>\n  <li>two</li>\n</ul>\n')
        # Only https links become anchors; anything else stays text.
        self.assertNotIn("<a", listing_html.inline("[x](javascript:alert(1))"))
        with self.assertRaisesRegex(ValueError, "no"):
            listing_html.description("# Listing\n\n## Short summary\n\nText.\n")


class BodyReferenceToolTests(unittest.TestCase):
    """The body tools must not overwrite local reference data on a mistyped or partial command."""

    @staticmethod
    def body_map():
        spec = importlib.util.spec_from_file_location("body_map", Path(__file__).resolve().parents[1] / "tools/body_map.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "tools/body_map.py needs numpy")
    def test_body_map_stops_on_arguments_it_does_not_take_before_building(self):
        body_map = self.body_map()
        with tempfile.TemporaryDirectory() as tmp:
            bodies = Path(tmp)
            for name in ("HUM_F", "GNO_F"):
                (bodies / name).mkdir()
                (bodies / name / f"{name}_NKD_Body_A.gltf").write_text("{}", encoding="utf-8")
            with patch.object(body_map, "BODIES", bodies), patch.object(body_map, "build") as build:
                # The old parsing rebuilt the default HUM_F -> HUM_FS map for every one of these.
                for argv in ([], ["--help"], ["HUM_F"], ["HUM_F", "GNO_F", "--bonescale"], ["HUM_F", "GNO_F", "--bone"],
                             ["HUM_F", "GNO_F", "HUM_FS"], ["HUM_F", "HUM_F"], ["HUM_F", "HFL_F"]):
                    with self.subTest(argv=argv), contextlib.redirect_stdout(io.StringIO()), \
                            contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                        body_map.main(argv)
                build.assert_not_called()
                body_map.main(["HUM_F", "GNO_F", "--bone-scale"])
                build.assert_called_once_with("HUM_F", "GNO_F", bone_scale=True)
                build.reset_mock()
                body_map.main(["HUM_F", "GNO_F"])
                build.assert_called_once_with("HUM_F", "GNO_F", bone_scale=False)

    def test_reference_bodies_keeps_the_records_of_bodies_not_named(self):
        gnome = "Generated/Public/Shared/Assets/Characters/_Models/Gnomes/_Female/Resources/GNO_F_NKD_Body_A.GR2"
        listing = {gnome: 5, "Generated/Public/Shared/Assets/Characters/_Models/_Creatures/X/GNO_F_NKD_Body_A.GR2": 5}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "reference/game/bodies"
            (folder / "HUM_F").mkdir(parents=True)
            (folder / "HUM_F/HUM_F_NKD_Body_A.GR2").write_bytes(b"human")
            old = [{"body": "HUM_M", "pak": "Models.pak", "path": "gone", "sha256": "0"},
                   {"body": "HUM_F", "pak": "Models.pak", "path": "kept", "sha256": "1"},
                   {"body": "GNO_F", "pak": "Models.pak", "path": "stale", "sha256": "2"}]
            (folder / "manifest.json").write_text(json.dumps(old), encoding="utf-8")

            def fake_extract(package, internal, dest):
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(b"gnome")
                return dest

            with patch.object(reference_module, "ROOT", root), \
                    patch.object(reference_module, "index", return_value=listing), \
                    patch.object(reference_module, "extract", side_effect=fake_extract):
                files = reference_module.bodies(["GNO_F"], convert=False)
            self.assertEqual(files, [folder / "GNO_F/GNO_F_NKD_Body_A.GR2"])
            records = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            # GNO_F is replaced, HUM_F kept as it was, HUM_M dropped because its GR2 is gone.
            self.assertEqual(records, [{"body": "GNO_F", "pak": "Models.pak", "path": gnome,
                                        "sha256": hashlib.sha256(b"gnome").hexdigest()}, old[1]])

            # A manifest it can't read stops the run before anything is extracted.
            (folder / "manifest.json").write_text("not json", encoding="utf-8")
            with patch.object(reference_module, "ROOT", root), \
                    patch.object(reference_module, "index", return_value=listing), \
                    patch.object(reference_module, "extract") as extract:
                with self.assertRaisesRegex(ValueError, "fix or delete it"):
                    reference_module.bodies(["GNO_F"], convert=False)
                extract.assert_not_called()


class DentLibTests(unittest.TestCase):
    """dentlib.find_dents on a flat grid and a curved one (the rule: .claude/skills/bg3-outfit-blender/scripts/dentlib.py)."""

    @staticmethod
    def grid(n, step, bump=0.0, radius=None):
        import numpy as np
        xs = np.arange(n) * step
        X, Y = np.meshgrid(xs, xs)
        Z = np.zeros_like(X) if radius is None else radius - np.sqrt(radius ** 2 - (X - xs.mean()) ** 2)
        c = n // 2
        Z[c, c] -= bump
        co = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
        idx = lambda i, j: i * n + j     # noqa: E731
        quads = [(idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)) for i in range(n - 1) for j in range(n - 1)]
        q = np.array(quads)
        p = co[q]
        fnormal = np.cross(p[:, 1] - p[:, 0], p[:, 3] - p[:, 0])
        farea = np.linalg.norm(fnormal, axis=1)
        fnormal /= farea[:, None]
        edges = {}
        loop_vert, loop_face, loop_edge = [], [], []
        for f, quad in enumerate(quads):
            for k in range(4):
                a, b = quad[k], quad[(k + 1) % 4]
                e = edges.setdefault((min(a, b), max(a, b)), len(edges))
                loop_vert.append(a)
                loop_face.append(f)
                loop_edge.append(e)
        return (co, np.array(sorted(edges, key=edges.get)), fnormal, farea, np.array(loop_vert), np.array(loop_face),
                np.array(loop_edge))

    def test_a_dimple_on_dense_cloth_is_found_and_flat_cloth_is_not(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
        import dentlib
        flat = dentlib.find_dents(*self.grid(21, 0.004))
        self.assertEqual(flat["clusters"], [])
        self.assertGreater(flat["dense"], 100)
        dimple = dentlib.find_dents(*self.grid(21, 0.004, bump=0.0055))
        self.assertEqual(len(dimple["clusters"]), 1)
        self.assertGreater(dimple["clusters"][0]["depth_mm"], 5.0)
        self.assertAlmostEqual(dimple["clusters"][0]["centre"][0], 0.04, places=3)

    def test_ordinary_curvature_and_coarse_meshes_are_not_dents(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
        import dentlib
        curved = dentlib.find_dents(*self.grid(21, 0.004, radius=0.1))
        self.assertEqual(curved["clusters"], [])
        coarse = dentlib.find_dents(*self.grid(21, 0.04, bump=0.02))
        self.assertEqual((coarse["dense"], coarse["clusters"]), (0, []))


class LayerLibTests(unittest.TestCase):
    """layerlib's plain-numpy parts (.claude/skills/bg3-outfit-blender/scripts/layerlib.py): the hanging column and the
    band placed by section."""

    @classmethod
    def setUpClass(cls):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
        import layerlib
        cls.ll = layerlib

    def test_the_upper_envelope_bridges_a_hollow_and_keeps_the_bulges(self):
        ll = self.ll
        # a leg's side: thigh 0.09, a hollow behind the knee 0.05, calf 0.07, ankle 0.04
        H = ll.upper_envelope([(0.1, 0.04), (0.3, 0.07), (0.5, 0.05), (0.7, 0.09)])
        self.assertEqual(H, [(0.1, 0.04), (0.3, 0.07), (0.7, 0.09)])
        self.assertAlmostEqual(ll.envelope_at(H, 0.5), 0.08)          # the tape line over the hollow, not 0.05
        self.assertEqual((ll.envelope_at(H, 0.0), ll.envelope_at(H, 0.9)), (0.04, 0.09))

    def test_a_column_is_never_inside_the_limb_it_was_read_from(self):
        import math
        ll = self.ll
        polar = [(-math.pi + 2 * math.pi * (k + 0.5) / 12, 0.06 + 0.02 * math.sin(9 * z), z)
                 for k in range(12) for z in [0.1 + 0.01 * i for i in range(60)]]
        env = ll.column_envelopes(polar, n=12, dz=0.01)
        for t, r, z in polar:
            self.assertGreaterEqual(ll.column_radius(env, t, z), r - 1e-9)
        self.assertIsNone(ll.column_radius([None] * 12, 0.0, 0.3))

    def test_a_section_is_cut_where_the_half_plane_meets_the_triangles(self):
        import numpy as np
        ll = self.ll
        tri = np.array([[[-10.0, 0.08, 1.60], [10.0, 0.08, 1.60], [10.0, 0.08, 1.62]],      # crosses azimuth 0
                        [[20.0, 0.09, 1.60], [30.0, 0.09, 1.60], [30.0, 0.09, 1.62]]])      # does not
        segs, labs = ll.cut_section(tri, np.array([2, 0]), 0.0)
        self.assertEqual((segs.shape, list(labs)), ((1, 2, 2), [2]))
        self.assertTrue(np.allclose(sorted(segs[0][:, 1]), [1.60, 1.61]) and np.allclose(segs[0][:, 0], 0.08))
        self.assertTrue(np.allclose(ll.segment_distance(segs, np.array([[0.09, 1.605], [0.08, 1.70]])), [0.01, 0.09]))

    def test_a_band_section_is_placed_clear_of_the_surfaces_and_in_the_open(self):
        import numpy as np
        ll = self.ll
        GR, GZ = np.arange(0.05, 0.12, 0.0005), np.arange(1.58, 1.70, 0.0005)
        # a collar's wall at r 0.07 from z 1.60 to 1.66, and a fall lying out over it from its top
        segs = np.array([[[0.07, 1.60], [0.07, 1.66]], [[0.07, 1.66], [0.10, 1.64]]])
        labs = np.array([2, 0])
        RR, ZZ = np.meshgrid(GR, GZ, indexing="ij")
        D = ll.segment_distance(segs, np.stack([RR.ravel(), ZZ.ravel()], 1)).reshape(RR.shape)
        first = ll.first_above(segs, labs, GR, GZ)
        self.assertEqual(first[np.searchsorted(GR, 0.085), np.searchsorted(GZ, 1.62)], 0)     # under the fall
        self.assertEqual(first[np.searchsorted(GR, 0.11), np.searchsorted(GZ, 1.62)], -1)     # in the open
        ok = (first == -1) & (RR > 0.07)
        thetas = np.radians(np.arange(-104.0, -3.0, 4.0))
        fit = ll.place_section(D, ok, GR, GZ, (0.02, 0.014), 0.006, 0.002, thetas, lambda C: C[:, 0], step=0.0005)
        r, z, th, L = fit
        self.assertEqual(L, 0.02)
        for s in np.linspace(-0.007, 0.007, 9):                        # its core is clear by half its thickness + the gap
            p = np.array([[r + s * np.cos(th), z + s * np.sin(th)]])
            self.assertGreaterEqual(ll.segment_distance(segs, p)[0], 0.005 - 0.0006)
        self.assertGreater(r, 0.07)
        self.assertIsNone(ll.place_section(D, np.zeros_like(ok), GR, GZ, (0.02,), 0.006, 0.002, thetas, lambda C: C[:, 0]))


class SharedTextureTests(unittest.TestCase):
    """An item split from another reads its maps (material.json "textures_from"), and a bundle keeps one DDS set."""

    def _project(self, root, name, textures=True, material=None):
        d = Path(root) / name
        (d / "art/textures").mkdir(parents=True)
        if textures:
            for kind in ("BM", "NM", "PM"):
                (d / "art/textures" / f"{kind}.png").write_bytes(b"png" + kind.encode())
        if material is not None:
            (d / "art/material.json").write_text(json.dumps(material), encoding="utf-8")
        return d

    def test_textures_from_reads_the_sibling(self):
        with tempfile.TemporaryDirectory() as root:
            self._project(root, "base")
            split = self._project(root, "split", textures=False, material={"textures_from": "base"})
            self.assertEqual(texture_source(split, "HUM_F", "BM"), Path(root) / "base/art/textures/BM.png")

    def test_textures_from_refuses_bad_settings(self):
        with tempfile.TemporaryDirectory() as root:
            self._project(root, "base")
            for name, material, textures in (("a", {"textures_from": "missing"}, False),
                                             ("b", {"textures_from": "b"}, False),
                                             ("c", {"textures_from": "base"}, True),
                                             ("d", {"textures_from": "Bad Name"}, False)):
                d = self._project(root, name, textures=textures, material=material)
                with self.assertRaises(ValueError, msg=name):
                    material_settings(d)

    def test_bundle_keeps_one_copy_of_identical_dds(self):
        with tempfile.TemporaryDirectory() as root:
            src = Path(root) / "src"
            assets = src / "Public/Mod/Assets"
            for member, payload in (("A", b"same"), ("B", b"same"), ("C", b"other")):
                (assets / member).mkdir(parents=True)
                (assets / member / "HUM_F_BM.DDS").write_bytes(payload)
            bank = src / "Public/Mod/Content/[PAK]_Mod"
            bank.mkdir(parents=True)
            res = "".join(f'<node id="Resource"><attribute id="ID" type="FixedString" value="tex-{m}"/>'
                          f'<attribute id="SourceFile" type="LSString" value="Public/Mod/Assets/{m}/HUM_F_BM.DDS"/></node>'
                          for m in "ABC")
            (bank / "Textures.lsx").write_text(
                f'<save><region id="TextureBank"><node id="TextureBank"><children>{res}</children></node></region></save>',
                encoding="utf-8")
            (bank / "Materials.lsx").write_text(
                '<save><node id="Texture2DParameters"><attribute id="ID" type="FixedString" value="tex-B"/></node>'
                '<node id="Texture2DParameters"><attribute id="ID" type="FixedString" value="tex-C"/></node></save>',
                encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(share_textures(src, "Mod"), 1)
            self.assertTrue((assets / "A/HUM_F_BM.DDS").is_file())
            self.assertFalse((assets / "B/HUM_F_BM.DDS").exists())
            self.assertTrue((assets / "C/HUM_F_BM.DDS").is_file())
            textures = (bank / "Textures.lsx").read_text(encoding="utf-8")
            self.assertNotIn("tex-B", textures)
            materials = (bank / "Materials.lsx").read_text(encoding="utf-8")
            self.assertIn('"tex-A"', materials)
            self.assertIn('"tex-C"', materials)
            self.assertNotIn('"tex-B"', materials)

    def test_bundle_keeps_the_first_members_copy_of_shared_dds(self):
        with tempfile.TemporaryDirectory() as root:
            src = Path(root) / "src"
            assets = src / "Public/Mod/Assets"
            for member in ("Top", "CropTop"):
                (assets / member).mkdir(parents=True)
                (assets / member / "HUM_F_BM.DDS").write_bytes(b"same")
            bank = src / "Public/Mod/Content/[PAK]_Mod"
            bank.mkdir(parents=True)
            res = "".join(f'<node id="Resource"><attribute id="ID" type="FixedString" value="tex-{m}"/>'
                          f'<attribute id="SourceFile" type="LSString" value="Public/Mod/Assets/{m}/HUM_F_BM.DDS"/></node>'
                          for m in ("Top", "CropTop"))
            (bank / "Textures.lsx").write_text(
                f'<save><region id="TextureBank"><node id="TextureBank"><children>{res}</children></node></region></save>',
                encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(share_textures(src, "Mod", ["Top", "CropTop"]), 1)
            self.assertTrue((assets / "Top/HUM_F_BM.DDS").is_file())
            self.assertFalse((assets / "CropTop/HUM_F_BM.DDS").exists())


if __name__ == "__main__":
    unittest.main()
