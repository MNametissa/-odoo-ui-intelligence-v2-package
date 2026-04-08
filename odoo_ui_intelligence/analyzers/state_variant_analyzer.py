from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from ..config import COMPONENT_MARKERS
from ..config import STATE_PATTERNS
from ..ids import stable_id
from ..utils import read_text


def analyze(source_root: Path, files: list[dict]) -> dict:
    component_states = []
    component_variants = []
    bucket = defaultdict(lambda: {"count": 0, "paths": set(), "modules": set(), "layers": set()})
    for entry in files:
        if entry["extension"] not in {".scss", ".css", ".xml", ".js"}:
            continue
        text = read_text(source_root / entry["path"]).lower()
        matched_components = [
            component
            for component, markers in COMPONENT_MARKERS.items()
            if any(marker.lower() in text for marker in markers)
        ]
        if not matched_components:
            continue
        matched_states = [
            state
            for state, needles in STATE_PATTERNS.items()
            if any(needle.lower() in text for needle in needles)
        ]
        if not matched_states:
            matched_states = ["default"]
        for component in matched_components:
            bucket[(component, "default")]["count"] += 1
            bucket[(component, "default")]["paths"].add(entry["path"])
            bucket[(component, "default")]["modules"].add(entry["module"])
            bucket[(component, "default")]["layers"].add(entry["layer"])
            for state in matched_states:
                if state == "default":
                    continue
                bucket[(component, state)]["count"] += 1
                bucket[(component, state)]["paths"].add(entry["path"])
                bucket[(component, state)]["modules"].add(entry["module"])
                bucket[(component, state)]["layers"].add(entry["layer"])
    for (component, state), payload in sorted(bucket.items()):
        component_states.append(
            {
                "id": stable_id("component_state", component, state),
                "component_name": component,
                "state": state,
                "occurrence_count": payload["count"],
                "paths": sorted(payload["paths"])[:25],
                "modules": sorted(payload["modules"]),
                "layers": sorted(payload["layers"]),
            }
        )
        component_variants.append(
            {
                "id": stable_id("component_variant", component, state),
                "component_name": component,
                "variant": state,
                "paths": sorted(payload["paths"])[:25],
                "modules": sorted(payload["modules"]),
                "layers": sorted(payload["layers"]),
            }
        )
    return {"component_states": component_states, "component_variants": component_variants}
