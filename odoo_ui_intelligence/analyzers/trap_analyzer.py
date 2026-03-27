from __future__ import annotations

from collections import Counter

from ..ids import stable_id


def analyze(style_values, overrides, change_surfaces, component_states, selectors, modules, report_surfaces):
    hardcoded_traps = []
    priority_traps = []
    other_traps = []
    findings = []
    for item in style_values:
        if item["kind"] == "hex_color" and item["occurrence_count"] >= 8:
            hardcoded_traps.append(
                {
                    "id": stable_id("trap", "hardcoded_color", item["raw_value"]),
                    "kind": "hardcoded_color_residue",
                    "severity": "high",
                    "summary": f"Raw color {item['raw_value']} appears {item['occurrence_count']} times.",
                    "paths": item["paths"],
                }
            )
    for item in overrides:
        if item["kind"] in {"js_patch", "view_inheritance"}:
            other_traps.append(
                {
                    "id": stable_id("trap", item["kind"], item["path"], item["target"]),
                    "kind": f"{item['kind']}_hotspot",
                    "severity": item["severity"],
                    "summary": f"{item['kind']} hotspot in {item['path']} targeting {item['target']}.",
                    "paths": [item["path"]],
                }
            )
    hover = next((item for item in component_states if item["state"] == "hover"), None)
    focus = next((item for item in component_states if item["state"] == "focus"), None)
    if hover and focus and hover["occurrence_count"] > focus["occurrence_count"] * 2:
        priority_traps.append(
            {
                "id": stable_id("trap", "state_asymmetry", "hover_focus"),
                "kind": "state_asymmetry",
                "severity": "high",
                "summary": "Hover state coverage significantly exceeds focus-state coverage.",
                "paths": sorted(set(hover["paths"]) - set(focus["paths"]))[:25],
            }
        )
    for selector in selectors:
        if selector["specificity_score"] >= 5:
            other_traps.append(
                {
                    "id": stable_id("trap", "specificity", selector["id"]),
                    "kind": "specificity_hotspot",
                    "severity": "medium",
                    "summary": f"Selector specificity hotspot: {selector['selector']}",
                    "paths": [selector["path"]],
                }
            )
    frontend_modules = [module for module in modules if module["frontend_relevant"]]
    if len(frontend_modules) > 150:
        priority_traps.append(
            {
                "id": stable_id("trap", "cross_app_divergence", len(frontend_modules)),
                "kind": "cross_app_divergence",
                "severity": "high",
                "summary": f"{len(frontend_modules)} modules expose frontend-relevant surfaces, increasing harmonization risk.",
                "paths": [module["path"] for module in frontend_modules[:25]],
            }
        )
    report_inline = [surface for surface in report_surfaces if surface["kind"] == "report_template" and surface["inline_style_count"]]
    if report_inline:
        priority_traps.append(
            {
                "id": stable_id("trap", "report_print_hotspot", len(report_inline)),
                "kind": "report_print_hotspot",
                "severity": "high",
                "summary": f"{len(report_inline)} report template files contain inline style blocks or preview-only CSS.",
                "paths": [item["path"] for item in report_inline[:25]],
            }
        )
    traps = hardcoded_traps[:30] + priority_traps[:20] + other_traps[:100]
    for surface in change_surfaces:
        findings.append(
            {
                "id": stable_id("finding", surface["name"]),
                "kind": "change_surface",
                "title": surface["name"],
                "summary": surface["description"],
                "path_count": len(surface["paths"]),
            }
        )
    findings.extend(
        {
            "id": stable_id("finding", trap["id"]),
            "kind": "trap",
            "title": trap["kind"],
            "summary": trap["summary"],
            "path_count": len(trap["paths"]),
        }
        for trap in traps[:50]
    )
    return {"traps": traps[:150], "findings": findings}
