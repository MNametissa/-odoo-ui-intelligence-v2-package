from __future__ import annotations

import unittest
from pathlib import Path

from odoo_ui_intelligence.runtime_probe import (
    build_responsive_configs,
    build_odoo_login_url,
    build_odoo_target_url,
    build_probe_selectors,
    infer_responsive_profile,
    list_responsive_profiles,
    list_surface_sets,
    normalize_responsive_profiles,
    normalize_surface_sets,
    normalize_style_props,
    parse_probe_actions,
    parse_viewport_spec,
    resolve_target_url,
    summarize_responsive_matrix,
)


class RuntimeProbeTests(unittest.TestCase):
    def test_normalize_style_props_deduplicates(self):
        self.assertEqual(normalize_style_props([" height ", "height", "color", ""]), ["height", "color"])

    def test_resolve_target_url_for_local_file(self):
        fixture = Path(__file__).resolve().parent / "fixtures" / "sample_runtime.html"
        resolved = resolve_target_url(str(fixture))
        self.assertTrue(resolved.startswith("file://"))
        self.assertIn("sample_runtime.html", resolved)

    def test_build_odoo_login_url(self):
        self.assertEqual(
            build_odoo_login_url("http://127.0.0.1:8173", database="demo_db"),
            "http://127.0.0.1:8173/web/login?db=demo_db",
        )
        self.assertEqual(
            build_odoo_login_url("http://127.0.0.1:8173/odoo", database="demo_db"),
            "http://127.0.0.1:8173/odoo/login?db=demo_db",
        )

    def test_build_odoo_target_url(self):
        self.assertEqual(build_odoo_target_url("http://127.0.0.1:8173", "/odoo/apps"), "http://127.0.0.1:8173/odoo/apps")
        self.assertIsNone(build_odoo_target_url("http://127.0.0.1:8173", None))

    def test_normalize_responsive_profiles_defaults_to_all(self):
        self.assertEqual(normalize_responsive_profiles(), list_responsive_profiles())

    def test_surface_sets_default_to_shell(self):
        self.assertEqual(normalize_surface_sets(), ["shell"])
        self.assertIn("dialogs", list_surface_sets())
        self.assertIn("secondary_shell", list_surface_sets())

    def test_build_probe_selectors_merges_surface_sets_and_custom(self):
        selectors = build_probe_selectors(surface_sets=["shell", "inputs", "secondary_shell"], selectors=[".custom"])
        self.assertIn(".o_main_navbar", selectors)
        self.assertIn(".o_input", selectors)
        self.assertIn(".o_notification_manager", selectors)
        self.assertIn(".custom", selectors)

    def test_build_probe_selectors_custom_only_does_not_force_shell(self):
        selectors = build_probe_selectors(surface_sets=None, selectors=[".custom"])
        self.assertEqual(selectors, [".custom"])

    def test_normalize_responsive_profiles_rejects_unknown(self):
        with self.assertRaisesRegex(ValueError, "unknown_responsive_profile:watch"):
            normalize_responsive_profiles(["desktop", "watch"])

    def test_summarize_responsive_matrix_detects_style_changes(self):
        summary = summarize_responsive_matrix(
            [
                {
                    "profile": "desktop",
                    "selectors": [
                        {"selector": ".o_main_navbar", "found": True, "styles": {"height": "46px", "display": "flex"}}
                    ],
                },
                {
                    "profile": "phone_portrait",
                    "selectors": [
                        {"selector": ".o_main_navbar", "found": True, "styles": {"height": "56px", "display": "block"}}
                    ],
                },
            ]
        )
        self.assertEqual(summary["baseline_profile"], "desktop")
        phone_changes = next(item for item in summary["diffs"] if item["profile"] == "phone_portrait")["changes"]
        self.assertTrue(any(change.get("property") == "height" for change in phone_changes))
        self.assertTrue(any(change.get("property") == "display" for change in phone_changes))

    def test_parse_viewport_spec(self):
        self.assertEqual(parse_viewport_spec("320x568"), (320, 568))
        with self.assertRaisesRegex(ValueError, "invalid_viewport_spec:abc"):
            parse_viewport_spec("abc")

    def test_infer_responsive_profile(self):
        self.assertTrue(infer_responsive_profile(390, 844)["is_mobile"])
        self.assertFalse(infer_responsive_profile(1440, 1024)["is_mobile"])

    def test_build_responsive_configs_accepts_custom_viewports(self):
        configs = build_responsive_configs(profiles=["desktop"], viewport_specs=["320x568"])
        names = [item["name"] for item in configs]
        self.assertIn("desktop", names)
        self.assertIn("custom_320x568", names)

    def test_parse_probe_actions_supports_multiple_action_types(self):
        actions = parse_probe_actions(
            [
                "click:.btn-primary",
                "hover:.o_kanban_record",
                "wait:.modal",
                "press:Control+k",
                "fill:input[name='name']=Administrator",
                "sleep:1500",
            ]
        )
        self.assertEqual(actions[0], {"kind": "click", "selector": ".btn-primary"})
        self.assertEqual(actions[3], {"kind": "press", "value": "Control+k"})
        self.assertEqual(actions[4]["selector"], "input[name='name']")
        self.assertEqual(actions[4]["value"], "Administrator")
        self.assertEqual(actions[5], {"kind": "sleep", "milliseconds": 1500})

    def test_parse_probe_actions_rejects_invalid_action(self):
        with self.assertRaisesRegex(ValueError, "invalid_probe_action:click"):
            parse_probe_actions(["click"])
        with self.assertRaisesRegex(ValueError, "invalid_probe_action:fill:.name"):
            parse_probe_actions(["fill:.name"])


if __name__ == "__main__":
    unittest.main()
