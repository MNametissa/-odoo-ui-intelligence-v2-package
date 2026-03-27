from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from odoo_ui_intelligence.pipeline import run_scan, sync_runtime_registry


def _write_sample_runtime_matrix(runtime_root: Path) -> None:
    runtime_root.mkdir(parents=True, exist_ok=True)
    payload = {
        "available": True,
        "base_url": "http://127.0.0.1:8173",
        "database": "test_db",
        "profiles": [
            {
                "profile": "desktop",
                "viewport": {"width": 1440, "height": 1024},
                "is_mobile": False,
                "has_touch": False,
                "final_url": "http://127.0.0.1:8173/odoo/apps",
                "selectors": [
                    {"selector": ".o_main_navbar", "found": True, "styles": {"height": "46px", "background-color": "rgb(113, 99, 158)"}},
                    {"selector": ".o_control_panel", "found": True, "styles": {"height": "60px", "background-color": "rgb(255, 255, 255)"}},
                    {"selector": ".o_input", "found": True, "styles": {"padding-top": "2px", "padding-right": "4px", "padding-bottom": "2px", "padding-left": "4px", "background-color": "rgba(0, 0, 0, 0)", "border-bottom-width": "1px", "border-radius": "0px", "font-size": "14px"}},
                    {"selector": ".modal .modal-content", "found": True, "styles": {"border-radius": "4px"}},
                ],
            },
            {
                "profile": "phone_portrait",
                "viewport": {"width": 390, "height": 844},
                "is_mobile": True,
                "has_touch": True,
                "final_url": "http://127.0.0.1:8173/odoo/apps",
                "selectors": [
                    {"selector": ".o_main_navbar", "found": True, "styles": {"height": "46px", "background-color": "rgb(113, 99, 158)"}},
                    {"selector": ".o_control_panel", "found": True, "styles": {"height": "61px", "background-color": "rgb(255, 255, 255)"}},
                    {"selector": ".o_input", "found": True, "styles": {"padding-top": "2px", "padding-right": "4px", "padding-bottom": "2px", "padding-left": "4px", "background-color": "rgba(0, 0, 0, 0)", "border-bottom-width": "1px", "border-radius": "0px", "font-size": "14px"}},
                ],
            },
        ],
        "summary": {
            "baseline_profile": "desktop",
            "profiles": ["desktop", "phone_portrait"],
            "diffs": [
                {"profile": "desktop", "changes": []},
                {
                    "profile": "phone_portrait",
                    "changes": [
                        {"selector": ".o_control_panel", "property": "height", "baseline": "60px", "profile": "61px"},
                    ],
                },
            ],
        },
    }
    (runtime_root / "sample_matrix").mkdir(parents=True, exist_ok=True)
    (runtime_root / "sample_matrix" / "responsive-matrix.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")


class RuntimeProofIntegrationTests(unittest.TestCase):
    def test_sync_runtime_registry_ingests_profiles_and_summaries(self):
        fixtures_root = Path(__file__).resolve().parent / "fixtures"
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_root = Path(tmp_dir)
            run_scan(fixtures_root / "sample_odoo", output_root, fixtures_root / "sample_uiux")
            _write_sample_runtime_matrix(output_root / "artifacts" / "runtime")
            registry = sync_runtime_registry(output_root)
            self.assertTrue(registry["runtime_surface_profiles"])
            self.assertTrue(registry["responsive_runtime_summaries"])
            navbar_metric = next(
                item for item in registry["resolved_metrics"] if item["family"] == "navbar.desktop" and item["metric"] == "height"
            )
            self.assertEqual(navbar_metric["confidence"], "source_plus_runtime")
            self.assertTrue(any(item["evidence_type"] == "runtime" for item in registry["metric_evidence"] if item["metric_id"] == navbar_metric["id"]))
            self.assertTrue(any(item["status"] == "source_plus_runtime" for item in registry["runtime_proofs"] if item["metric_id"] == navbar_metric["id"]))


if __name__ == "__main__":
    unittest.main()
