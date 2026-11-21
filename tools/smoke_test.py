"""Real-tool integration checks, without installing a mod or touching the profile."""
from pathlib import Path
import json
import struct
import tempfile
import sys
import uuid
import zlib
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bg3outfits.build import build, required_paths, verify_pak
from bg3outfits.model import create_project, new_manifest, PRESETS, RACES
from bg3outfits.assets import alpha_coverage, asset_uuid
from bg3outfits.reference import race_map
from bg3outfits.icons import icon_files, icon_name, container_icon_name
from bg3outfits.tools import BLENDER, ROOT, EXTERNAL, TEXCONV, run, blender_env, divine


def main():
    with tempfile.TemporaryDirectory(prefix="smoke-", dir=EXTERNAL) as temporary:
        folder = Path(temporary)
        for kind in PRESETS:
            manifest = new_manifest("smoke-" + kind, "Smoke " + kind, kind)
            project = create_project(folder / kind, manifest)
            pak = build(project)
            assert verify_pak(pak, manifest) == required_paths(manifest)
            print(f"PASS {kind}: six-file pak")
        manifest = new_manifest("toolchain-smoke", "Toolchain Smoke")
        project = create_project(folder / "mesh", manifest)
        output = run([BLENDER, "--background", "--python-exit-code", "1", "--python",
                      ROOT / "tests/create_smoke_art.py", "--", project], env=blender_env())
        assert "OUTFITS_SMOKE_ART=OK" in output
        print("PASS Blender fixture export: GLB and exporter-driven GR2")
        (project / "art/material.json").write_text(json.dumps({"normal_encoding": "bg3-ag",
            "colors": {"Cloth_Secondary": [1, 0.1, 0.2]}, "mask_slots": ["Thighs", "Underwear_Bra"]}))
        pak = build(project)
        paths = verify_pak(pak, manifest)
        # Both bodies read art/textures/*.png, so they share one DDS set named after HUM_F.
        assert len(paths) == 15, paths
        for body in ("HUM_F", "HUM_M"):
            assert f"Public/ToolchainSmoke/Assets/{body}_ARM_ToolchainSmoke_Body.GR2" in paths
        for kind in ("BM", "NM", "PM", "MSK"):
            assert f"Public/ToolchainSmoke/Assets/HUM_F_{kind}.DDS" in paths
            assert f"Public/ToolchainSmoke/Assets/HUM_M_{kind}.DDS" not in paths
        for bank in ("Visuals", "Materials", "Textures"):
            internal = f"Public/ToolchainSmoke/Content/[PAK]_ToolchainSmoke/{bank}.lsf"
            assert internal in paths
            target = folder / (bank + ".lsf")
            divine("-a", "extract-single-file", "-s", pak, "-d", target, "-f", internal)
            divine("-a", "convert-resource", "-s", target, "-d", target.with_suffix(".lsx"), "-o", "lsx")
            tree = ET.parse(target.with_suffix(".lsx"))
            assert tree.findall(f"./region[@id='{bank[:-1]}Bank']/node/children/node")
            if bank == "Materials":
                assert tree.find("./region[@id='MaterialPresetBank']") is not None
                used = [sorted(p.find("attribute[@id='ID']").get("value") for p in m.iter("node")
                               if p.get("id") == "Texture2DParameters")
                        for m in tree.findall("./region[@id='MaterialBank']/node/children/node")]
                assert len(used) == 2 and used[0] == used[1] and len(used[0]) == 4, used
            if bank == "Textures":
                assert len(tree.findall("./region[@id='TextureBank']/node/children/node")) == 4
            if bank == "Visuals":
                assert tree.find(".//node[@id='VertexColorMaskSlots']/attribute[@value='Thighs']") is not None
        internal = f'Public/ToolchainSmoke/RootTemplates/{manifest["template_uuid"]}.lsf'
        target = folder / "RootTemplate.lsf"
        divine("-a", "extract-single-file", "-s", pak, "-d", target, "-f", internal)
        divine("-a", "convert-resource", "-s", target, "-d", target.with_suffix(".lsx"), "-o", "lsx")
        equipment = ET.parse(target.with_suffix(".lsx")).find(".//node[@id='Equipment']")
        packed = {o.find("attribute[@id='MapKey']").get("value"):
                  [v.find("attribute").get("value") for v in o.findall("children/node[@id='MapValue']")]
                  for o in equipment.findall("children/node[@id='Visuals']/children/node[@id='Object']")}
        fallbacks = [tuple(a.get("value") for a in o.findall("attribute"))
                     for o in equipment.findall("children/node[@id='ParentRace']/children/node[@id='Object']")]
        inherited = race_map(manifest["parent_template"])
        expected = dict(inherited.visuals)
        for body in ("HUM_F", "HUM_M"):
            expected[RACES[body]] = (asset_uuid(manifest, "visual:" + body),)
        assert packed == {race: list(values) for race, values in expected.items()}, packed
        assert fallbacks == list(inherited.parent_race), fallbacks
        print(f"PASS packed root template: {len(packed)}-race map from {inherited.visuals_from}, "
              f"HUM_F/HUM_M replaced, {len(fallbacks)} ParentRace entries")
        header = (project / "src/Public/ToolchainSmoke/Assets/HUM_F_NM.DDS").read_bytes()
        assert header[84:88] == b"DXT5" or (header[84:88] == b"DX10" and struct.unpack_from("<I", header, 128)[0] == 77)
        print("PASS dye defaults, exact mask tags and BG3 AG normal compression")
        settings = json.loads((project / "art/material.json").read_text())
        settings["shader"] = "CHAR_BASE_AlphaTest_2S"
        (project / "art/material.json").write_text(json.dumps(settings))
        try:
            build(project)
        except ValueError as error:
            assert "see-through" in str(error), error
        else:
            raise AssertionError("An opaque base colour was accepted for an alpha-tested shader")
        # Left half see-through (colour still filled in), right half solid.
        rows = b"".join(b"\0" + bytes([90, 70, 50, 0] * 8 + [120, 100, 80, 255] * 8) for _ in range(16))
        chunk = lambda kind, data: (struct.pack(">I", len(data)) + kind + data +
                                    struct.pack(">I", zlib.crc32(kind + data)))
        (project / "art/textures/BM.png").write_bytes(
            b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
        pak = build(project)
        bank = "Public/ToolchainSmoke/Content/[PAK]_ToolchainSmoke/Materials.lsf"
        target = folder / "AlphaMaterials.lsf"
        divine("-a", "extract-single-file", "-s", pak, "-d", target, "-f", bank)
        divine("-a", "convert-resource", "-s", target, "-d", target.with_suffix(".lsx"), "-o", "lsx")
        sources = {a.get("value") for a in ET.parse(target.with_suffix(".lsx")).iter("attribute")
                   if a.get("id") == "SourceFile"}
        assert sources == {"Public/Shared/Assets/Materials/Characters/CHAR_BASE_AlphaTest_2S.lsf"}, sources
        check = folder / "bm-alpha"
        check.mkdir()
        run([TEXCONV, "-nologo", "-y", "-f", "R8G8B8A8_UNORM", "-o", check,
             project / "src/Public/ToolchainSmoke/Assets/HUM_F_BM.DDS"])
        coverage = alpha_coverage(next(check.glob("*.DDS")).read_bytes())
        assert abs(coverage["clear"] - 0.5) < 0.05, coverage
        print("PASS alpha-tested two-sided material: opaque BM refused, BC3 keeps the cut-out alpha")
        print("PASS skinned synthetic meshes: GLB/GR2, four DDS formats, three compiled banks, verified pak")
        # Custom icon: a red disc with background-removal haze on real alpha.
        from PIL import Image, ImageDraw
        art = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        ImageDraw.Draw(art).ellipse((96, 96, 416, 416), fill=(200, 30, 40, 255))
        art.putpixel((20, 20), (255, 255, 255, 9))
        art.save(project / "art/icon/Smoke.png")
        pak = build(project)
        paths = verify_pak(pak, manifest, project=project)
        assert icon_files(manifest) <= paths, icon_files(manifest) - paths
        # Byte sizes: DXT5 with the legacy 128-byte header, BC7 with the DX10 header (148), no mips.
        # The two BC7 sizes equal vanilla's controller icons (20,884 and 5,332 bytes).
        src = project / "src"
        expected = {"Public/ToolchainSmoke/Assets/Textures/Icons/ToolchainSmoke_Icons.dds": (128 + 64 * 64, b"DXT5")}
        for gui, size, header, fourcc in (("Assets/Tooltips/ItemIcons", 380, 128, b"DXT5"),
                                          ("AssetsLowRes/Tooltips/ItemIcons", 192, 128, b"DXT5"),
                                          ("Assets/ControllerUIIcons/items_png", 144, 148, b"DX10"),
                                          ("AssetsLowRes/ControllerUIIcons/items_png", 72, 148, b"DX10")):
            expected[f"Mods/ToolchainSmoke/GUI/{gui}/{icon_name(manifest)}.DDS"] = (header + size * size, fourcc)
        for name, (size, fourcc) in expected.items():
            data = (src / name).read_bytes()
            assert (len(data), data[84:88]) == (size, fourcc), (name, len(data), data[84:88])
        # The sheet keeps the art's sRGB bytes: no gamma conversion on the way through texconv.
        check = folder / "icon-sheet"
        check.mkdir()
        run([TEXCONV, "-nologo", "-y", "-ft", "png", "-f", "R8G8B8A8_UNORM", "-o", check,
             src / "Public/ToolchainSmoke/Assets/Textures/Icons/ToolchainSmoke_Icons.dds"])
        decoded = Image.open(next(check.glob("*.png"))).convert("RGBA")
        centre, corner = decoded.getpixel((32, 32)), decoded.getpixel((0, 0))
        assert max(abs(a - b) for a, b in zip(centre, (200, 30, 40, 255))) <= 8, centre
        assert corner[3] == 0, corner
        internal = f'Public/ToolchainSmoke/RootTemplates/{manifest["template_uuid"]}.lsf'
        target = folder / "IconTemplate.lsf"
        divine("-a", "extract-single-file", "-s", pak, "-d", target, "-f", internal)
        divine("-a", "convert-resource", "-s", target, "-d", target.with_suffix(".lsx"), "-o", "lsx")
        icon = ET.parse(target.with_suffix(".lsx")).find(".//node[@id='GameObjects']/attribute[@id='Icon']")
        assert icon.get("value") == icon_name(manifest), icon.get("value")
        assert "Public/ToolchainSmoke/GUI/ToolchainSmoke_Icons.lsx" in paths    # shipped as LSX, as vanilla's
        target = folder / "metadata.lsf"
        divine("-a", "extract-single-file", "-s", pak, "-d", target, "-f", "Mods/ToolchainSmoke/GUI/metadata.lsf")
        divine("-a", "convert-resource", "-s", target, "-d", target.with_suffix(".lsx"), "-o", "lsx")
        listed = {o.find("attribute[@id='MapKey']").get("value"):
                  {a.get("id"): a.get("value") for a in o.find("children/node[@id='entries']").findall("attribute")}
                  for o in ET.parse(target.with_suffix(".lsx")).iter("node") if o.get("id") == "Object"}
        assert listed == {f"Assets/Tooltips/ItemIcons/{icon_name(manifest)}.png": {"h": "380", "mipcount": "1", "w": "380"},
                          f"Assets/ControllerUIIcons/items_png/{icon_name(manifest)}.png":
                              {"h": "144", "mipcount": "1", "w": "144"}}, listed
        print("PASS custom icon: 64 px sheet, index and TextureBank, four loose icons at vanilla sizes, "
              "GUI metadata, colours kept, template Icon set")
        # Container icon: a blue disc in the sheet's second cell, named by the container's template.
        handles = new_manifest("smoke-bag", "Smoke Bag")
        loot = {"delivery": "container", "name": "Smoke Bag", "description": "The smoke coat.",
                "template_uuid": str(uuid.uuid5(uuid.UUID(manifest["uuid"]), "smoke-bag")),
                "display_handle": handles["display_handle"], "description_handle": handles["description_handle"],
                "items": ["ARM_ToolchainSmoke"]}
        (project / "loot.json").write_text(json.dumps(loot))
        art = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        ImageDraw.Draw(art).ellipse((96, 96, 416, 416), fill=(30, 60, 200, 255))
        (project / "art/container-icon").mkdir()
        art.save(project / "art/container-icon/SmokeBag.png")
        pak = build(project)
        paths = verify_pak(pak, manifest, project=project)
        names = [icon_name(manifest), container_icon_name(manifest)]
        assert icon_files(manifest, names=names) <= paths, icon_files(manifest, names=names) - paths
        sheet = src / "Public/ToolchainSmoke/Assets/Textures/Icons/ToolchainSmoke_Icons.dds"
        data = sheet.read_bytes()
        assert (len(data), data[84:88]) == (128 + 128 * 64, b"DXT5"), len(data)
        check = folder / "icon-sheet-2"
        check.mkdir()
        run([TEXCONV, "-nologo", "-y", "-ft", "png", "-f", "R8G8B8A8_UNORM", "-o", check, sheet])
        decoded = Image.open(next(check.glob("*.png"))).convert("RGBA")
        assert decoded.size == (128, 64), decoded.size
        for x, colour in ((32, (200, 30, 40, 255)), (96, (30, 60, 200, 255))):
            centre = decoded.getpixel((x, 32))
            assert max(abs(a - b) for a, b in zip(centre, colour)) <= 8, (x, centre)
        internal = f'Public/ToolchainSmoke/RootTemplates/{loot["template_uuid"]}.lsf'
        target = folder / "BagTemplate.lsf"
        divine("-a", "extract-single-file", "-s", pak, "-d", target, "-f", internal)
        divine("-a", "convert-resource", "-s", target, "-d", target.with_suffix(".lsx"), "-o", "lsx")
        icon = ET.parse(target.with_suffix(".lsx")).find(".//node[@id='GameObjects']/attribute[@id='Icon']")
        assert icon.get("value") == names[1], icon.get("value")
        print("PASS container icon: second 64 px cell on a 128 x 64 sheet, its loose icons, container template Icon set")
    print("No game profile or installed mods were changed.")


if __name__ == "__main__":
    main()
