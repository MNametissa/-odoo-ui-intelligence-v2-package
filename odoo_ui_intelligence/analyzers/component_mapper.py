from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from ..config import COMPONENT_MARKERS
from ..ids import stable_id
from ..utils import read_text


def analyze(source_root: Path, files: list[dict]) -> dict:
    bucket = defaultdict(lambda: {"paths": set(), "modules": set(), "layers": set(), "matches": 0})
    for entry in files:
        if entry["extension"] not in {".xml", ".js", ".scss", ".css"}:
            continue
        text = read_text(source_root / entry["path"])
        for name, markers in COMPONENT_MARKERS.items():
            if any(marker in text for marker in markers):
                bucket[name]["paths"].add(entry["path"])
                bucket[name]["modules"].add(entry["module"])
                bucket[name]["layers"].add(entry["layer"])
                bucket[name]["matches"] += 1
    components = []
    for name, payload in sorted(bucket.items()):
        components.append(
            {
                "id": stable_id("component", name),
                "name": name,
                "occurrence_count": payload["matches"],
                "paths": sorted(payload["paths"])[:25],
                "modules": sorted(payload["modules"]),
                "layers": sorted(payload["layers"]),
            }
        )
    return {"components": components}
