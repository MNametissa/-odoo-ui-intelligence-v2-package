from __future__ import annotations

import unittest

from common import load_fixture_registry


class ChangeSurfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, _ = load_fixture_registry()

    def test_global_recolor_surface_exists(self):
        surface = next(item for item in self.registry["change_surfaces"] if item["name"] == "global_recolor")
        self.assertTrue(surface["paths"])
        self.assertTrue(surface["hidden_dependencies"])

    def test_shell_navigation_surface_captures_navbar(self):
        surface = next(item for item in self.registry["change_surfaces"] if item["name"] == "shell_navigation_sidebar")
        self.assertTrue(any("navbar" in path or "sample_templates.xml" in path for path in surface["paths"]))


if __name__ == "__main__":
    unittest.main()
