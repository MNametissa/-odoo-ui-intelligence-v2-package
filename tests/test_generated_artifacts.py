from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from odoo_ui_intelligence.pipeline import run_scan


class GeneratedArtifactTests(unittest.TestCase):
    def test_scan_writes_registry_and_docs(self):
        fixtures_root = Path(__file__).resolve().parent / "fixtures"
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_root = Path(tmp_dir)
            run_scan(fixtures_root / "sample_odoo", output_root, fixtures_root / "sample_uiux")
            self.assertTrue((output_root / "registry" / "generated" / "registry.json").exists())
            self.assertTrue((output_root / "registry" / "generated" / "runtime_surface_profiles.json").exists())
            self.assertTrue((output_root / "registry" / "generated" / "responsive_runtime_summaries.json").exists())
            self.assertTrue((output_root / "docs" / "change-surfaces.md").exists())
            self.assertTrue((output_root / "analyzers" / "source_cartographer" / "README.md").exists())
            self.assertTrue((output_root / "artifacts" / "query-index.sqlite").exists())
            self.assertTrue((output_root / "artifacts" / "install-manifest.json").exists())
            self.assertTrue((output_root / "artifacts" / "source-roots.json").exists())


if __name__ == "__main__":
    unittest.main()
