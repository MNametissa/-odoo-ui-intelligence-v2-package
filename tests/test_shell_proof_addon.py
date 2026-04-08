from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ADDON_ROOT = ROOT / "sandbox_addons" / "odoo_ui_shell_proof"


class ShellProofAddonTests(unittest.TestCase):
    def test_manifest_declares_backend_assets(self):
        text = (ADDON_ROOT / "__manifest__.py").read_text(encoding="utf-8")
        self.assertIn('"web.assets_backend"', text)
        self.assertIn("webclient_shell_proof.js", text)
        self.assertIn("shell_proof.scss", text)
        self.assertIn("shell_proof.xml", text)

    def test_xml_injects_sidebar_and_action_container_patch(self):
        text = (ADDON_ROOT / "static" / "src" / "xml" / "shell_proof.xml").read_text(encoding="utf-8")
        self.assertIn('t-inherit="web.WebClient"', text)
        self.assertIn("o_v2_shell_sidebar", text)
        self.assertIn("o_v2_shell_workspace", text)
        self.assertIn("o_v2_shell_content_lane", text)
        self.assertIn('data-proof-action="dialog"', text)
        self.assertIn('data-proof-action="notification"', text)
        self.assertIn('t-inherit="web.ActionContainer"', text)
        self.assertIn("o_v2_shell_action_container", text)

    def test_js_patches_action_and_main_components(self):
        text = (ADDON_ROOT / "static" / "src" / "js" / "webclient_shell_proof.js").read_text(encoding="utf-8")
        self.assertIn("ActionContainer", text)
        self.assertIn("MainComponentsContainer", text)
        self.assertIn("o_v2_shell_action_container", text)
        self.assertIn("o_v2_shell_main_components_container", text)
        self.assertIn("desktop-reflow", text)
        self.assertIn("sidebarAware", text)
        self.assertIn("ConfirmationDialog", text)
        self.assertIn("notificationService", text)
        self.assertIn("KeyD", text)
        self.assertIn("KeyN", text)

    def test_scss_reserves_sidebar_width_on_desktop(self):
        text = (ADDON_ROOT / "static" / "src" / "scss" / "shell_proof.scss").read_text(encoding="utf-8")
        self.assertIn("--o-v2-shell-sidebar-reserved-width: 18.5rem", text)
        self.assertIn(".o_v2_shell_workspace", text)
        self.assertIn(".o_v2_shell_content_lane", text)
        self.assertIn(".o_v2_shell_sidebar", text)
        self.assertIn(".o-main-components-container.o_v2_shell_main_components_container", text)
        self.assertIn(".o_notification_manager", text)
        self.assertIn(".o-overlay-container", text)
        self.assertIn(".modal-content", text)


if __name__ == "__main__":
    unittest.main()
