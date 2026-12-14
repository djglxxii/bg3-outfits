"""Custom inventory icons: the one PNG in art/icon/ becomes the game's icon files, and the one PNG in
art/container-icon/ does the same for the item's loot container (loot.json delivery "container").

The layout follows Bagception's icon builder (C:\\src\\Bagception\\tools\\Build-Icons.py and its
developer handbook, "Custom icons"), which was verified in game, and vanilla Shared.pak:

- a 64 px high icon sheet (DXT5, no mips) at Public/<Module>/Assets/Textures/Icons/<Module>_Icons.dds,
  which the inventory grid draws from: one 64 px cell per icon in a row, the item's first. Bagception's
  verified sheet holds twenty cells the same way (512 x 256, eight to a row);
- its index, Public/<Module>/GUI/<Module>_Icons.lsx (IconUVList + TextureAtlasInfo). It is shipped
  as LSX, as vanilla's are; pack_sources leaves GUI uncompiled;
- the sheet's TextureBank resource in Public/<Module>/Content/UI/[PAK]_UI/Icons.lsx, shaped like
  vanilla's Icons_Items entry. The index names the sheet by this resource's UUID;
- loose tooltip (380, 192 px, DXT5) and controller (144, 72 px, BC7) icons under
  Mods/<Module>/GUI/, which tooltips and the controller UI look up by icon name;
- Mods/<Module>/GUI/metadata.lsf, the size of each high-res loose image, in the form vanilla's
  GustavX and every studied Toolkit-built mod ship (Bagception's verified icons had none).

The root template's Icon then names the icon, Item_ARM_<Module>, and the container's template names
Item_LOOT_<Module>_Bag.
"""
from __future__ import annotations

import struct
import xml.etree.ElementTree as ET
from pathlib import Path

from .assets import asset_uuid
from .loot import settings as loot_settings
from .model import stats_prefix, stats_id
from .tools import TEXCONV, run
from .xmlio import save, node, attr, write

CELL = 64
MIN_SIZE = 512
# Alpha below this is left over from background removal: generated icons carry thousands of
# near-invisible pixels across the background (14,000-20,000 in the Derethee icons). They are
# cleared so they cannot speckle the sheet. The threshold is mine (2026-11-20), not a game rule.
HAZE = 16
# A container's own slot frame (loot.json icon_frame): line and inward glow, in px of the 64 px cell.
FRAME_LINE, FRAME_GLOW = 1.9, 12
ITEM_FOLDER = "art/icon"
CONTAINER_FOLDER = "art/container-icon"
DXT5 = ["-f", "BC3_UNORM", "-dx9"]     # legacy DDS header, as Bagception's verified icons
BC7 = ["-f", "BC7_UNORM"]
SHEET_FOLDER = "Assets/Textures/Icons"     # in a bundle: Assets/<member>/Textures/Icons
UI_BANK = "Content/UI/[PAK]_UI"
LOOSE = (("Assets/Tooltips/ItemIcons", 380, DXT5),
         ("AssetsLowRes/Tooltips/ItemIcons", 192, DXT5),
         ("Assets/ControllerUIIcons/items_png", 144, BC7),
         ("AssetsLowRes/ControllerUIIcons/items_png", 72, BC7))
NOT_PNG = {".jpg", ".jpeg", ".webp", ".tga", ".dds", ".bmp", ".gif", ".tif", ".tiff"}


def icon_source(project: Path, place: str = ITEM_FOLDER) -> Path | None:
    """The project's icon art: the single PNG in art/icon/ (or `place`), or None for the vanilla icon."""
    folder = project / place
    files = [p for p in folder.iterdir() if p.is_file()] if folder.is_dir() else []
    pngs = sorted(p for p in files if p.suffix.lower() == ".png")
    others = sorted(p.name for p in files if p.suffix.lower() in NOT_PNG)
    if others:
        raise ValueError("Icon art must be a PNG with real alpha: " + ", ".join(others))
    if len(pngs) > 1:
        raise ValueError(f"{place}/ must hold one PNG, the icon: " + ", ".join(p.name for p in pngs))
    return pngs[0] if pngs else None


def container_icon_source(project: Path) -> Path | None:
    """The loot container's icon art, the single PNG in art/container-icon/, or None for the vanilla backpack's."""
    source = icon_source(project, CONTAINER_FOLDER)
    if source is not None:
        if loot_settings(project)["delivery"] != "container":
            raise ValueError(f"{CONTAINER_FOLDER}/ holds an icon, but loot.json delivers no container")
    elif loot_settings(project).get("icon_frame"):
        raise ValueError(f"loot.json has an icon_frame, but {CONTAINER_FOLDER}/ holds no icon to draw it in")
    return source


def icon_name(m: dict) -> str:
    return "Item_" + stats_id(m)


def container_icon_name(m: dict) -> str:
    return "Item_LOOT_" + stats_prefix(m["module"]) + "_Bag"


def icon_cells(project: Path, m: dict) -> list[tuple[str, Path]]:
    """(icon name, art) for each of the project's custom icons, in sheet order: the item's, then its container's."""
    cells = [(icon_name(m), icon_source(project)), (container_icon_name(m), container_icon_source(project))]
    return [(name, source) for name, source in cells if source is not None]


def sheet_name(m: dict) -> str:
    return m["module"] + "_Icons"


def icon_files(m: dict, bundle: str | None = None, names: list[str] | None = None) -> set[str]:
    """Pak paths of an item's icon files, built alone or as a member of the module `bundle`
    (bundle.assemble moves member assets under Assets/<member> and prefixes member banks).
    `names` are the icons on the sheet (icon_cells); the item's own icon by default."""
    member = m["module"]
    module = bundle or member
    sheet = sheet_name(m)
    inner = SHEET_FOLDER.removeprefix("Assets/")
    assets = f"Public/{module}/Assets/{member}/{inner}" if bundle else f"Public/{module}/{SHEET_FOLDER}"
    bank = f"Public/{module}/{UI_BANK}/" + (f"{member}_Icons.lsf" if bundle else "Icons.lsf")
    paths = {f"{assets}/{sheet}.dds", f"Public/{module}/GUI/{sheet}.lsx", bank}
    paths.update(f"Mods/{module}/GUI/{folder}/{name}.DDS" for folder, _, _ in LOOSE
                 for name in (names or [icon_name(m)]))
    paths.add(f"Mods/{module}/GUI/metadata.lsf")
    return paths


def load_icon(source: Path):
    """The icon art as RGBA, checked: square, at least 512 px, real alpha with clear corners."""
    try:
        from PIL import Image
    except ImportError as exc:
        raise ValueError("Custom icons need Pillow: python -m pip install pillow") from exc
    with Image.open(source) as opened:
        width, height = opened.size
        has_alpha = "A" in opened.getbands() or "transparency" in opened.info
        image = opened.convert("RGBA")
    if width != height:
        raise ValueError(f"{source.name} is {width} x {height}; icon art must be square")
    if width < MIN_SIZE:
        raise ValueError(f"{source.name} is {width} px wide; icon art needs at least {MIN_SIZE}")
    if not has_alpha:
        raise ValueError(f"{source.name} has no alpha channel; remove its background first")
    alpha = image.getchannel("A").point(lambda v: 0 if v < HAZE else v)
    if alpha.getbbox() is None:
        raise ValueError(f"{source.name} is fully transparent")
    corners = [alpha.getpixel(c) for c in ((0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1))]
    if any(corners):
        raise ValueError(f"{source.name}: the corners are not transparent. The background must be real alpha, "
                         "not a colour or a drawn checkerboard")
    image.putalpha(alpha)
    return image


def bleed(image):
    """Fill fully transparent pixels' colour from the nearest object colour (Bagception's fix).

    That colour is never seen directly, but filtering blends it into the soft edge. Left black, as a
    premultiplied resize leaves it, every icon gets a dark fringe.
    """
    from PIL import Image, ImageFilter, ImageStat
    alpha = image.getchannel("A")
    solid = alpha.point(lambda v: 255 if v else 0)
    mean = tuple(int(c) for c in ImageStat.Stat(image.convert("RGB"), solid).mean)
    fill = Image.new("RGB", image.size, mean)
    premultiplied = image.convert("RGBa")
    for radius in (32, 8, 2):
        blurred = premultiplied.filter(ImageFilter.GaussianBlur(radius)).convert("RGBA")
        # Only where the blur carries real weight: dividing a near-zero alpha back out turns
        # rounding into saturated colour that block compression smears into the visible edge.
        reached = blurred.getchannel("A").point(lambda v: 255 if v >= 24 else 0)
        fill = Image.composite(blurred.convert("RGB"), fill, reached)
    result = Image.composite(image.convert("RGB"), fill, solid)
    result.putalpha(alpha)
    return result


def scaled(image, size: int):
    """Resize on premultiplied alpha, so transparent pixels' colour cannot bleed inward, then refill."""
    from PIL import Image
    return bleed(image.convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA"))


def framed(image, colour: str):
    """The scaled icon over a slot frame in `colour`, where the inventory draws its rarity frames: the game stretches
    the icon and the frame over the same square (Game.pak, DataTemplates.xaml). The line's width, the glow's reach and
    both alphas are mine (2026-11-25), thinner and softer than the game's (about 3 of 80 px, opaque)."""
    from PIL import Image
    size = image.width
    line, reach = FRAME_LINE * size / CELL, FRAME_GLOW * size / CELL
    alpha = bytearray()
    for y in range(size):
        for x in range(size):
            d = min(x, y, size - 1 - x, size - 1 - y) + .5
            glow = .38 * max(0.0, 1 - d / reach) ** 2
            alpha.append(round(255 * max(.75 * min(1.0, max(0.0, line - d + .5)), glow)))
    frame = Image.new("RGB", image.size, colour).convert("RGBA")
    frame.putalpha(Image.frombytes("L", image.size, bytes(alpha)))
    return bleed(Image.alpha_composite(frame, image))


def write_dds(image, target: Path, fmt: list[str], work: Path) -> None:
    """Block-compress with texconv (Pillow's DXT5 writer leaves magenta blocks near soft edges).

    The staged PNG carries no gamma or sRGB chunk, so texconv keeps the sRGB bytes unchanged;
    the TextureBank marks the sheet SRGB, as vanilla's.
    """
    stage = work / f"{len(list(work.iterdir())):02d}"
    stage.mkdir()
    png = stage / "icon.png"
    image.save(png)
    run([TEXCONV, "-nologo", "-y", "-m", "1", *fmt, "-o", stage, png])
    converted = next(stage.glob("*.[dD][dD][sS]"), None)
    if converted is None:
        raise ValueError(f"texconv produced no DDS for {target.name}")
    data = converted.read_bytes()
    height, width = struct.unpack_from("<II", data, 12) if data[:4] == b"DDS " else (0, 0)
    if (width, height) != image.size:
        raise ValueError(f"Invalid icon DDS for {target.name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def sheet_index(m: dict, sheet_id: str, names: list[str] | None = None) -> ET.Element:
    """The GUI index in vanilla's form (Icons_Items_4.lsx): one 64 px cell per icon in a row, UVs inset
    half a texel so filtering never samples the next cell (vanilla's and Bagception's inset)."""
    names = names or [icon_name(m)]
    width = CELL * len(names)
    document = ET.Element("save")
    ET.SubElement(document, "version", major="4", minor="0", revision="9", build="320")
    info = ET.SubElement(ET.SubElement(document, "region", id="TextureAtlasInfo"), "node", id="root")
    for name, values in (("TextureAtlasIconSize", (("Height", CELL, "int32"), ("Width", CELL, "int32"))),
                         ("TextureAtlasPath", (("Path", f"{SHEET_FOLDER}/{sheet_name(m)}.dds", "string"),
                                               ("UUID", sheet_id, "FixedString"))),
                         ("TextureAtlasTextureSize", (("Height", CELL, "int32"), ("Width", width, "int32")))):
        entry = node(info, name)
        for field, value, kind in values:
            attr(entry, field, value, kind)
    uvs = ET.SubElement(ET.SubElement(document, "region", id="IconUVList"), "node", id="root")
    for index, name in enumerate(names):
        icon = node(uvs, "IconUV")
        x = index * CELL
        for field, value, kind in (("MapKey", name, "FixedString"),
                                   ("U1", (x + 0.5) / width, "float"), ("U2", (x + CELL - 0.5) / width, "float"),
                                   ("V1", 0.5 / CELL, "float"), ("V2", (CELL - 0.5) / CELL, "float")):
            attr(icon, field, value, kind)
    return document


def sheet_bank(m: dict, sheet_id: str) -> ET.Element:
    """The sheet's TextureBank resource, with the fields of vanilla's Icons_Items entry."""
    document, bank = save("TextureBank")
    entry = node(bank, "Resource")
    sheet = sheet_name(m)
    for field, value, kind in (("ID", sheet_id, "FixedString"), ("Localized", "False", "bool"),
                               ("Name", sheet, "LSString"), ("SRGB", "True", "bool"),
                               ("SourceFile", f"Public/{m['module']}/{SHEET_FOLDER}/{sheet}.dds", "LSString"),
                               ("Streaming", "True", "bool"), ("Template", sheet, "FixedString"),
                               ("Type", 0, "int32"), ("_OriginalFileVersion_", 144115188075855873, "int64")):
        attr(entry, field, value, kind)
    return document


def gui_metadata(gui: Path) -> ET.Element:
    """Mods/<Module>/GUI/metadata: width, height and mip count of every image under GUI/Assets,
    keyed by its path with a .png extension, as vanilla's and the Toolkit's are. AssetsLowRes
    copies are not listed in either."""
    document, root = save("config")
    entries = node(root, "entries")
    images = sorted(p for p in (gui / "Assets").rglob("*") if p.is_file() and p.suffix.lower() == ".dds")
    for image in images:
        header = image.read_bytes()[:128]
        if header[:4] != b"DDS ":
            raise ValueError(f"Not a DDS: {image}")
        height, width = struct.unpack_from("<II", header, 12)
        mips = max(1, struct.unpack_from("<I", header, 28)[0])
        entry = node(entries, "Object")
        attr(entry, "MapKey", image.relative_to(gui).with_suffix(".png").as_posix())
        size = node(entry, "entries")
        for field, value, kind in (("h", height, "int16"), ("mipcount", mips, "int8"), ("w", width, "int16")):
            attr(size, field, value, kind)
    return document


def build_icon(project: Path, m: dict, src: Path, scratch: Path, cells: list[tuple[str, Path]] | None = None,
               colour: str | None = None) -> list[str]:
    """Write the project's icon files into src/; returns the icon names, none without icon art.
    A collection passes its container's cell and frame colour itself (it has no loot.json)."""
    if cells is None:
        cells, colour = icon_cells(project, m), loot_settings(project).get("icon_frame")
    cells = [(name, load_icon(source)) for name, source in cells]
    if not cells:
        return []
    from PIL import Image
    module = m["module"]
    sheet_id = asset_uuid(m, "icon-sheet")
    public = src / "Public" / module
    work = scratch / "icons"
    work.mkdir()
    names = [name for name, _ in cells]

    def drawn(name, image, size, slot=True):
        """The icon at `size`; a container's frame goes into the slots' icons, not the tooltip's."""
        icon = scaled(image, size)
        return framed(icon, colour) if slot and colour and name == container_icon_name(m) else icon

    sheet = Image.new("RGBA", (CELL * len(cells), CELL), (0, 0, 0, 0))
    for index, (name, image) in enumerate(cells):
        sheet.paste(drawn(name, image, CELL), (index * CELL, 0))
    write_dds(sheet, public / SHEET_FOLDER / f"{sheet_name(m)}.dds", DXT5, work)
    write(public / "GUI" / f"{sheet_name(m)}.lsx", sheet_index(m, sheet_id, names))
    write(public / UI_BANK / "Icons.lsx", sheet_bank(m, sheet_id))
    gui = src / "Mods" / module / "GUI"
    for name, image in cells:
        for folder, size, fmt in LOOSE:
            write_dds(drawn(name, image, size, "Tooltips" not in folder), gui / folder / f"{name}.DDS", fmt, work)
    write(gui / "metadata.lsx", gui_metadata(gui))
    return names
