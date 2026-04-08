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
        template_names = sorted(set(names))
        template_inherits = sorted(set(inherits))
        template_calls = sorted(set(calls))
        template_key = ",".join(template_names or template_inherits or [entry["path"]])
        template_id = stable_id("template", entry["path"], template_key)
        templates.append(
            {
                "id": template_id,
                "module": entry["module"],
                "module_id": entry["module_id"],
                "file_id": entry["id"],
                "path": entry["path"],
                "primary_name": (template_names or template_inherits or [entry["path"]])[0],
                "names": template_names,
                "inherits": template_inherits,
                "calls": template_calls,
                "owl": 'owl="1"' in text or "owl='1'" in text,
                "classes": classes[:25],
            }
        )
        for call in template_calls:
            relationships.append(
                {
                    "id": stable_id("relationship", template_id, call),
                    "from_id": template_id,
                    "to_id": None,
                    "kind": "template_calls",
                    "target_ref": call,
                }
            )
        for inherit in template_inherits:
            relationships.append(
                {
                    "id": stable_id("relationship", template_id, inherit),
                    "from_id": template_id,
                    "to_id": None,
                    "kind": "template_inherits",
                    "target_ref": inherit,
                }
            )
    return {"templates": templates, "relationships": relationships}
