from __future__ import annotations

from pathlib import Path

from .utils import write_json

ENTITY_KEYS = [
    "applications",
    "modules",
    "files",
    "views",
    "view_inheritance_links",
    "xml_patterns",
    "templates",
    "js_entities",
    "owl_components",
    "foundations",
    "style_values",
    "color_values",
    "components",
    "component_families",
    "component_variants",
    "component_states",
    "patterns",
    "report_surfaces",
    "assets",
    "selectors",
    "classes",
    "overrides",
    "change_surfaces",
    "traps",
    "duplication_groups",
    "findings",
    "reports",
    "resolved_metrics",
    "metric_evidence",
    "style_resolution_chains",
    "breakpoint_profiles",
    "runtime_proofs",
    "runtime_surface_profiles",
    "responsive_runtime_summaries",
    "coverage_reports",
    "uupm_references",
    "relationships",
]


def registry_schema() -> dict:
    properties = {"meta": {"type": "object"}}
    for key in ENTITY_KEYS:
        properties[key] = {"type": "array" if key != "foundations" else "object"}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Odoo UI Intelligence Registry",
        "type": "object",
        "required": ["meta", *ENTITY_KEYS],
        "properties": properties,
    }


def write_schema_files(root: Path) -> None:
    schemas_root = root / "registry" / "schemas"
    write_json(schemas_root / "registry.schema.json", registry_schema())
    write_json(
        schemas_root / "entity-keys.schema.json",
        {
            "title": "Registry Entity Keys",
            "type": "array",
            "items": {"type": "string"},
            "const": ENTITY_KEYS,
        },
    )


def validate_registry(registry: dict) -> list[str]:
    errors = []
    for key in ["meta", *ENTITY_KEYS]:
        if key not in registry:
            errors.append(f"missing_top_level:{key}")
    seen = {}
    for key in ENTITY_KEYS:
        value = registry.get(key)
        if key == "foundations":
            if not isinstance(value, dict):
                errors.append("foundations_not_object")
            continue
        if not isinstance(value, list):
            errors.append(f"{key}_not_list")
            continue
        local_ids = set()
        for item in value:
            if not isinstance(item, dict):
                errors.append(f"{key}_contains_non_dict")
                continue
            entity_id = item.get("id")
            if entity_id:
                if entity_id in local_ids:
                    errors.append(f"duplicate_id:{key}:{entity_id}")
                local_ids.add(entity_id)
                seen[entity_id] = key
    for rel in registry.get("relationships", []):
        from_id = rel.get("from_id")
        to_id = rel.get("to_id")
        if from_id and from_id not in seen:
            errors.append(f"missing_relationship_from:{from_id}")
        if to_id and to_id not in seen:
            errors.append(f"missing_relationship_to:{to_id}")
    for rel in registry.get("view_inheritance_links", []):
        view_id = rel.get("view_id")
        if view_id and view_id not in seen:
            errors.append(f"missing_view_link_child:{view_id}")
        parent_view_id = rel.get("parent_view_id")
        if parent_view_id and parent_view_id not in seen:
            errors.append(f"missing_view_link_parent:{parent_view_id}")
    return errors
