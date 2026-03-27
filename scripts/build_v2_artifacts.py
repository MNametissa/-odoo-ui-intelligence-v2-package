from pathlib import Path
import json

from odoo_ui_intelligence.query_engine import load_registry
from odoo_ui_intelligence.v2 import build_v2_artifacts


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    registry = load_registry(root)
    payload = build_v2_artifacts(root, registry)
    print(json.dumps({
        "artifact_keys": sorted(payload.keys()),
        "summary_path": str(root / "artifacts" / "v2" / "summary.json"),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
