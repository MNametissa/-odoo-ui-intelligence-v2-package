from __future__ import annotations

from pathlib import Path

from ..ids import stable_id
from ..utils import IMPORTANT_RE, parse_manifest, read_text


def analyze(source_root: Path, files: list[dict], view_links: list[dict], js_entities: list[dict], templates: list[dict]) -> dict:
    assets = []
    overrides = []
    for entry in files:
        path = source_root / entry["path"]
        if entry["path"].endswith("__manifest__.py"):
            manifest = parse_manifest(path)
            for bundle_name, bundle_items in sorted(manifest.get("assets", {}).items()):
                assets.append(
                    {
                        "id": stable_id("asset", entry["module"], bundle_name),
                        "module": entry["module"],
                        "module_id": entry["module_id"],
                        "bundle": bundle_name,
                        "item_count": len(bundle_items),
                        "path": entry["path"],
                    }
                )
                if entry["module"] != "web":
                    overrides.append(
                        {
                            "id": stable_id("override", entry["module"], bundle_name),
                            "kind": "asset_bundle_extension",
                            "module": entry["module"],
                            "path": entry["path"],
                            "target": bundle_name,
                            "severity": "medium",
                        }
                    )
        elif entry["extension"] in {".scss", ".css"}:
            text = read_text(path)
            important_count = len(IMPORTANT_RE.findall(text))
            if important_count:
                overrides.append(
                    {
                        "id": stable_id("override", entry["path"], "important"),
                        "kind": "css_important",
                        "module": entry["module"],
                        "path": entry["path"],
                        "target": "!important",
                        "severity": "high" if important_count > 3 else "medium",
                        "count": important_count,
                    }
                )
    for link in view_links:
        overrides.append(
            {
                "id": stable_id("override", link["id"], "view"),
                "kind": "view_inheritance",
                "module": link["module"],
                "path": link["path"],
                "target": link["parent_ref"],
                "severity": "high" if link["xpath_count"] > 2 else "medium",
                "count": link["xpath_count"],
            }
        )
    for entity in js_entities:
        if entity["patches"]:
            overrides.append(
                {
                    "id": stable_id("override", entity["id"], "patch"),
                    "kind": "js_patch",
                    "module": entity["module"],
                    "path": entity["path"],
                    "target": entity["entity_type"],
                    "severity": "high",
                }
            )
    for template in templates:
        for inherit in template["inherits"]:
            overrides.append(
                {
                    "id": stable_id("override", template["id"], inherit),
                    "kind": "template_inherit",
                    "module": template["module"],
                    "path": template["path"],
                    "target": inherit,
                    "severity": "medium",
                }
            )
    return {"assets": assets, "overrides": overrides}
