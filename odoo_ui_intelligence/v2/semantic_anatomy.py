from __future__ import annotations

from collections import defaultdict

from ..ids import stable_id

CANONICAL_SURFACES = {
    "shell.webclient": {
        "scope": "backend",
        "markers": ["webclient", "WebClient", "o_web_client"],
        "path_markers": ["addons/web/static/src/webclient/webclient"],
        "slots": ["navbar", "action_container", "main_components", "content", "overlay_container"],
        "states": ["default", "mobile", "loading"],
        "notes": ["WebClient is the backend shell root; shell refactors must anchor here before touching local module patches."],
    },
    "shell.navbar": {
        "scope": "backend",
        "markers": ["navbar.desktop", "o_main_navbar", "navbar"],
        "path_markers": ["addons/web/static/src/webclient/navbar/"],
        "slots": ["apps_menu", "brand", "sections_menu", "systray", "breadcrumbs_portal", "mobile_sidebar"],
        "states": ["default", "hover", "focus", "active", "selected", "mobile"],
        "notes": ["Desktop shell is still top-nav centric; mobile sidebar already exists as an embedded sub-system."],
    },
    "shell.action_container": {
        "scope": "backend",
        "markers": ["ActionContainer", "action_container"],
        "path_markers": ["addons/web/static/src/webclient/actions/action_container"],
        "slots": ["main_action", "overlay_action", "dialog_mount", "router_target"],
        "states": ["default", "loading", "empty"],
        "notes": ["Layout changes that shift shell offsets or navbar ownership often break action container assumptions."],
    },
    "shell.main_components_container": {
        "scope": "backend",
        "markers": ["MainComponentsContainer", "main_components_container"],
        "path_markers": ["addons/web/static/src/webclient/main_components_container"],
        "slots": ["notifications", "effects", "dialogs", "services"],
        "states": ["default", "mobile"],
        "notes": ["Main component mounting affects overlays and service-owned UI chrome beyond static XML."],
    },
    "shell.control_panel": {
        "scope": "backend",
        "markers": ["control_panel_pattern", "o_control_panel", "breadcrumbs"],
        "path_markers": ["addons/web/static/src/search/control_panel/", "addons/web/static/src/search/breadcrumbs/"],
        "slots": ["main_buttons", "breadcrumbs", "actions", "navigation", "pager", "view_switcher"],
        "states": ["default", "sticky_mobile", "selected", "mobile"],
        "notes": ["Breadcrumbs can be portaled into the navbar in small layouts, so shell and control-panel changes must be planned together."],
    },
    "search.search_view": {
        "scope": "backend",
        "markers": ["o_searchview", "search_view", "search_panel"],
        "path_markers": ["addons/web/static/src/search/search", "addons/web/static/src/search/search_panel/"],
        "slots": ["search_bar", "facets", "filters", "groupby", "favorites", "search_panel"],
        "states": ["default", "active", "loading", "mobile"],
        "notes": ["Search view wrappers and search panel behavior often carry hidden spacing and sticky-state assumptions."],
    },
    "search.breadcrumbs": {
        "scope": "backend",
        "markers": ["breadcrumbs", "breadcrumb"],
        "path_markers": ["addons/web/static/src/search/breadcrumbs/"],
        "slots": ["trail", "items", "actions"],
        "states": ["default", "selected", "mobile"],
        "notes": ["Breadcrumbs can migrate between control panel and navbar depending on layout and viewport."],
    },
    "form.sheet": {
        "scope": "backend",
        "markers": ["form_sheet", "sheet", "o_form_sheet"],
        "path_markers": ["addons/web/static/src/views/form/"],
        "slots": ["header", "button_box", "groups", "notebook", "footer"],
        "states": ["readonly", "editable", "dirty", "saved"],
        "notes": ["Form compiler injects sheet wrappers and relocates button_box, so XML-level changes alone are insufficient."],
    },
    "form.header": {
        "scope": "backend",
        "markers": ["record_header_pattern", "statusbar_header", "header"],
        "path_markers": ["addons/web/static/src/views/form/"],
        "slots": ["statusbar", "header_buttons", "embedded_status_fields"],
        "states": ["readonly", "editable", "active"],
        "notes": [],
    },
    "dialog.modal": {
        "scope": "backend",
        "markers": ["dialog_action_layout_pattern", "o_dialog", "modal"],
        "path_markers": ["addons/web/static/src/core/dialog/"],
        "slots": ["header", "body", "footer", "close", "expand"],
        "states": ["default", "fullscreen", "inactive", "mobile", "focus"],
        "notes": ["Dialogs carry fullscreen mobile behavior and focus trapping; verify states and mobile behavior after restyling."],
    },
    "list.view": {
        "scope": "backend",
        "markers": ["list_toolbar_pattern", "o_list_view", "list"],
        "path_markers": ["addons/web/static/src/views/list/"],
        "slots": ["toolbar", "rows", "pager", "selection_actions"],
        "states": ["selected", "readonly", "loading", "empty", "compact"],
        "notes": [],
    },
    "kanban.card": {
        "scope": "backend",
        "markers": ["kanban_card_layout_pattern", "o_kanban_record", "kanban"],
        "path_markers": ["addons/web/static/src/views/kanban/"],
        "slots": ["header", "body", "footer", "actions", "badges"],
        "states": ["selected", "hover", "loading", "empty"],
        "notes": [],
    },
    "website.layout": {
        "scope": "website",
        "markers": ["website.layout", "wrapwrap", "o_header", "o_footer"],
        "path_markers": ["addons/website/views/", "addons/website/static/src/"],
        "slots": ["header", "hero", "content", "footer", "menu"],
        "states": ["default", "mobile"],
        "notes": ["Website inherits web assets selectively; backend shell assumptions do not transfer directly."],
    },
    "portal.layout": {
        "scope": "portal",
        "markers": ["portal", "portal_layout", "portal_my_home"],
        "path_markers": ["addons/portal/views/", "addons/portal/static/src/"],
        "slots": ["header", "content", "sidebar", "footer"],
        "states": ["default", "mobile"],
        "notes": ["Portal shares frontend roots but has distinct navbar, content spacing, and breadcrumb flows."],
    },
    "pos.navbar": {
        "scope": "pos",
        "markers": ["point_of_sale", "cashier_name", "proxy_status", "navbar"],
        "path_markers": ["addons/point_of_sale/static/src/app/components/navbar/"],
        "slots": ["brand", "cashier", "status", "actions"],
        "states": ["default", "selected", "mobile"],
        "notes": ["POS is a separate UI island with its own navbar and should never be treated as backend webclient chrome."],
    },
    "report.layout": {
        "scope": "report",
        "markers": ["report_print_restyling", "report.layout", "external_layout"],
        "path_markers": ["addons/", "/report/", "report_assets"],
        "slots": ["header", "body", "footer", "brand"],
        "states": ["print", "pdf"],
        "notes": [],
    },
}


def _item_haystack(item: dict) -> str:
    classes = item.get("classes", [])
    if isinstance(classes, list):
        class_text = " ".join(str(entry) for entry in classes)
    else:
        class_text = str(classes)
    return " ".join(
        [
            str(item.get("name", "")),
            str(item.get("primary_name", "")),
            str(item.get("family", "")),
            str(item.get("path", "")),
            str(item.get("kind", "")),
            str(item.get("entity_type", "")),
            " ".join(item.get("paths", [])),
            " ".join(item.get("names", [])),
            " ".join(item.get("inherits", [])),
            " ".join(item.get("calls", [])),
            " ".join(item.get("template_refs", [])),
            class_text,
        ]
    ).lower()


def _evidence_paths(registry: dict, markers: list[str], path_markers: list[str], cap: int = 40) -> list[str]:
    found: list[str] = []
    marker_set = {marker.lower() for marker in markers}
    path_marker_set = {marker.lower() for marker in path_markers}
    collections = (
        registry.get("files", []),
        registry.get("views", []),
        registry.get("templates", []),
        registry.get("js_entities", []),
        registry.get("owl_components", []),
        registry.get("component_families", []),
        registry.get("xml_patterns", []),
        registry.get("components", []),
        registry.get("patterns", []),
        registry.get("change_surfaces", []),
        registry.get("report_surfaces", []),
    )
    for collection in collections:
        for item in collection:
            hay = _item_haystack(item)
            if not (any(marker in hay for marker in marker_set) or any(marker in hay for marker in path_marker_set)):
                continue
            for path in [item.get("path"), *item.get("paths", [])]:
                if path and path not in found:
                    found.append(path)
                    if len(found) >= cap:
                        return found
    return found


def build_semantic_anatomy(registry: dict) -> dict:
    anatomies = []
    evidence_index = defaultdict(list)
    scope_counts = defaultdict(int)

    for name, config in CANONICAL_SURFACES.items():
        evidence_paths = _evidence_paths(registry, config["markers"], config.get("path_markers", []))
        anatomy = {
            "id": stable_id("anatomy", name),
            "name": name,
            "scope": config.get("scope", "backend"),
            "markers": config["markers"],
            "path_markers": config.get("path_markers", []),
            "slots": config["slots"],
            "states": config["states"],
            "evidence_paths": evidence_paths,
            "notes": list(config.get("notes", [])),
        }
        anatomies.append(anatomy)
        scope_counts[anatomy["scope"]] += 1
        for path in evidence_paths:
            evidence_index[path].append(anatomy["id"])

    return {
        "anatomies": anatomies,
        "coverage": {
            "count": len(anatomies),
            "surface_names": [item["name"] for item in anatomies],
            "scope_counts": dict(sorted(scope_counts.items())),
        },
        "path_to_anatomy": dict(evidence_index),
    }
