from __future__ import annotations

import json
import tempfile
from pathlib import Path

from odoo_ui_intelligence.pipeline import run_scan

_CACHE = None


def load_fixture_registry():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    fixtures_root = Path(__file__).resolve().parent / "fixtures"
    with tempfile.TemporaryDirectory() as tmp_dir:
        output_root = Path(tmp_dir)
        registry = run_scan(fixtures_root / "sample_odoo", output_root, fixtures_root / "sample_uiux")
        registry_path = output_root / "registry" / "generated" / "registry.json"
        persisted = json.loads(registry_path.read_text(encoding="utf-8"))
        _CACHE = (persisted, None)
    return _CACHE
