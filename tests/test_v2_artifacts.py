from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from odoo_ui_intelligence.v2 import build_v2_artifacts, load_v2_artifacts
from tests.common import load_fixture_registry


class V2ArtifactTests(unittest.TestCase):
    def test_build_and_load_v2_artifacts(self):
        registry, _ = load_fixture_registry()
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            artifacts = build_v2_artifacts(root, registry)
            self.assertIn("source_graph", artifacts)
            self.assertGreater(artifacts["source_graph"]["summary"]["node_count"], 0)
            self.assertIn("report_surface", artifacts["source_graph"]["summary"]["kinds"])
            loaded = load_v2_artifacts(root)
            self.assertGreaterEqual(loaded["summary"]["semantic_anatomy"]["count"], 10)
