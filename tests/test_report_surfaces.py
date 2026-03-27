from __future__ import annotations

import unittest

from common import load_fixture_registry


class ReportSurfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, _ = load_fixture_registry()

    def test_report_surfaces_are_mapped(self):
        self.assertTrue(self.registry["report_surfaces"])
        kinds = {item["kind"] for item in self.registry["report_surfaces"]}
        self.assertIn("report_asset_bundle", kinds)
        self.assertIn("report_template", kinds)
        self.assertIn("report_stylesheet", kinds)

    def test_report_change_surface_exists(self):
        surface = next(item for item in self.registry["change_surfaces"] if item["name"] == "report_print_restyling")
        self.assertTrue(surface["paths"])


if __name__ == "__main__":
    unittest.main()
