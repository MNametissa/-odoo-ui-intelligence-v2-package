from __future__ import annotations

import unittest

from odoo_ui_intelligence.ids import stable_id


class StableIdTests(unittest.TestCase):
    def test_stable_id_is_deterministic(self):
        self.assertEqual(stable_id("view", "a", "b"), stable_id("view", "a", "b"))

    def test_stable_id_changes_with_payload(self):
        self.assertNotEqual(stable_id("view", "a", "b"), stable_id("view", "a", "c"))


if __name__ == "__main__":
    unittest.main()
