from __future__ import annotations

from collections import defaultdict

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
    return {
        "request": request,
        "profile": profile_name,
        "change_surface": surface,
        "impacted_modules": [{"module": k, "score": v} for k, v in sorted(impacted_modules.items(), key=lambda item: item[1], reverse=True)[:25]],
        "impacted_paths": impacted_paths[:120],
        "priority_anatomies": anatomies,
        "patch_order": patch_order,
        "verification_commands": profile["verification"],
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
