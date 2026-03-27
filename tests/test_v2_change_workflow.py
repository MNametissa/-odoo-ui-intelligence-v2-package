from __future__ import annotations

import unittest

from odoo_ui_intelligence.v2 import build_source_graph, build_semantic_anatomy, plan_change, find_residue, verify_state_parity, build_token_bridge
from tests.common import load_fixture_registry


class V2ChangeWorkflowTests(unittest.TestCase):
    def test_plan_change_sidebar_shell_has_patch_order(self):
        registry, _ = load_fixture_registry()
        graph = build_source_graph(registry)
        anatomy = build_semantic_anatomy(registry)
        plan = plan_change(registry, graph, anatomy, "add a sidebar and remove the navbar")
        self.assertEqual(plan["profile"], "sidebar-shell")
        self.assertTrue(plan["patch_order"])
        self.assertTrue(any(item["name"] == "shell.navbar" for item in plan["priority_anatomies"]))

    def test_residue_hunter_glassmorphism_returns_notes(self):
        registry, _ = load_fixture_registry()
        residue = find_residue(registry, "apply global glassmorphism")
        self.assertEqual(residue["profile"], "global-glassmorphism")
        self.assertTrue(residue["notes"])

    def test_state_parity_returns_summary(self):
        registry, _ = load_fixture_registry()
        payload = verify_state_parity(registry, scope="shell")
        self.assertGreaterEqual(payload["summary"]["ok"], 0)
        self.assertGreaterEqual(payload["checked_components"], 0)

    def test_token_bridge_has_candidates(self):
        registry, _ = load_fixture_registry()
        payload = build_token_bridge(registry)
        self.assertTrue(payload["candidate_tokens"])
