from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .embedded_index import build_query_index
from .query_engine import load_registry


def install_embedded_runtime(root: Path) -> dict:
    registry = load_registry(root)
    query_index = build_query_index(root, registry)
    manifest = {
        "query_index": query_index,
        "python_features": {
            "sqlite_fts5": _fts5_available(),
            "tinycss2": _module_available("tinycss2"),
            "playwright": _module_available("playwright"),
            "cssselect2": _module_available("cssselect2"),
        },
    }
    artifacts_root = root / "artifacts"
    artifacts_root.mkdir(parents=True, exist_ok=True)
    (artifacts_root / "install-manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


def doctor(root: Path) -> dict:
    artifacts_root = root / "artifacts"
    db_path = artifacts_root / "query-index.sqlite"
    manifest_path = artifacts_root / "install-manifest.json"
    checks = {
        "registry_present": (root / "registry" / "generated" / "registry.json").exists(),
        "query_index_present": db_path.exists(),
        "install_manifest_present": manifest_path.exists(),
        "sqlite_fts5": _fts5_available(),
        "tinycss2": _module_available("tinycss2"),
        "playwright": _module_available("playwright"),
        "cssselect2": _module_available("cssselect2"),
    }
    recommendations = []
    if not checks["playwright"]:
        recommendations.append("Install the runtime extra to enable browser/runtime proofs: `pip install .[runtime]`.")
    if not checks["cssselect2"]:
        recommendations.append("Install the selector extra to unlock deeper selector resolution: `pip install .[selector]`.")
    if not checks["query_index_present"] or not checks["install_manifest_present"]:
        recommendations.append("Run `python3 -m odoo_ui_intelligence install` after each full scan.")
    return {"checks": checks, "recommendations": recommendations}


def _module_available(name: str) -> bool:
    try:
        __import__(name)
        return True
    except Exception:
        return False


def _fts5_available() -> bool:
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("create virtual table docs using fts5(title, body)")
        return True
    except Exception:
        return False
    finally:
        conn.close()
