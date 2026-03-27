from pathlib import Path
import json
import sys

from odoo_ui_intelligence.query_engine import load_registry
from odoo_ui_intelligence.v2 import build_v2_artifacts, plan_change, find_residue, verify_state_parity


def main(argv: list[str]) -> int:
    request = " ".join(argv[1:]).strip()
    if not request:
        print("usage: python scripts/scenario_preflight.py <transformation request>", file=sys.stderr)
        return 1
    root = Path(__file__).resolve().parents[1]
    registry = load_registry(root)
    artifacts = build_v2_artifacts(root, registry)
    payload = {
        "plan": plan_change(registry, artifacts["source_graph"], artifacts["semantic_anatomy"], request),
        "residue": find_residue(registry, request),
        "state_parity_shell": verify_state_parity(registry, scope="shell"),
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
