import copy
import json
import struct
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from bg3outfits.assets import (meshes, texture_source, content_dir, alpha_coverage, vertex_color_mask,
                               visual_meshes, add_objects, cloth_colliders, check_collider, add_cloth_collider)
from bg3outfits.build import required_paths, verify_pak, source_hash
from bg3outfits.deploy import enable_profile, disable_profile, renamed_paks
from bg3outfits.bundle import load_bundle, members, assemble, required_bundle_paths
from bg3outfits.generate import write_generated, root_template, localization, metadata, stats, gustav_dependency
from bg3outfits.model import new_manifest, validate, version64, create_project, load as load_manifest
from bg3outfits.xmlio import attributes
from bg3outfits.tools import decode
from bg3outfits.material import settings as material_settings, preset_uuid, shader_file
from bg3outfits.loot import settings as loot_settings, bag_entry, bag_table, treasure_tables, container_template

DEP = {"Folder": "GustavX", "Name": "GustavX", "UUID": "cb555efe-2d9e-131f-8195-a89329d218ea",
       "Version64": "145241946983300916"}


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

    def test_equipment_mapping_matches_vanilla_shape(self):
        template = root_template(self.manifest, {"HUM_F": self.manifest["uuid"]})
        self.assertIsNone(template.find(".//attribute[@id='VisualTemplate']"))
        obj = template.find(".//node[@id='Visuals']/children/node[@id='Object']")
        self.assertEqual(attributes(obj)["MapKey"], "71180b76-5752-4a97-b71f-911a69197f58")
        self.assertEqual(attributes(obj.find("./children/node[@id='MapValue']"))["Object"], self.manifest["uuid"])
        self.assertIsNone(obj.find("./children/node[@id='MapValue']/children"))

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

    def test_resource_banks_live_in_a_pak_folder_the_game_loads(self):
        self.assertEqual(content_dir("AshCourtCoat"), "Public/AshCourtCoat/Content/[PAK]_AshCourtCoat")

    def test_bundle_hash_detects_member_changes_and_rejects_escape(self):
        bundle, first, second, data = self.bundle_fixture()
        before = source_hash(bundle)
        (second / "art/source/edit.blend").write_bytes(b"edit")
        self.assertNotEqual(before, source_hash(bundle))
        data["projects"] = ["../outside"]
        (bundle / "bundle.json").write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            members(bundle)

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
        template = root_template(self.manifest, {"HUM_F": self.manifest["uuid"]}, dye_preset=True)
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
            "lod": (self.readback(("Body", self.SKINNED, {"LOD": 1}, [0, 0, 0], [1, 1, 1])), "LOD"),
            "lod distance": (self.readback(("Body", self.SKINNED, {"LODDistance": 8}, [0, 0, 0], [1, 1, 1])), "LOD"),
            "unpainted cloth": (self.readback(body, ("R", self.SKINNED, {"Cloth": True}, [0, 0, 0], [1, 1, 1])),
                                "COLOR_0"),
            "only cloth": (self.readback(("R", self.SKINNED + ("COLOR_0",), {"Cloth": True}, [0, 0, 0], [1, 1, 1])),
                           "every mesh is cloth"),
        }
        for name, (gltf, message) in cases.items():
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                visual_meshes(gltf, "G", "HUM_F")

    def test_cloth_proxy_mapping_names_each_cloth_mesh_like_the_deathstalker(self):
        visual = ET.Element("node", id="Resource")
        add_objects(visual, [("G.Body.0", False), ("G.Ribbons.1", True)], "mat")
        children = list(visual.find("children"))
        self.assertEqual([n.get("id") for n in children], ["Objects", "Objects", "ClothProxyMapping"])
        objects = [attributes(n) for n in children[:2]]
        self.assertEqual([o["ObjectID"] for o in objects], ["G.Body.0", "G.Ribbons.1"])
        self.assertTrue(all(o["MaterialID"] == "mat" and o["LOD"] == "0" for o in objects))
        mapped = children[2].findall("children/node")
        self.assertEqual([(n.get("id"), attributes(n)) for n in mapped], [("Object", {"MapKey": "G.Ribbons.1"})])
        plain = ET.Element("node", id="Resource")
        add_objects(plain, [("G.Body.0", False)], "mat")
        self.assertEqual([n.get("id") for n in plain.find("children")], ["Objects"])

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


if __name__ == "__main__":
    unittest.main()
