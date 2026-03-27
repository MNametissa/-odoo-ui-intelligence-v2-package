from __future__ import annotations

import unittest

from common import load_fixture_registry


class StyleAndTrapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, _ = load_fixture_registry()

    def test_hex_color_extraction(self):
        values = {item["value"] for item in self.registry["color_values"]}
        self.assertIn("#714B67", values)
        self.assertIn("#875A7B", values)

    def test_duplication_group_exists(self):
        duplicates = {item["value"] for item in self.registry["duplication_groups"]}
        self.assertIn("#875A7B", duplicates)

    def test_trap_detection_finds_patch_or_color(self):
        trap_kinds = {item["kind"] for item in self.registry["traps"]}
        self.assertTrue({"hardcoded_color_residue", "js_patch_hotspot"} & trap_kinds)


if __name__ == "__main__":
    unittest.main()
