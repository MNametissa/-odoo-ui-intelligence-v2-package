from __future__ import annotations

import unittest
from copy import deepcopy

from common import load_fixture_registry
from odoo_ui_intelligence.query_engine import (
    answer_query,
    infer_family_from_question,
    resolve_style,
    responsive_change_ranking,
    responsive_disappearance_report,
    runtime_surface_summary,
    search_uupm_references,
    what_breaks,
)


class QueryEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, _ = load_fixture_registry()
        cls.runtime_registry = deepcopy(cls.registry)
        cls.runtime_registry["runtime_surface_profiles"] = [
            {
                "id": "rsp1",
                "family": "navbar.desktop",
                "profile": "desktop",
                "selector": ".o_main_navbar",
                "found": True,
                "styles": {"height": "46px"},
            },
            {
                "id": "rsp2",
                "family": "control_panel.default",
                "profile": "desktop",
                "selector": ".o_control_panel",
                "found": True,
                "styles": {"height": "60px"},
            },
        ]
        cls.runtime_registry["responsive_runtime_summaries"] = [
            {
                "id": "rrs1",
                "family": "control_panel.default",
                "profile": "phone_portrait",
                "selector": ".o_control_panel",
                "property": "height",
                "baseline": "60px",
                "observed": "61px",
            },
            {
                "id": "rrs2",
                "family": "navbar.desktop",
                "profile": "phone_portrait",
                "selector": ".o_navbar_apps_menu",
                "issue": "presence_changed",
                "baseline_found": True,
                "profile_found": False,
            },
            {
                "id": "rrs2_dup",
                "family": "navbar.desktop",
                "profile": "phone_portrait",
                "selector": ".o_navbar_apps_menu",
                "issue": "presence_changed",
                "baseline_found": True,
                "profile_found": False,
            },
            {
                "id": "rrs3",
                "family": "button.base",
                "profile": "phone_portrait",
                "selector": ".btn",
                "property": "height",
                "baseline": "28px",
                "observed": "33px",
            },
        ]

    def test_navbar_height_query_returns_metric(self):
        payload = answer_query(self.registry, "quelle est la hauteur de la navbar desktop")
        self.assertEqual(payload["kind"], "resolved_metric")
        self.assertTrue(any(item["value"] == "46px" for item in payload["answer"]))

    def test_card_radius_resolve_style_returns_families(self):
        payload = resolve_style(self.registry, family="card.form_sheet", metric="radius")
        self.assertTrue(payload["metrics"])

    def test_what_breaks_returns_surface(self):
        payload = what_breaks(self.registry, "shell_navigation_sidebar")
        self.assertEqual(payload["surface"]["name"], "shell_navigation_sidebar")

    def test_uupm_search_returns_reference(self):
        payload = search_uupm_references(self.registry, "styles")
        self.assertTrue(payload["references"])

    def test_runtime_surface_summary_returns_responsive_changes(self):
        payload = runtime_surface_summary(self.runtime_registry, family="control_panel.default")
        self.assertTrue(payload["responsive_changes"])

    def test_responsive_disappearance_report_returns_hidden_mobile_surface(self):
        payload = responsive_disappearance_report(self.runtime_registry)
        self.assertTrue(any(item["selector"] == ".o_navbar_apps_menu" for item in payload))
        self.assertEqual(len([item for item in payload if item["selector"] == ".o_navbar_apps_menu"]), 1)

    def test_answer_query_handles_responsive_runtime_question(self):
        payload = answer_query(self.runtime_registry, "what changes across breakpoints for the control panel")
        self.assertEqual(payload["kind"], "responsive_runtime_summary")
        self.assertEqual(payload["answer"]["family"], "control_panel.default")

    def test_infer_family_from_question_detects_dialogs(self):
        self.assertEqual(infer_family_from_question("show runtime proof for dialogs"), "dialog.modal")
        self.assertEqual(infer_family_from_question("report runtime responsive"), "report.layout")

    def test_answer_query_handles_generic_runtime_family_question(self):
        payload = answer_query(self.runtime_registry, "show runtime proof for inputs")
        self.assertEqual(payload["kind"], "runtime_surface_summary")
        self.assertEqual(payload["answer"]["family"], "input.base")

    def test_responsive_change_ranking_orders_families(self):
        ranking = responsive_change_ranking(self.runtime_registry, profile="phone_portrait")
        self.assertEqual(ranking[0]["family"], "navbar.desktop")
        self.assertGreaterEqual(ranking[0]["change_count"], ranking[1]["change_count"])
        self.assertTrue(any(item["family"] == "control_panel.default" for item in ranking))
        self.assertTrue(any(item["family"] == "button.base" for item in ranking))


if __name__ == "__main__":
    unittest.main()
