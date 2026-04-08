from __future__ import annotations

from collections import Counter, defaultdict

from ..ids import stable_id
from ..utils import scope_from_path

TOKEN_RULES = {
    "shell": ["navbar", "webclient", "control_panel", "breadcrumb"],
    "surface": ["card", "sheet", "panel", "dialog", "modal"],
    "feedback": ["alert", "warning", "success", "error", "info", "badge"],
    "control": ["btn", "button", "input", "field", "search", "pager"],
    "report": ["report", "print", "pdf", "external_layout"],
}


def build_token_bridge(registry: dict) -> dict:
    style_values = registry.get("style_values", [])
    color_values = registry.get("color_values", [])
    resolved_metrics = registry.get("resolved_metrics", [])
    bucket_hits: dict[str, Counter] = defaultdict(Counter)
    token_paths: dict[tuple[str, str], set[str]] = defaultdict(set)

    for item in style_values:
        if item.get("kind") not in {"scss_var", "css_var"}:
            continue
        value = item.get("raw_value")
        paths = item.get("paths", [])
        if not value or not paths or not _is_tokenizable_variable(value):
            continue
        bucket = _bucket_from_paths(paths, value)
        bucket_hits[bucket][str(value)] += item.get("occurrence_count", 1)
        token_paths[(bucket, str(value))].update(paths)

    candidate_tokens = []
    for bucket, counter in bucket_hits.items():
        for value, count in counter.most_common(12):
            token_name = _token_name(bucket, value)
            candidate_tokens.append(
                {
                    "id": stable_id("token_candidate", bucket, token_name, value),
                    "bucket": bucket,
                    "token": token_name,
                    "legacy_ref": value,
                    "value": value,
                    "occurrence_count": count,
                    "evidence_kind": "legacy_variable",
                    "source_paths": sorted(token_paths[(bucket, value)])[:20],
                }
            )

    resolved_metric_bridges = []
    for item in resolved_metrics:
        bucket = _bucket_from_family(item.get("family", ""))
        token_name = f"{bucket}.{item.get('family', 'surface').replace('.', '_')}.{item.get('metric', 'value')}"
        resolved_metric_bridges.append(
            {
                "id": stable_id("token_metric_bridge", item.get("family"), item.get("metric"), item.get("source_path")),
                "bucket": bucket,
                "token": token_name,
                "family": item.get("family"),
                "metric": item.get("metric"),
                "value": item.get("value"),
                "source_path": item.get("source_path"),
            }
        )

    for item in color_values:
        value = item.get("value")
        count = item.get("occurrence_count", 0)
        if not value or count < 10:
            continue
        bucket = _bucket_from_paths(item.get("paths", []), value)
        token_name = _token_name(bucket, value)
        candidate_tokens.append(
            {
                "id": stable_id("token_candidate", bucket, token_name, value),
                "bucket": bucket,
                "token": token_name,
                "legacy_ref": value,
                "value": value,
                "occurrence_count": count,
                "evidence_kind": "hardcoded_literal",
                "source_paths": item.get("paths", [])[:20],
            }
        )

    if not candidate_tokens:
        fallback_counter = Counter()
        for item in color_values:
            value = item.get("value")
            if value:
                fallback_counter[str(value)] += item.get("occurrence_count", 1)
        for value, count in fallback_counter.most_common(12):
            bucket = "surface"
            token_name = _token_name(bucket, value)
            candidate_tokens.append(
                {
                    "id": stable_id("token_candidate", bucket, token_name, value),
                    "bucket": bucket,
                    "token": token_name,
                    "legacy_ref": value,
                    "value": value,
                    "occurrence_count": count,
                    "evidence_kind": "fallback_literal",
                    "source_paths": [],
                }
            )

    risky_hardcodes = [
        item for item in color_values
        if item.get("value", "").startswith("#") and item.get("occurrence_count", 0) >= 10
    ][:25]

    return {
        "candidate_tokens": candidate_tokens,
        "resolved_metric_bridges": resolved_metric_bridges[:40],
        "risky_hardcodes": risky_hardcodes,
        "scope_summary": _scope_summary(candidate_tokens),
        "notes": [
            "Adopt semantic tokens before scenario-specific restyling. Shell, surface, feedback, control, and report buckets should remain independent.",
            "Treat report and print surfaces as separate token consumers to avoid false success during backend-only recolors.",
        ],
    }


def _classify_token_name(value: str) -> str:
    lower = value.lower()
    if "radius" in lower or lower.endswith("px") and any(v in lower for v in ["4px", "6px", "8px", "12px"]):
        return "shape"
    if lower.startswith("#") or lower.startswith("rgba") or lower.startswith("rgb") or "$o-" in lower or "var(" in lower:
        return "color"
    if "shadow" in lower:
        return "shadow"
    if any(unit in lower for unit in ["rem", "px", "em", "%", "vh", "vw"]):
        return "spacing"
    return "misc"


def _bucket_from_paths(paths: list[str], value: str) -> str:
    combined = " ".join(paths).lower() + " " + value.lower()
    for bucket, markers in TOKEN_RULES.items():
        if any(marker in combined for marker in markers):
            return bucket
    if any(scope_from_path(path) == "report" for path in paths):
        return "report"
    return "surface"


def _bucket_from_family(family: str) -> str:
    lower = family.lower()
    if any(marker in lower for marker in ("navbar", "control_panel", "breadcrumb", "webclient")):
        return "shell"
    if any(marker in lower for marker in ("report", "print")):
        return "report"
    if any(marker in lower for marker in ("button", "input", "search")):
        return "control"
    if any(marker in lower for marker in ("alert", "warning", "success", "error", "badge")):
        return "feedback"
    return "surface"


def _normalize_ref(value: str) -> str:
    raw = value.strip().lstrip("$-").replace("--", "").replace("$", "")
    cleaned = []
    for char in raw.lower():
        cleaned.append(char if char.isalnum() else "_")
    collapsed = "".join(cleaned).strip("_")
    while "__" in collapsed:
        collapsed = collapsed.replace("__", "_")
    return collapsed or _classify_token_name(value)


def _token_name(bucket: str, value: str) -> str:
    return f"{bucket}.{_normalize_ref(value)}"


def _scope_summary(candidate_tokens: list[dict]) -> list[dict]:
    counter = Counter()
    for item in candidate_tokens:
        for path in item.get("source_paths", []):
            counter[scope_from_path(path)] += 1
    return [{"scope": scope, "token_count": count} for scope, count in counter.most_common()]


def _is_tokenizable_variable(value: str) -> bool:
    if value.startswith("--"):
        return True
    if value.startswith("$o-"):
        return True
    if value.startswith("$") and "-" in value:
        return True
    return False
