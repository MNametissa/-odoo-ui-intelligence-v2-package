from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from odoo_ui_intelligence.sandbox import (
    build_sandbox_config,
    extract_zip_tree,
    sync_addon_into_sandbox,
    write_sandbox_config,
    write_sandbox_metadata,
)


DEFAULT_MODULE_NAME = "odoo_ui_shell_proof"


def _root() -> Path:
    return ROOT


def _default_zip() -> Path:
    return _root() / "odoo-19.0.zip"


def _default_addon_source() -> Path:
    return _root() / "sandbox_addons" / DEFAULT_MODULE_NAME


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare a clean Odoo shell-proof sandbox.")
    parser.add_argument("--zip", default=str(_default_zip()), help="Path to the clean Odoo ZIP archive.")
    parser.add_argument("--sandbox-root", required=True, help="Extraction target for the clean sandbox.")
    parser.add_argument("--database", required=True, help="Disposable test database name.")
    parser.add_argument("--http-port", type=int, default=8173, help="HTTP port for the sandboxed Odoo instance.")
    parser.add_argument("--addon-source", default=str(_default_addon_source()), help="Repo-local addon source to sync into sandbox/addons.")
    parser.add_argument("--artifact-dir", default=str(_root() / "artifacts" / "runtime" / "shell_proof"), help="Artifact directory for generated sandbox config and metadata.")
    return parser


def main() -> int:
    args = _parser().parse_args()
    zip_path = Path(args.zip)
    sandbox_root = Path(args.sandbox_root)
    addon_source = Path(args.addon_source)
    artifact_dir = Path(args.artifact_dir)

    extraction = extract_zip_tree(zip_path, sandbox_root)
    addon_sync = sync_addon_into_sandbox(addon_source, sandbox_root)
    config_text = build_sandbox_config(
        sandbox_root=sandbox_root,
        database=args.database,
        http_port=args.http_port,
        data_dir=artifact_dir / "data_dir",
    )
    config_path = write_sandbox_config(artifact_dir / "odoo-shell-proof.conf", config_text)
    metadata = {
        "prepared_at": datetime.now(timezone.utc).isoformat(),
        "zip_path": str(zip_path.resolve()),
        "sandbox_root": str(sandbox_root.resolve()),
        "database": args.database,
        "http_port": args.http_port,
        "addon_source": str(addon_source.resolve()),
        "addon_destination": addon_sync["addon_destination"],
        "config_path": str(config_path),
        "module_name": addon_source.name,
        "reference_note": "Sandbox core comes from the clean ZIP; shell transformation is applied via a disposable addon copy inside sandbox/addons.",
        "extraction": extraction,
    }
    metadata_path = write_sandbox_metadata(artifact_dir / "sandbox.json", metadata)
    print(json.dumps({"config_path": str(config_path), "metadata_path": str(metadata_path), "sandbox_root": str(sandbox_root.resolve())}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
