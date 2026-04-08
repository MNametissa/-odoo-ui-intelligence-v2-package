from __future__ import annotations

from pathlib import Path

from ..ids import stable_id
from ..utils import CLASS_EXTENDS_RE, IMPORT_RE, PATCH_RE, REGISTRY_RE, STATIC_TEMPLATE_RE, USE_SERVICE_RE, read_text


def analyze(source_root: Path, files: list[dict]) -> dict:
    entities = []
    owl_components = []
    relationships = []
    for entry in files:
        if entry["extension"] != ".js":
            continue
        text = read_text(source_root / entry["path"])
        registry_entries = REGISTRY_RE.findall(text)
        classes = CLASS_EXTENDS_RE.findall(text)
        imports = sorted(set(IMPORT_RE.findall(text)))
        templates = [item[0] or item[1] for item in STATIC_TEMPLATE_RE.findall(text) if item[0] or item[1]]
        services = USE_SERVICE_RE.findall(text)
        has_patch = bool(PATCH_RE.search(text))
        has_owl = "@odoo/owl" in text or "Component" in text
        entity_type = "module"
        if has_owl and templates:
            entity_type = "owl_component"
        elif "Controller" in text or "controller" in entry["path"]:
            entity_type = "controller"
        elif any(category == "services" for category, _ in registry_entries):
            entity_type = "service"
        elif "Renderer" in text:
            entity_type = "renderer"
        js_id = stable_id("js", entry["path"])
        record = {
            "id": js_id,
            "module": entry["module"],
            "module_id": entry["module_id"],
            "file_id": entry["id"],
            "path": entry["path"],
            "entity_type": entity_type,
            "registry_entries": [{"category": category, "key": key} for category, key in registry_entries],
            "classes": [{"name": name, "extends": base} for name, base in classes],
            "imports": imports,
            "template_refs": sorted(set(templates)),
            "service_refs": sorted(set(services)),
            "patches": has_patch,
            "owl": has_owl,
        }
        entities.append(record)
        if entity_type == "owl_component":
            owl_components.append(
                {
                    "id": stable_id("owl", entry["path"], ",".join(sorted(templates))),
                    "js_entity_id": js_id,
                    "module": entry["module"],
                    "path": entry["path"],
                    "template_refs": sorted(set(templates)),
                    "service_refs": sorted(set(services)),
                }
            )
        for template_ref in sorted(set(templates)):
            relationships.append(
                {
                    "id": stable_id("relationship", js_id, template_ref),
                    "from_id": js_id,
                    "to_id": None,
                    "kind": "js_uses_template",
                    "target_ref": template_ref,
                }
            )
        for import_ref in imports:
            relationships.append(
                {
                    "id": stable_id("relationship", js_id, import_ref),
                    "from_id": js_id,
                    "to_id": None,
                    "kind": "js_imports",
                    "target_ref": import_ref,
                }
            )
    return {"js_entities": entities, "owl_components": owl_components, "relationships": relationships}
