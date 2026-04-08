from __future__ import annotations

from collections import Counter

from ..utils import scope_from_path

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
        hay = " ".join(
            [
                str(item.get("kind", "")),
                str(item.get("raw_value", "")),
                " ".join(item.get("paths", [])),
            ]
        ).lower()
        if any(keyword in hay for keyword in profile["keywords"]):
            style_hits.append(item)

    color_hits = [item for item in registry.get("color_values", []) if item.get("occurrence_count", 0) >= 5][:50]
    traps = [item for item in registry.get("traps", []) if item.get("kind") in profile["trap_kinds"] or _trap_matches_keywords(item, profile["keywords"])][:40]
    report_surfaces = registry.get("report_surfaces", [])[:40] if profile_name in {"theme-recolor", "global-glassmorphism"} else []
    asset_residues = [
        item for item in registry.get("assets", [])
        if _asset_matches_profile(item, profile_name, profile["keywords"])
    ][:40]
    scope_counter = Counter()
    for path in _candidate_paths(surface, style_hits, color_hits, traps, report_surfaces, asset_residues):
        scope_counter[scope_from_path(path)] += 1
    dark_mode_paths = sorted(
        {
            path
            for path in _candidate_paths(surface, style_hits, color_hits, traps, report_surfaces, asset_residues)
            if scope_from_path(path) == "dark"
        }
    )[:40]

    return {
        "request": request,
        "profile": profile_name,
        "change_surface": surface,
        "candidate_style_residues": style_hits[:80],
        "candidate_color_residues": color_hits,
        "candidate_asset_residues": asset_residues,
        "candidate_traps": traps,
        "report_surfaces": report_surfaces,
        "scope_summary": [{"scope": scope, "hit_count": count} for scope, count in scope_counter.most_common()],
        "dark_mode_paths": dark_mode_paths,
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


def _asset_matches_profile(item: dict, profile_name: str, keywords: list[str]) -> bool:
    bundle = str(item.get("bundle", "")).lower()
    path = str(item.get("path", "")).lower()
    if profile_name == "sidebar-shell":
        return "backend" in bundle or "webclient" in path or "web.assets_backend" in bundle
    if profile_name == "global-glassmorphism":
        return any(marker in bundle for marker in ("frontend", "backend", "common", "report")) or any(keyword in path for keyword in keywords)
    return any(marker in bundle for marker in ("backend", "frontend", "common", "report"))


def _candidate_paths(surface: dict | None, style_hits: list[dict], color_hits: list[dict], traps: list[dict], report_surfaces: list[dict], asset_residues: list[dict]) -> list[str]:
    paths: list[str] = []
    for collection in [surface.get("paths", []) if surface else [], *(item.get("paths", []) for item in style_hits), *(item.get("paths", []) for item in color_hits), *(item.get("paths", []) for item in traps)]:
        for path in collection:
            if path not in paths:
                paths.append(path)
    for item in report_surfaces + asset_residues:
        path = item.get("path")
        if path and path not in paths:
            paths.append(path)
        for asset_path in item.get("asset_paths", []):
            if asset_path and asset_path not in paths:
                paths.append(asset_path.lstrip("/"))
    return paths
