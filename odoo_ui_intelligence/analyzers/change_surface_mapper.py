from __future__ import annotations

from collections import defaultdict

from ..config import CHANGE_SURFACE_DEFS, GLOBAL_WEB_FILES
from ..ids import stable_id


def analyze(files, style_values, components, patterns, overrides, component_states, report_surfaces):
    change_surfaces = []
    paths = [entry["path"] for entry in files]
    report_paths = sorted({item["path"] for item in report_surfaces})
    top_hardcoded_color_paths = []
    for item in style_values:
        if item["kind"] == "hex_color" and item["occurrence_count"] >= 4:
            top_hardcoded_color_paths.extend(item["paths"])
    top_hardcoded_color_paths = sorted(set(top_hardcoded_color_paths))
    component_map = {item["name"]: item for item in components}
    pattern_map = {item["name"]: item for item in patterns}
    state_map = {item["state"]: item for item in component_states}
    for name, definition in CHANGE_SURFACE_DEFS.items():
        matched = set()
        hidden_dependencies = []
        for keyword in definition["keywords"]:
            for path in paths:
                if keyword in path:
                    matched.add(path)
        if name == "global_recolor":
            matched.update(GLOBAL_WEB_FILES)
            matched.update(top_hardcoded_color_paths[:20])
            matched.update(report_paths[:15])
            hidden_dependencies.extend(
                [
                    "Bootstrap and Odoo pre-variable layers both contribute color surfaces.",
                    "Module-local SCSS and XML literals can survive central token changes.",
                    "Template and JS-driven state classes can reintroduce Odoo traces after palette swaps.",
                    "Printed report assets and inline preview styles can preserve old colors after backend cleanup.",
                ]
            )
        elif name == "theme_switcher":
            matched.update(path for path in paths if "dark" in path or "theme" in path or "pre_variables" in path)
            matched.update(path for path in report_paths if "report" in path)
            hidden_dependencies.extend(
                [
                    "Asset bundle boundaries split light and dark surfaces.",
                    "Template-level asset calls and session-driven client state can block partial theme implementations.",
                    "Report preview and PDF bundles do not automatically follow backend theme toggles.",
                ]
            )
        elif name == "shell_navigation_sidebar":
            matched.update(path for path in paths if any(token in path for token in ("navbar", "menu", "systray", "webclient", "home_menu")))
            if "navbar" in component_map:
                matched.update(component_map["navbar"]["paths"])
            if "control_panel_pattern" in pattern_map:
                matched.update(pattern_map["control_panel_pattern"]["paths"])
            hidden_dependencies.extend(
                [
                    "Navbar, app menu, systray, action container, and shell styles are distributed across XML, JS, and SCSS.",
                    "Top-level navigation changes require structural template and registry-aware controller alignment.",
                ]
            )
        elif name == "spacing_normalization":
            matched.update(path for path in paths if any(token in path for token in ("form", "list", "kanban", "sheet", "dialog")))
            matched.update(path for path in report_paths if any(token in path for token in ("report", "layout")))
            hidden_dependencies.append("Shared layout rhythm is spread across Bootstrap variables, generic web UI SCSS, and app-specific surfaces.")
        elif name == "border_radius_cleanup":
            matched.update(path for path in paths if any(token in path for token in ("scss", "dialog", "navbar", "kanban", "list")))
            matched.update(path for path in report_paths if any(token in path for token in ("report", "layout")))
            hidden_dependencies.append("Radius and border residues persist in app-local components even after global variable cleanup.")
        elif name == "hover_focus_state_cleanup":
            matched.update(path for path in paths if any(token in path for token in ("button", "dropdown", "list", "navbar", "search")))
            hidden_dependencies.append("Hover without focus parity and readonly/edit mode transitions create invisible regression zones.")
        elif name == "cross_app_harmonization":
            matched.update(path for path in paths if any(token in path for token in ("crm", "hr_", "project", "sale", "website", "account")))
            hidden_dependencies.append("Similar structures are implemented differently across modules, especially list/form/kanban shells and settings screens.")
        elif name == "report_print_restyling":
            matched.update(report_paths)
            hidden_dependencies.extend(
                [
                    "QWeb report templates, report asset bundles, and PDF reset layers must change together.",
                    "Inline preview styles and company-attachment driven SCSS can leave print-specific residue behind.",
                    "External layout variants create layout-specific divergence even when report content templates are shared.",
                ]
            )
        relevant_patterns = [item["name"] for item in patterns if item["paths"] and any(path in matched for path in item["paths"])]
        relevant_components = [item["name"] for item in components if item["paths"] and any(path in matched for path in item["paths"])]
        relevant_overrides = [item["id"] for item in overrides if item["path"] in matched][:20]
        relevant_states = [state for state, item in state_map.items() if any(path in matched for path in item["paths"])]
        change_surfaces.append(
            {
                "id": stable_id("change_surface", name),
                "name": name,
                "description": definition["description"],
                "paths": sorted(matched)[:40],
                "patterns": relevant_patterns[:15],
                "components": relevant_components[:20],
                "state_dependencies": relevant_states,
                "override_dependencies": relevant_overrides,
                "hidden_dependencies": hidden_dependencies,
            }
        )
    return {"change_surfaces": change_surfaces}
