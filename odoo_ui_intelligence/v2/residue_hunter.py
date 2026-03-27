from __future__ import annotations

RISK_RULES = {
    "theme-recolor": {
        "surface": "global_recolor",
        "keywords": ["color", "background", "border", "report", "dark"],
        "trap_kinds": ["hardcoded_color_residue", "report_surface_residue", "override_hotspot"],
        "notes": [
            "Check backend, reports, dark assets, login/layout templates, and module-local literals.",
            "Hardcoded hex/rgb literals in mail templates and report QWeb are critical residue candidates.",
        ],
    },
    "sidebar-shell": {
        "surface": "shell_navigation_sidebar",
        "keywords": ["navbar", "control_panel", "breadcrumb", "systray", "layout"],
        "trap_kinds": ["shell_layout_dependency", "control_panel_coupling", "state_gap", "override_hotspot"],
        "notes": [
            "Treat shell layout, navbar, control panel, breadcrumbs portal, systray, and responsive collapse together.",
            "Do not validate shell changes until hover/focus/mobile parity passes.",
        ],
    },
    "global-glassmorphism": {
        "surface": "theme_switcher",
        "keywords": ["background", "opacity", "shadow", "border", "dialog", "card", "panel"],
        "trap_kinds": ["opaque_surface_residue", "contrast_risk", "state_gap", "override_hotspot"],
        "notes": [
            "Glassmorphism requires shell, dialogs, cards, panels, dropdowns, and overlays to move together.",
            "Opaque reports or dense views may need explicit fallback surfaces or an approved exclusion list.",
        ],
    },
}


def find_residue(registry: dict, request: str) -> dict:
    profile_name = _infer_profile(request)
    profile = RISK_RULES[profile_name]
    surface = next((item for item in registry.get("change_surfaces", []) if item.get("name") == profile["surface"]), None)

    style_hits = []
    for item in registry.get("style_values", []):
        hay = " ".join([str(item.get("path", "")), str(item.get("property", "")), str(item.get("value", ""))]).lower()
        if any(keyword in hay for keyword in profile["keywords"]):
            style_hits.append(item)

    color_hits = [item for item in registry.get("color_values", []) if item.get("count", 0) >= 5][:50]
    traps = [item for item in registry.get("traps", []) if item.get("kind") in profile["trap_kinds"] or _trap_matches_keywords(item, profile["keywords"])][:40]
    report_surfaces = registry.get("report_surfaces", [])[:40] if profile_name in {"theme-recolor", "global-glassmorphism"} else []

    return {
        "request": request,
        "profile": profile_name,
        "change_surface": surface,
        "candidate_style_residues": style_hits[:80],
        "candidate_color_residues": color_hits,
        "candidate_traps": traps,
        "report_surfaces": report_surfaces,
        "notes": profile["notes"],
    }


def _infer_profile(request: str) -> str:
    lower = request.lower()
    if "glass" in lower:
        return "global-glassmorphism"
    if "sidebar" in lower or "navbar" in lower or "shell" in lower:
        return "sidebar-shell"
    return "theme-recolor"


def _trap_matches_keywords(item: dict, keywords: list[str]) -> bool:
    hay = " ".join([str(item.get("summary", "")), " ".join(item.get("paths", []))]).lower()
    return any(keyword in hay for keyword in keywords)
