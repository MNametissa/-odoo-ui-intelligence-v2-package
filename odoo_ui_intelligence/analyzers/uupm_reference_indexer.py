from __future__ import annotations

import csv
from pathlib import Path

from ..ids import stable_id
from ..utils import read_text


TEXT_SUFFIXES = {".md", ".txt", ".csv", ".py", ".json", ".ts", ".cjs"}


def _category_for(path: str) -> str:
    if path.startswith("src/ui-ux-pro-max/data/") or path.startswith("cli/assets/data/"):
        return "data_catalog"
    if path.startswith("src/ui-ux-pro-max/scripts/") or path.startswith("cli/assets/scripts/") or path.startswith("cli/src/"):
        return "script_or_cli"
    if "/templates/" in path:
        return "template"
    if "/references/" in path:
        return "reference_doc"
    if path.endswith("README.md") or path.endswith("CLAUDE.md"):
        return "root_doc"
    if path.endswith("SKILL.md"):
        return "skill"
    return "misc"


def _title_and_summary(text: str, fallback: str) -> tuple[str, str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    title = fallback
    summary = ""
    for line in lines:
        if line.startswith("#"):
            title = line.lstrip("#").strip()
            break
    for line in lines:
        if not line.startswith("#"):
            summary = line[:220]
            break
    return title, summary


def _keywords(path: str, category: str) -> list[str]:
    parts = [part for part in Path(path).parts if part not in {"src", "cli", "assets", "data", "templates", "references"}]
    words = []
    for part in parts:
        base = part.rsplit(".", 1)[0]
        for token in base.replace("-", "_").split("_"):
            if token and token not in words:
                words.append(token)
    if category not in words:
        words.append(category)
    return words[:16]


def analyze(comparative_root: Path | None) -> dict:
    if not comparative_root or not comparative_root.exists():
        return {"uupm_references": [], "uupm_summary": {"available": False, "count": 0}}
    references = []
    for path in sorted(comparative_root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel_path = path.relative_to(comparative_root).as_posix()
        if "/.git/" in rel_path:
            continue
        text = read_text(path)
        category = _category_for(rel_path)
        title, summary = _title_and_summary(text, Path(rel_path).name)
        reference = {
            "id": stable_id("uupm_reference", rel_path),
            "path": rel_path,
            "category": category,
            "title": title,
            "summary": summary,
            "line_count": len(text.splitlines()),
            "keywords": _keywords(rel_path, category),
            "citation_excerpt": "\n".join(text.splitlines()[:3])[:300],
        }
        if path.suffix.lower() == ".csv":
            rows = list(csv.reader(text.splitlines()))
            reference["row_count"] = max(len(rows) - 1, 0)
            reference["column_count"] = len(rows[0]) if rows else 0
        references.append(reference)
    summary = {
        "available": True,
        "count": len(references),
        "categories": sorted({item["category"] for item in references}),
    }
    return {"uupm_references": references, "uupm_summary": summary}
