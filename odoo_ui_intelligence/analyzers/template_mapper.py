from __future__ import annotations

from pathlib import Path

from ..ids import stable_id
from ..utils import TEMPLATE_CALL_RE, TEMPLATE_INHERIT_RE, TEMPLATE_NAME_RE, extract_classes, read_text


def analyze(source_root: Path, files: list[dict]) -> dict:
    templates = []
    relationships = []
    for entry in files:
        if entry["extension"] != ".xml":
            continue
        text = read_text(source_root / entry["path"])
        names = TEMPLATE_NAME_RE.findall(text)
        inherits = TEMPLATE_INHERIT_RE.findall(text)
        calls = TEMPLATE_CALL_RE.findall(text)
        if not (names or inherits or calls or "<template" in text):
            continue
        classes = extract_classes(text)
        template_id = stable_id("template", entry["path"], ",".join(sorted(names)))
        templates.append(
            {
                "id": template_id,
                "module": entry["module"],
                "module_id": entry["module_id"],
                "file_id": entry["id"],
                "path": entry["path"],
                "names": sorted(set(names)),
                "inherits": sorted(set(inherits)),
                "calls": sorted(set(calls)),
                "owl": 'owl="1"' in text or "owl='1'" in text,
                "classes": classes[:25],
            }
        )
        for call in sorted(set(calls)):
            relationships.append(
                {
                    "id": stable_id("relationship", template_id, call),
                    "from_id": template_id,
                    "to_id": None,
                    "kind": "template_calls",
                    "target_ref": call,
                }
            )
    return {"templates": templates, "relationships": relationships}
