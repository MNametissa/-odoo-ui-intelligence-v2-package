from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from ..utils import scope_from_path
from .residue_hunter import _infer_profile
from .source_graph import graph_impact

CHANGE_PROFILES = {
    "theme-recolor": {
        "surface": "global_recolor",
        "priority_paths": ["primary_variables", "navbar.variables", "webclient_templates", "report", "dark"],
        "verification": [
            "verify-no-legacy-colors",
            "find-residue theme-recolor",
            "verify-state-parity shell",
        ],
    },
    "sidebar-shell": {
        "surface": "shell_navigation_sidebar",
        "priority_paths": ["webclient", "navbar", "control_panel", "breadcrumb", "layout", "systray"],
        "verification": [
            "verify-state-parity shell",
            "verify-responsive shell",
            "find-residue sidebar-shell",
        ],
    },
    "global-glassmorphism": {
        "surface": "theme_switcher",
        "priority_paths": ["navbar", "control_panel", "dialog", "sheet", "card", "panel", "dropdown"],
        "verification": [
            "find-residue global-glassmorphism",
            "verify-state-parity surface",
            "verify-responsive shell",
        ],
    },
}


def infer_change_profile(request: str) -> str:
    return _infer_profile(request)


def plan_change(registry: dict, graph: dict, anatomy: dict, request: str) -> dict:
    profile_name = infer_change_profile(request)
    profile = CHANGE_PROFILES[profile_name]
    surface = next((item for item in registry.get("change_surfaces", []) if item.get("name") == profile["surface"]), None)
    impact = graph_impact(graph, profile["surface"], depth=2, limit=80)

    impacted_paths = []
    impacted_modules = defaultdict(int)
    for node in impact.get("impacted_nodes", []):
        if node.get("path") and node["path"] not in impacted_paths:
            impacted_paths.append(node["path"])
        for path in node.get("paths", []):
            if path not in impacted_paths:
                impacted_paths.append(path)
        if node.get("module"):
            impacted_modules[node["module"]] += 1

    anatomies = [item for item in anatomy.get("anatomies", []) if any(token in item["name"] for token in profile["priority_paths"]) or profile_name.split("-")[0] in item["name"]]
    if profile_name == "sidebar-shell":
        anatomies = [item for item in anatomy.get("anatomies", []) if item["name"] in {"shell.navbar", "shell.control_panel", "dialog.modal"}] + [item for item in anatomies if item["name"] not in {"shell.navbar", "shell.control_panel", "dialog.modal"}]

    patch_order = _patch_order(profile_name)
    impacted_bundles = _impacted_bundles(registry, impacted_modules, impacted_paths)
    impacted_states = _impacted_states(registry, surface.get("components", []) if surface else [])
    return {
        "request": request,
        "profile": profile_name,
        "change_surface": surface,
        "impacted_modules": [{"module": k, "score": v} for k, v in sorted(impacted_modules.items(), key=lambda item: item[1], reverse=True)[:25]],
        "impacted_paths": impacted_paths[:120],
        "impacted_bundles": impacted_bundles,
        "scope_summary": _scope_summary(impacted_paths),
        "impacted_states": impacted_states,
        "priority_anatomies": anatomies,
        "overlay_surfaces": _overlay_surfaces(profile_name),
        "runtime_selector_candidates": _runtime_selector_candidates(profile_name),
        "likely_failure_points": _likely_failure_points(profile_name),
        "patch_targets": _patch_targets(profile_name, registry),
        "addon_patch_targets": _addon_patch_targets(profile_name),
        "patch_order": patch_order,
        "verification_commands": profile["verification"],
        "verification_checklist": _verification_checklist(profile_name),
        "notes": _notes_for_profile(profile_name),
    }


def _patch_order(profile_name: str) -> list[dict]:
    if profile_name == "sidebar-shell":
        return [
            {"step": 1, "focus": "shell layout", "details": "Refactor webclient layout and shell anatomy before styling."},
            {"step": 2, "focus": "navbar extraction", "details": "Extract responsibilities from navbar into sidebar-capable shell components."},
            {"step": 3, "focus": "control panel coupling", "details": "Resolve breadcrumb portal and control-panel/mobile dependencies."},
            {"step": 4, "focus": "state polish", "details": "Verify hover/focus/selected/mobile parity before finalizing."},
        ]
    if profile_name == "global-glassmorphism":
        return [
            {"step": 1, "focus": "token bridge", "details": "Define translucency, border, blur, and shadow tokens first."},
            {"step": 2, "focus": "shell and overlays", "details": "Move navbar/control-panel/dialog/dropdown surfaces together."},
            {"step": 3, "focus": "cards and sheets", "details": "Normalize panels, cards, form sheets, and embedded surfaces."},
            {"step": 4, "focus": "residue cleanup", "details": "Hunt opaque backgrounds, legacy borders, and mismatched states."},
        ]
    return [
        {"step": 1, "focus": "token source", "details": "Update primary variables and explicit semantic token bridge."},
        {"step": 2, "focus": "shell + control", "details": "Recolor navbar, control panel, dialogs, controls, and feedback components together."},
        {"step": 3, "focus": "reports/dark", "details": "Clear report, print, and dark-mode residue."},
        {"step": 4, "focus": "verification", "details": "Run residue, responsive, and state parity checks."},
    ]


def _notes_for_profile(profile_name: str) -> list[str]:
    if profile_name == "sidebar-shell":
        return [
            "Treat shell navigation as a structural refactor, not as a CSS-only operation.",
            "Do not remove top-nav traces until breadcrumbs, systray, and mobile collapse paths are verified.",
        ]
    if profile_name == "global-glassmorphism":
        return [
            "Glassmorphism is a system change: opacity, blur, borders, shadows, states, and contrast must move together.",
            "Whitelist any surface that must remain opaque before claiming success.",
        ]
    return [
        "Global recolor is incomplete until reports, dark assets, login/layout templates, and module-local literals are verified.",
        "Use residue hunting after every recolor pass.",
    ]


def _scope_summary(paths: list[str]) -> list[dict]:
    counts = defaultdict(int)
    for path in paths:
        counts[scope_from_path(path)] += 1
    return [{"scope": scope, "path_count": count} for scope, count in sorted(counts.items(), key=lambda item: item[1], reverse=True)]


def _impacted_bundles(registry: dict, impacted_modules: dict[str, int], impacted_paths: list[str]) -> list[dict]:
    impacted_path_set = set(impacted_paths)
    bundles = []
    for asset in registry.get("assets", []):
        score = impacted_modules.get(asset.get("module"), 0)
        if asset.get("path") in impacted_path_set:
            score += 2
        if not score:
            continue
        bundles.append(
            {
                "module": asset.get("module"),
                "bundle": asset.get("bundle"),
                "manifest_path": asset.get("path"),
                "score": score,
            }
        )
    return sorted(bundles, key=lambda item: item["score"], reverse=True)[:20]


def _impacted_states(registry: dict, component_names: list[str]) -> list[dict]:
    wanted = set(component_names)
    grouped = defaultdict(set)
    for item in registry.get("component_states", []):
        component_name = item.get("component_name")
        if component_name in wanted:
            grouped[component_name].add(item.get("state"))
    return [
        {"component": name, "states": sorted(states)}
        for name, states in sorted(grouped.items())
    ]


def _patch_targets(profile_name: str, registry: dict) -> list[dict]:
    file_paths = {item.get("path") for item in registry.get("files", [])}
    zones = []
    if profile_name == "sidebar-shell":
        targets = {
            "shell core": [
                "addons/web/static/src/webclient/webclient.js",
                "addons/web/static/src/webclient/webclient.xml",
                "addons/web/static/src/webclient/webclient.scss",
                "addons/web/static/src/webclient/navbar/navbar.js",
                "addons/web/static/src/webclient/navbar/navbar.xml",
                "addons/web/static/src/webclient/navbar/navbar.scss",
                "addons/web/static/src/webclient/navbar/navbar.variables.scss",
            ],
            "control panel and breadcrumbs": [
                "addons/web/static/src/search/control_panel/control_panel.js",
                "addons/web/static/src/search/control_panel/control_panel.xml",
                "addons/web/static/src/search/control_panel/control_panel.scss",
                "addons/web/static/src/search/breadcrumbs/breadcrumbs.js",
                "addons/web/static/src/search/breadcrumbs/breadcrumbs.xml",
            ],
            "layout coupling": [
                "addons/web/static/src/webclient/actions/action_container.js",
                "addons/web/static/src/webclient/actions/action_container.xml",
                "addons/web/static/src/webclient/main_components_container/main_components_container.js",
                "addons/web/static/src/webclient/main_components_container/main_components_container.xml",
            ],
        }
    elif profile_name == "global-glassmorphism":
        targets = {
            "theme variables": [
                "addons/web/static/src/scss/primary_variables.scss",
                "addons/web/static/src/scss/bootstrap_overridden.scss",
                "addons/web/static/src/webclient/navbar/navbar.variables.scss",
            ],
            "shell and overlay surfaces": [
                "addons/web/static/src/webclient/webclient.scss",
                "addons/web/static/src/core/dialog/dialog.scss",
                "addons/web/static/src/core/dropdown/dropdown.scss",
                "addons/web/static/src/search/control_panel/control_panel.scss",
            ],
            "report surfaces": [
                "addons/web/views/report_templates.xml",
            ],
        }
    else:
        targets = {
            "theme variables": [
                "addons/web/static/src/scss/primary_variables.scss",
                "addons/web/static/src/scss/bootstrap_overridden.scss",
                "addons/web/static/src/webclient/navbar/navbar.variables.scss",
            ],
            "backend chrome": [
                "addons/web/static/src/webclient/webclient.scss",
                "addons/web/static/src/webclient/navbar/navbar.scss",
                "addons/web/static/src/search/control_panel/control_panel.scss",
                "addons/web/static/src/core/dialog/dialog.scss",
            ],
            "report and dark surfaces": [
                "addons/web/views/report_templates.xml",
            ],
        }
    for zone, paths in targets.items():
        present = [path for path in paths if path in file_paths]
        if present:
            zones.append({"zone": zone, "paths": present})
    return zones


def _verification_checklist(profile_name: str) -> list[str]:
    if profile_name == "sidebar-shell":
        return [
            "Confirm navbar, control panel, breadcrumbs, systray, and action container still share compatible offsets.",
            "Exercise at least one dialog, one dropdown, and one shell-mounted overlay inside the transformed shell.",
            "Verify main components, notifications, and overlay containers stay aligned with the content lane on desktop.",
            "Review shell parity output for hover, focus, active, selected, and mobile gaps.",
            "Review responsive shell probes before removing top-nav traces.",
        ]
    if profile_name == "global-glassmorphism":
        return [
            "Review backend, portal, website, report, and dark-mode residues separately.",
            "Verify opacity, blur, border, and contrast surfaces together, not one component at a time.",
            "Confirm report bundles and PDF-facing assets are either migrated or explicitly excluded.",
        ]
    return [
        "Review backend, report, and dark traces separately.",
        "Confirm hardcoded colors and bundle-local overrides are reduced after each pass.",
        "Verify state parity before declaring recolor complete.",
    ]


def _addon_patch_targets(profile_name: str) -> list[dict]:
    if profile_name != "sidebar-shell":
        return []

    repo_root = Path(__file__).resolve().parents[2]
    addon_files = [
        repo_root / "sandbox_addons" / "odoo_ui_shell_proof" / "__manifest__.py",
        repo_root / "sandbox_addons" / "odoo_ui_shell_proof" / "static" / "src" / "xml" / "shell_proof.xml",
        repo_root / "sandbox_addons" / "odoo_ui_shell_proof" / "static" / "src" / "js" / "webclient_shell_proof.js",
        repo_root / "sandbox_addons" / "odoo_ui_shell_proof" / "static" / "src" / "scss" / "shell_proof.scss",
    ]
    present = [str(path.relative_to(repo_root)) for path in addon_files if path.exists()]
    if not present:
        return []
    return [
        {
            "zone": "sandbox proof addon overlay",
            "paths": present,
            "notes": [
                "Use the disposable addon overlay first when proving shell reflow on the clean sandbox.",
                "Keep core Odoo patch targets as reference surfaces, but prefer addon XML/JS/SCSS hooks in this proof stage.",
            ],
        }
    ]


def _overlay_surfaces(profile_name: str) -> list[dict]:
    if profile_name != "sidebar-shell":
        return []
    return [
        {
            "surface": "dialog.modal",
            "selectors": [".o_v2_shell_main_components_container", ".o-overlay-container", ".o-overlay-item", ".o_dialog", ".modal-dialog", ".modal-content"],
            "runtime_channel": "overlay service via main components",
        },
        {
            "surface": "notification.toast",
            "selectors": [".o_v2_shell_main_components_container", ".o_notification_manager", ".o_notification", ".o_notification_close"],
            "runtime_channel": "notification service via main components",
        },
        {
            "surface": "search.dropdown",
            "selectors": [".o_searchview_dropdown_toggler", ".o_search_bar_menu", ".o-dropdown--menu"],
            "runtime_channel": "control-panel search menu",
        },
    ]


def _runtime_selector_candidates(profile_name: str) -> list[str]:
    if profile_name != "sidebar-shell":
        return []
    return [
        "body[data-v2-shell-layout='desktop-reflow']",
        ".o_v2_shell_workspace",
        ".o_v2_shell_content_lane",
        ".o_v2_shell_action_container",
        ".o_v2_shell_main_components_container",
        ".o_notification_manager",
        ".o_notification",
        ".o-overlay-container",
        ".o-overlay-item",
        ".o_dialog",
        ".modal-dialog",
        ".modal-content",
        ".o_searchview_dropdown_toggler",
        ".o_search_bar_menu",
    ]


def _likely_failure_points(profile_name: str) -> list[str]:
    if profile_name != "sidebar-shell":
        return []
    return [
        "fixed-position secondary surfaces that ignore the reserved sidebar width",
        "dialogs or dropdowns clipped by content-lane overflow",
        "z-index conflicts between navbar, main-components overlays, and control-panel menus",
        "focus drift when modal or dropdown interaction re-enters the transformed shell",
    ]
