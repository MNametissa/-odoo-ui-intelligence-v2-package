from __future__ import annotations

from collections import defaultdict

from ..ids import stable_id


FAMILY_RULES = {
    "navbar.desktop": {
        "markers": ("navbar", "o_main_navbar"),
        "kinds": ("shell", "navigation"),
    },
    "navbar.mobile_menu": {
        "markers": ("navbar", "menu", "app_menu", "home_menu"),
        "kinds": ("shell", "mobile"),
    },
    "card.bootstrap": {
        "markers": (".card", " card", "card-"),
        "kinds": ("card", "bootstrap"),
    },
    "card.form_sheet": {
        "markers": ("o_form_sheet", "formView-sheet", "<sheet"),
        "kinds": ("card", "form"),
    },
    "card.kanban_record": {
        "markers": ("o_kanban_record", "kanban"),
        "kinds": ("card", "kanban"),
    },
    "card.dashboard": {
        "markers": ("dashboard", "board", "o_kanban_dashboard"),
        "kinds": ("card", "dashboard"),
    },
    "card.portal": {
        "markers": ("portal", "card", "portal_my"),
        "kinds": ("card", "portal"),
    },
    "card.website_sale": {
        "markers": ("wsale", "product_card", "website_sale"),
        "kinds": ("card", "website"),
    },
    "card.pos_product": {
        "markers": ("product_card", "point_of_sale", "pos"),
        "kinds": ("card", "pos"),
    },
    "report.layout_block": {
        "markers": ("external_layout", "html_container", "report"),
        "kinds": ("report", "print"),
    },
}


def analyze(files: list[dict], components: list[dict], report_surfaces: list[dict]) -> dict:
    buckets = defaultdict(lambda: {"paths": set(), "modules": set(), "layers": set(), "evidence": set()})
    component_paths = {component["name"]: set(component.get("paths", [])) for component in components}
    report_paths = {surface["path"] for surface in report_surfaces}
    for entry in files:
        path = entry["path"]
        lower_path = path.lower()
        for family_name, rule in FAMILY_RULES.items():
            if any(marker.lower() in lower_path for marker in rule["markers"]):
                bucket = buckets[family_name]
                bucket["paths"].add(path)
                bucket["modules"].add(entry["module"])
                bucket["layers"].add(entry["layer"])
                bucket["evidence"].add("path_marker")
    for family_name, paths in component_paths.items():
        if family_name == "navbar":
            buckets["navbar.desktop"]["paths"].update(paths)
            buckets["navbar.desktop"]["evidence"].add("component_map")
        if family_name == "card":
            buckets["card.bootstrap"]["paths"].update(paths)
            buckets["card.bootstrap"]["evidence"].add("component_map")
        if family_name == "kanban_card":
            buckets["card.kanban_record"]["paths"].update(paths)
            buckets["card.kanban_record"]["evidence"].add("component_map")
    for path in report_paths:
        buckets["report.layout_block"]["paths"].add(path)
        buckets["report.layout_block"]["evidence"].add("report_surface")
    families = []
    for family_name, bucket in sorted(buckets.items()):
        if not bucket["paths"]:
            continue
        families.append(
            {
                "id": stable_id("component_family", family_name),
                "name": family_name,
                "kinds": list(FAMILY_RULES.get(family_name, {}).get("kinds", ())),
                "paths": sorted(bucket["paths"])[:40],
                "modules": sorted(bucket["modules"]),
                "layers": sorted(bucket["layers"]),
                "evidence_types": sorted(bucket["evidence"]),
            }
        )
    return {"component_families": families}
