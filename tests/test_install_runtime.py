from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from odoo_ui_intelligence.install import doctor, install_embedded_runtime
from odoo_ui_intelligence.pipeline import run_scan


class InstallRuntimeTests(unittest.TestCase):
    def test_install_and_doctor(self):
        fixtures_root = Path(__file__).resolve().parent / "fixtures"
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_root = Path(tmp_dir)
            run_scan(fixtures_root / "sample_odoo", output_root, fixtures_root / "sample_uiux")
            manifest = install_embedded_runtime(output_root)
            self.assertTrue(manifest["query_index"]["row_count"] > 0)
            checks = doctor(output_root)["checks"]
            self.assertTrue(checks["registry_present"])
            self.assertTrue(checks["query_index_present"])
            self.assertTrue(checks["install_manifest_present"])


if __name__ == "__main__":
    unittest.main()
