from __future__ import annotations

import unittest

from common import load_fixture_registry


class ResolvedMetricTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, _ = load_fixture_registry()

    def test_navbar_desktop_height_metric_exists(self):
        metric = next(
            item for item in self.registry["resolved_metrics"] if item["family"] == "navbar.desktop" and item["metric"] == "height"
        )
        self.assertEqual(metric["value"], "46px")

    def test_card_family_metrics_exist(self):
        families = {item["family"] for item in self.registry["resolved_metrics"]}
        self.assertIn("card.form_sheet", families)
        self.assertIn("card.kanban_record", families)
        self.assertIn("card.pos_product", families)

    def test_runtime_proofs_follow_metrics(self):
        metric_ids = {item["id"] for item in self.registry["resolved_metrics"]}
        proof_metric_ids = {item["metric_id"] for item in self.registry["runtime_proofs"]}
        self.assertTrue(metric_ids.issubset(proof_metric_ids))


if __name__ == "__main__":
    unittest.main()
