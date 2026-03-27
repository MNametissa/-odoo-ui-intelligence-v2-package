from __future__ import annotations

from pathlib import Path

from ..ids import stable_id
from ..utils import TEMPLATE_CALL_RE, parse_manifest, read_text

REPORT_BUNDLES = {"web.report_assets_common", "web.report_assets_pdf", "web.assets_web_print"}
REPORT_CALL_MARKERS = (
    't-call="web.html_container"',
    "t-call='web.html_container'",
    't-call="web.external_layout',
    "t-call='web.external_layout",
    't-call="web.minimal_layout"',
    "t-call='web.minimal_layout'",
)


def analyze(source_root: Path, files: list[dict]) -> dict:
    report_surfaces = []
    for entry in files:
        path = source_root / entry["path"]
        if entry["path"].endswith("__manifest__.py"):
            manifest = parse_manifest(path)
            for bundle, items in sorted(manifest.get("assets", {}).items()):
                if bundle not in REPORT_BUNDLES:
                    continue
                report_surfaces.append(
                    {
                        "id": stable_id("report_surface", entry["module"], bundle),
                        "kind": "report_asset_bundle",
                        "module": entry["module"],
                        "module_id": entry["module_id"],
                        "path": entry["path"],
                        "bundle": bundle,
                        "asset_paths": list(items),
                        "inline_style_count": 0,
                        "template_calls": [],
                    }
                )
        elif entry["extension"] == ".xml":
            text = read_text(path)
            if "/report/" in entry["path"] or entry["path"].split("/")[-1].startswith("report") or any(marker in text for marker in REPORT_CALL_MARKERS):
                report_surfaces.append(
                    {
                        "id": stable_id("report_surface", entry["path"]),
                        "kind": "report_template",
                        "module": entry["module"],
                        "module_id": entry["module_id"],
                        "path": entry["path"],
                        "bundle": None,
                        "asset_paths": [],
                        "inline_style_count": text.count("<style"),
                        "template_calls": sorted(set(TEMPLATE_CALL_RE.findall(text))),
                    }
                )
        elif entry["extension"] in {".scss", ".css"}:
            if "/report/" in entry["path"] or "report_" in entry["path"] or "asset_styles_company_report" in entry["path"] or "web_print" in entry["path"]:
                report_surfaces.append(
                    {
                        "id": stable_id("report_surface", entry["path"]),
                        "kind": "report_stylesheet",
                        "module": entry["module"],
                        "module_id": entry["module_id"],
                        "path": entry["path"],
                        "bundle": None,
                        "asset_paths": [],
                        "inline_style_count": 0,
                        "template_calls": [],
                    }
                )
    return {"report_surfaces": report_surfaces}
