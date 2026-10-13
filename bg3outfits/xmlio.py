from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path


def save(region: str, root_id: str | None = None) -> tuple[ET.Element, ET.Element]:
    document = ET.Element("save")
    ET.SubElement(document, "version", major="4", minor="8", revision="0", build="500")
    area = ET.SubElement(document, "region", id=region)
    root = ET.SubElement(area, "node", id=root_id or region)
    return document, root


def node(parent: ET.Element, name: str, **properties) -> ET.Element:
    children = parent.find("children")
    if children is None:
        children = ET.SubElement(parent, "children")
    return ET.SubElement(children, "node", id=name, **properties)


def attr(parent: ET.Element, name: str, value, kind="FixedString") -> None:
    ET.SubElement(parent, "attribute", id=name, type=kind, value=str(value))


def translated(parent: ET.Element, name: str, handle: str) -> None:
    ET.SubElement(parent, "attribute", id=name, type="TranslatedString", handle=handle, version="1")


def write(path: Path, root: ET.Element) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(root, space="    ")
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def attributes(node: ET.Element) -> dict[str, str]:
    return {a.get("id"): a.get("value", "") for a in node.findall("attribute")}
