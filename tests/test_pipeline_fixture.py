from __future__ import annotations

import unittest

from odoo_ui_intelligence.schema import validate_registry

from common import load_fixture_registry


class PipelineFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, _ = load_fixture_registry()

    def test_registry_validates(self):
        self.assertEqual(validate_registry(self.registry), [])

    def test_registry_has_expected_entities(self):
        self.assertGreaterEqual(len(self.registry["modules"]), 2)
        self.assertGreaterEqual(len(self.registry["views"]), 2)
        self.assertGreaterEqual(len(self.registry["templates"]), 1)
        self.assertGreaterEqual(len(self.registry["js_entities"]), 2)
        self.assertGreaterEqual(len(self.registry["change_surfaces"]), 3)
        self.assertIn("odoo_root", self.registry["meta"]["source_reference"])

    def test_view_inheritance_link_is_resolved(self):
        resolved = [item for item in self.registry["view_inheritance_links"] if item["parent_view_id"]]
        self.assertTrue(resolved)


if __name__ == "__main__":
    unittest.main()
