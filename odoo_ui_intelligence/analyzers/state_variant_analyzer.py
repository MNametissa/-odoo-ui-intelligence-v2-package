from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from ..config import STATE_PATTERNS
from ..ids import stable_id
from ..utils import read_text


def analyze(source_root: Path, files: list[dict]) -> dict:
    component_states = []
    component_variants = []
    bucket = defaultdict(lambda: {"count": 0, "paths": set(), "modules": set()})
    for entry in files:
        if entry["extension"] not in {".scss", ".css", ".xml", ".js"}:
            continue
        text = read_text(source_root / entry["path"]).lower()
        for state, needles in STATE_PATTERNS.items():
            if any(needle.lower() in text for needle in needles):
                bucket[state]["count"] += 1
                bucket[state]["paths"].add(entry["path"])
                bucket[state]["modules"].add(entry["module"])
    for state, payload in sorted(bucket.items()):
        component_states.append(
            {
                "id": stable_id("component_state", state),
                "state": state,
                "occurrence_count": payload["count"],
                "paths": sorted(payload["paths"])[:25],
                "modules": sorted(payload["modules"]),
            }
        )
        component_variants.append(
            {
                "id": stable_id("component_variant", state),
                "variant": state,
                "paths": sorted(payload["paths"])[:25],
                "modules": sorted(payload["modules"]),
            }
        )
    return {"component_states": component_states, "component_variants": component_variants}
