from __future__ import annotations

from collections import Counter
from pathlib import Path

from ..config import INTERESTING_EXTENSIONS
from ..utils import is_ui_relevant, list_files, relative_path


def _module_roots(source_root: Path) -> list[Path]:
    roots = []
    for candidate in (source_root / "addons", source_root / "odoo" / "addons"):
        if candidate.exists():
            roots.append(candidate)
    return roots


def analyze(source_root: Path, scanned_modules: list[dict], scanned_files: list[dict]) -> dict:
    manifest_paths = []
    all_relevant_files = []
    ui_relevant_files = []
    root_breakdown = []
    for root in _module_roots(source_root):
        local_manifests = sorted(root.glob("*/__manifest__.py"))
        local_relevant = []
        local_ui = []
        for manifest_path in local_manifests:
            module_root = manifest_path.parent
            for path in list_files(module_root):
                if path.name == "__manifest__.py" or path.suffix.lower() in INTERESTING_EXTENSIONS:
                    rel_path = relative_path(path, source_root)
                    local_relevant.append(rel_path)
                    if is_ui_relevant(rel_path, path.suffix.lower()):
                        local_ui.append(rel_path)
        manifest_paths.extend(local_manifests)
        all_relevant_files.extend(local_relevant)
        ui_relevant_files.extend(local_ui)
        root_breakdown.append(
            {
                "root": relative_path(root, source_root),
                "module_count": len(local_manifests),
                "relevant_file_count": len(local_relevant),
                "ui_relevant_file_count": len(local_ui),
            }
        )
    scanned_paths = {item["path"] for item in scanned_files}
    coverage = {
        "module_roots": root_breakdown,
        "source_scope_coverage": {
            "modules_scanned": len(scanned_modules),
            "modules_total": len(manifest_paths),
            "files_scanned": len(scanned_files),
            "files_total": len(all_relevant_files),
            "modules_percent": round((len(scanned_modules) / len(manifest_paths) * 100), 2) if manifest_paths else 0.0,
            "files_percent": round((len(scanned_files) / len(all_relevant_files) * 100), 2) if all_relevant_files else 0.0,
        },
        "ui_surface_coverage": {
            "ui_relevant_files_scanned": sum(1 for item in scanned_files if item.get("ui_relevant")),
            "ui_relevant_files_total": len(ui_relevant_files),
            "ui_relevant_files_percent": round(
                (sum(1 for item in scanned_files if item.get("ui_relevant")) / len(ui_relevant_files) * 100), 2
            )
            if ui_relevant_files
            else 0.0,
        },
        "scan_gaps": sorted(set(all_relevant_files) - scanned_paths)[:200],
    }
    reports = [
        {
            "id": f"coverage_report:{section}",
            "name": section,
            "values": values,
        }
        for section, values in coverage.items()
        if isinstance(values, dict)
    ]
    reports.append(
        {
            "id": "coverage_report:roots",
            "name": "module_roots",
            "values": {"roots": root_breakdown},
        }
    )
    return {"coverage": coverage, "coverage_reports": reports}
