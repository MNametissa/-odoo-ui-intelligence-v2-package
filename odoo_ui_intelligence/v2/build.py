from __future__ import annotations

import json
from pathlib import Path

from ..utils import write_json
from .source_graph import build_source_graph
from .semantic_anatomy import build_semantic_anatomy
from .token_bridge import build_token_bridge
from .state_parity import verify_state_parity


V2_ARTIFACTS = {
    "source_graph": "source_graph.json",
    "semantic_anatomy": "semantic_anatomy.json",
    "token_bridge": "token_bridge.json",
    "state_parity": "state_parity.json",
}


def build_v2_artifacts(root: Path, registry: dict) -> dict:
    target = root / "artifacts" / "v2"
    target.mkdir(parents=True, exist_ok=True)
    source_graph = build_source_graph(registry)
    semantic_anatomy = build_semantic_anatomy(registry)
    token_bridge = build_token_bridge(registry)
    state_parity = verify_state_parity(registry)
    artifacts = {
        "source_graph": source_graph,
        "semantic_anatomy": semantic_anatomy,
        "token_bridge": token_bridge,
        "state_parity": state_parity,
    }
    for key, filename in V2_ARTIFACTS.items():
        write_json(target / filename, artifacts[key])
    write_json(
        target / "summary.json",
        {
            "source_graph": source_graph["summary"],
            "semantic_anatomy": semantic_anatomy["coverage"],
            "token_bridge": {
                "candidate_token_count": len(token_bridge["candidate_tokens"]),
                "risky_hardcode_count": len(token_bridge["risky_hardcodes"]),
            },
            "state_parity": state_parity["summary"],
        },
    )
    return artifacts


def load_v2_artifacts(root: Path) -> dict:
    target = root / "artifacts" / "v2"
    payload = {}
    for key, filename in V2_ARTIFACTS.items():
        path = target / filename
        if path.exists():
            payload[key] = json.loads(path.read_text(encoding="utf-8"))
    summary = target / "summary.json"
    if summary.exists():
        payload["summary"] = json.loads(summary.read_text(encoding="utf-8"))
    return payload
