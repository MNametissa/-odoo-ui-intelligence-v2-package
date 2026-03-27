from __future__ import annotations

from collections import defaultdict

from ..ids import stable_id

CANONICAL_SURFACES = {
    "shell.navbar": {
        "markers": ["navbar.desktop", "o_main_navbar", "navbar"],
        "slots": ["apps_menu", "brand", "sections_menu", "systray", "breadcrumbs_portal", "mobile_sidebar"],
        "states": ["default", "hover", "focus", "active", "selected", "mobile"],
    },
    "shell.control_panel": {
        "markers": ["control_panel_pattern", "o_control_panel", "breadcrumbs"],
        "slots": ["main_buttons", "breadcrumbs", "actions", "navigation", "pager", "view_switcher"],
        "states": ["default", "sticky_mobile", "selected", "mobile"],
    },
    "form.sheet": {
        "markers": ["form_sheet", "sheet", "o_form_sheet"],
        "slots": ["header", "button_box", "groups", "notebook", "footer"],
        "states": ["readonly", "editable", "dirty", "saved"],
    },
    "form.header": {
        "markers": ["record_header_pattern", "statusbar_header", "header"],
        "slots": ["statusbar", "header_buttons", "embedded_status_fields"],
        "states": ["readonly", "editable", "active"],
    },
    "dialog.modal": {
        "markers": ["dialog_action_layout_pattern", "o_dialog", "modal"],
        "slots": ["header", "body", "footer", "close", "expand"],
        "states": ["default", "fullscreen", "inactive", "mobile", "focus"],
    },
    "list.view": {
        "markers": ["list_toolbar_pattern", "o_list_view", "list"],
        "slots": ["toolbar", "rows", "pager", "selection_actions"],
        "states": ["selected", "readonly", "loading", "empty", "compact"],
    },
    "kanban.card": {
        "markers": ["kanban_card_layout_pattern", "o_kanban_record", "kanban"],
        "slots": ["header", "body", "footer", "actions", "badges"],
        "states": ["selected", "hover", "loading", "empty"],
    },
    "report.layout": {
        "markers": ["report_print_restyling", "report.layout", "external_layout"],
        "slots": ["header", "body", "footer", "brand"],
        "states": ["print", "pdf"],
    },
}


def _evidence_paths(registry: dict, markers: list[str], cap: int = 40) -> list[str]:
    found: list[str] = []
    marker_set = {m.lower() for m in markers}
    for collection in (registry.get("component_families", []), registry.get("xml_patterns", []), registry.get("components", []), registry.get("patterns", []), registry.get("change_surfaces", [])):
        for item in collection:
            hay = " ".join(
                [
                    str(item.get("name", "")),
                    str(item.get("family", "")),
                    " ".join(item.get("kinds", [])),
                ]
            ).lower()
            if any(marker in hay for marker in marker_set):
                for path in item.get("paths", []):
                    if path not in found:
                        found.append(path)
                        if len(found) >= cap:
                            return found
    return found


def build_semantic_anatomy(registry: dict) -> dict:
    anatomies = []
    evidence_index = defaultdict(list)

    for name, config in CANONICAL_SURFACES.items():
        evidence_paths = _evidence_paths(registry, config["markers"])
        anatomy = {
            "id": stable_id("anatomy", name),
            "name": name,
            "markers": config["markers"],
            "slots": config["slots"],
            "states": config["states"],
            "evidence_paths": evidence_paths,
            "notes": [],
        }
        if name == "shell.navbar":
            anatomy["notes"].append("Desktop shell is still top-nav centric; mobile sidebar already exists as an embedded sub-system.")
        if name == "shell.control_panel":
            anatomy["notes"].append("Breadcrumbs can be portaled into the navbar in small layouts, so shell and control-panel changes must be planned together.")
        if name == "form.sheet":
            anatomy["notes"].append("Form compiler injects sheet wrappers and relocates button_box, so XML-level changes alone are insufficient.")
        if name == "dialog.modal":
            anatomy["notes"].append("Dialogs carry fullscreen mobile behavior and focus trapping; verify states and mobile behavior after restyling.")
        anatomies.append(anatomy)
        for path in evidence_paths:
            evidence_index[path].append(anatomy["id"])

    return {
        "anatomies": anatomies,
        "coverage": {
            "count": len(anatomies),
            "surface_names": [item["name"] for item in anatomies],
        },
        "path_to_anatomy": dict(evidence_index),
    }
