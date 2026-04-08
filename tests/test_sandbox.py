from __future__ import annotations

import tempfile
import unittest
import zipfile
from pathlib import Path

from odoo_ui_intelligence.sandbox import build_sandbox_config, extract_zip_tree, sync_addon_into_sandbox


class SandboxHelpersTests(unittest.TestCase):
    def test_extract_zip_tree_strips_common_root(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            archive_path = tmp / "sample.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("odoo-19.0/odoo/release.py", "version_info = (19, 0, 0, 'final', 0, '')\n")
                archive.writestr("odoo-19.0/addons/web/__manifest__.py", "{}\n")
            sandbox_root = tmp / "sandbox"
            payload = extract_zip_tree(archive_path, sandbox_root)
            self.assertEqual(payload["top_level_roots"], ["odoo-19.0"])
            self.assertTrue((sandbox_root / "odoo" / "release.py").exists())
            self.assertTrue((sandbox_root / "addons" / "web" / "__manifest__.py").exists())

    def test_build_sandbox_config_includes_dbfilter_and_addons(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            sandbox_root = tmp / "odoo19"
            extra = tmp / "extra_addons"
            config = build_sandbox_config(
                sandbox_root=sandbox_root,
                database="odoo_ui_shell_test",
                http_port=8173,
                data_dir=tmp / "data",
                extra_addons=[extra],
            )
            self.assertIn(f"addons_path = {sandbox_root / 'addons'},{sandbox_root / 'odoo' / 'addons'},{extra}", config)
            self.assertIn("dbfilter = ^odoo_ui_shell_test$", config)
            self.assertIn("http_port = 8173", config)

    def test_sync_addon_into_sandbox_copies_tree(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            addon_source = tmp / "repo_addon" / "sample_addon"
            addon_source.mkdir(parents=True)
            (addon_source / "__manifest__.py").write_text("{}", encoding="utf-8")
            sandbox_root = tmp / "sandbox"
            payload = sync_addon_into_sandbox(addon_source, sandbox_root)
            destination = Path(payload["addon_destination"])
            self.assertTrue(destination.exists())
            self.assertTrue((destination / "__manifest__.py").exists())


if __name__ == "__main__":
    unittest.main()
