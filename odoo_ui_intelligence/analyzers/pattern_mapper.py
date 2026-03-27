from __future__ import annotations

from collections import defaultdict

from ..config import PATTERN_DEFINITIONS
from ..ids import stable_id


def analyze(components: list[dict], xml_patterns: list[dict], views: list[dict]) -> dict:
    component_lookup = {item["name"]: item for item in components}
    xml_lookup = {item["name"]: item for item in xml_patterns}
    patterns = []
    for pattern_name, markers in PATTERN_DEFINITIONS.items():
        paths = set()
        modules = set()
        evidence = []
        for component_name, component in component_lookup.items():
            if any(marker in component_name for marker in markers):
                paths.update(component["paths"])
                modules.update(component["modules"])
                evidence.append(f"component:{component_name}")
        for xml_name, xml_pattern in xml_lookup.items():
            if any(marker in xml_name for marker in markers):
                paths.update(xml_pattern["paths"])
                modules.update(xml_pattern["modules"])
                evidence.append(f"xml:{xml_name}")
        if pattern_name == "readonly_edit_switching_pattern":
            for view in views:
                if view["flags"]["has_button_box"] or view["flags"]["has_statusbar"]:
                    paths.add(view["path"])
                    modules.add(view["module"])
        if paths:
            patterns.append(
                {
                    "id": stable_id("pattern", pattern_name),
                    "name": pattern_name,
                    "paths": sorted(paths)[:25],
                    "modules": sorted(modules),
                    "evidence": evidence[:15],
                }
            )
    return {"patterns": patterns}
