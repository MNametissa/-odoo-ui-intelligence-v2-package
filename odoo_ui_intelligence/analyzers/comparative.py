from __future__ import annotations

import csv
from pathlib import Path

from ..ids import stable_id
from ..utils import read_text


def analyze(comparative_root: Path | None) -> dict:
    if not comparative_root or not comparative_root.exists():
        return {
            "reports": [
                {
                    "id": stable_id("report", "comparative_missing"),
                    "kind": "comparative",
                    "title": "UI/UX Pro Max Comparative Analysis",
                    "summary": "Comparative repository was not available locally.",
                }
            ],
            "comparative_summary": {
                "available": False,
                "useful_ideas": [],
                "insufficiencies": [],
                "absorb": [],
                "reject": [],
            },
        }
    csv_root = comparative_root / "src" / "ui-ux-pro-max" / "data"
    csv_summaries = []
    for csv_path in sorted(csv_root.glob("*.csv")):
        with csv_path.open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        csv_summaries.append({"name": csv_path.name, "rows": len(rows), "columns": list(rows[0].keys()) if rows else []})
    readme = read_text(comparative_root / "README.md")
    scripts = sorted(str(path.relative_to(comparative_root)).replace("\\", "/") for path in (comparative_root / "src" / "ui-ux-pro-max" / "scripts").glob("*.py"))
    cli_files = sorted(str(path.relative_to(comparative_root)).replace("\\", "/") for path in (comparative_root / "cli" / "src").rglob("*.ts"))
    summary = {
        "available": True,
        "csv_catalogs": csv_summaries,
        "scripts": scripts,
        "cli_files": cli_files,
        "useful_ideas": [
            "Searchable intelligence tables are a strong pattern for repeatable UI reasoning.",
            "Portable installer and update CLI shape should be mirrored for future registry refreshes.",
            "Decision-engine framing is useful when paired with real source-derived evidence.",
        ],
        "insufficiencies": [
            "It does not reverse-engineer a live application codebase or map cross-layer dependencies.",
            "It lacks view inheritance, asset override, selector hotspot, and residue-trap analysis.",
            "Its reasoning is category-driven rather than source-trace-driven, which is insufficient for Odoo UI transformations.",
        ],
        "absorb": [
            "Portable CLI/update flow",
            "Search-friendly data catalogs",
            "Decision summaries for human/agent consumption",
        ],
        "reject": [
            "Static style advice as a substitute for source-grounded Odoo mapping",
            "Framework-agnostic conclusions without layer evidence",
        ],
        "headline": readme.splitlines()[0] if readme else "",
    }
    return {
        "reports": [
            {
                "id": stable_id("report", "comparative"),
                "kind": "comparative",
                "title": "UI/UX Pro Max Comparative Analysis",
                "summary": "Compared the Odoo package architecture against the UI/UX Pro Max reasoning catalog and CLI patterns.",
            }
        ],
        "comparative_summary": summary,
    }
