from __future__ import annotations

import unittest

from common import load_fixture_registry


class CoverageAndUUPMTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, _ = load_fixture_registry()

    def test_multi_root_coverage_is_reported(self):
        coverage = self.registry["meta"]["coverage_detail"]
        source_scope = coverage["source_scope_coverage"]
        self.assertEqual(source_scope["modules_scanned"], 5)
        self.assertEqual(source_scope["modules_total"], 5)
        self.assertEqual(source_scope["modules_percent"], 100.0)

    def test_uupm_references_are_indexed(self):
        self.assertTrue(self.registry["uupm_references"])
        paths = {item["path"] for item in self.registry["uupm_references"]}
        self.assertIn("README.md", paths)
        self.assertIn("src/ui-ux-pro-max/data/styles.csv", paths)


if __name__ == "__main__":
    unittest.main()
