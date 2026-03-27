from __future__ import annotations

from pathlib import Path

from ..ids import stable_id
from ..utils import XPATH_RE, extract_classes, normalize_xml_ref, read_text, try_parse_xml


def _arch_summary(field) -> tuple[str, list[str], int]:
    if field is None:
        return "unknown", [], 0
    child_tags = [child.tag for child in list(field)]
    view_type = child_tags[0] if child_tags else (field.get("type") or "unknown")
    classes = extract_classes("".join(ET.tostring(child, encoding="unicode") for child in list(field))) if child_tags else []
    xpath_count = sum(1 for tag in child_tags if tag == "xpath")
    return view_type, classes, xpath_count


import xml.etree.ElementTree as ET


def analyze(source_root: Path, files: list[dict]) -> dict:
    views = []
    links = []
    view_index = {}
    for entry in files:
        if entry["extension"] != ".xml":
            continue
        path = source_root / entry["path"]
        text = read_text(path)
        root = try_parse_xml(text)
        if root is None:
            continue
        module_name = entry["module"]
        for record in root.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            xml_id = record.get("id")
            name = ""
            model_name = ""
            inherit_ref = None
            priority = None
            arch_field = None
            for field in record.findall("./field"):
                field_name = field.get("name")
                if field_name == "name":
                    name = (field.text or "").strip()
                elif field_name == "model":
                    model_name = (field.text or "").strip()
                elif field_name == "inherit_id":
                    inherit_ref = field.get("ref") or (field.text or "").strip() or None
                elif field_name == "priority":
                    priority = (field.text or "").strip() or None
                elif field_name == "arch":
                    arch_field = field
            child_tags = [child.tag for child in list(arch_field)] if arch_field is not None else []
            arch_xml = "".join(ET.tostring(child, encoding="unicode") for child in list(arch_field)) if arch_field is not None else ""
            view_type = child_tags[0] if child_tags else "unknown"
            classes = extract_classes(arch_xml)
            xpath_count = len(XPATH_RE.findall(arch_xml))
            view_ref = normalize_xml_ref(module_name, xml_id)
            view = {
                "id": stable_id("view", entry["path"], xml_id or name, model_name, view_type),
                "xml_id": xml_id,
                "xml_ref": view_ref,
                "module": module_name,
                "module_id": entry["module_id"],
                "file_id": entry["id"],
                "path": entry["path"],
                "name": name,
                "model": model_name,
                "view_type": view_type,
                "inherit_ref": inherit_ref,
                "priority": priority,
                "xpath_count": xpath_count,
                "classes": classes[:20],
                "flags": {
                    "has_notebook": "<notebook" in arch_xml,
                    "has_chatter": "chatter" in arch_xml,
                    "has_button_box": "button_box" in arch_xml or "oe_stat_button" in arch_xml,
                    "has_statusbar": "statusbar" in arch_xml,
                },
            }
            views.append(view)
            if view_ref:
                view_index[view_ref] = view
    for view in views:
        if not view["inherit_ref"]:
            continue
        parent_view = view_index.get(view["inherit_ref"])
        links.append(
            {
                "id": stable_id("view_link", view["id"], view["inherit_ref"]),
                "view_id": view["id"],
                "parent_ref": view["inherit_ref"],
                "parent_view_id": parent_view["id"] if parent_view else None,
                "path": view["path"],
                "module": view["module"],
                "xpath_count": view["xpath_count"],
            }
        )
    return {"views": views, "view_inheritance_links": links}
