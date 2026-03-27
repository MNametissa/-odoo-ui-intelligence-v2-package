from __future__ import annotations

from collections import Counter, defaultdict

from ..ids import stable_id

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
    bucket_hits: dict[str, Counter] = defaultdict(Counter)

    for item in style_values:
        path = item.get("path", "").lower()
        value = item.get("value") or item.get("normalized_value") or item.get("raw")
        if not value:
            continue
        for bucket, markers in TOKEN_RULES.items():
            if any(marker in path for marker in markers):
                bucket_hits[bucket][str(value)] += 1

    candidate_tokens = []
    for bucket, counter in bucket_hits.items():
        for value, count in counter.most_common(12):
            token_name = f"{bucket}.{_classify_token_name(value)}"
            candidate_tokens.append(
                {
                    "id": stable_id("token_candidate", bucket, token_name, value),
                    "bucket": bucket,
                    "token": token_name,
                    "value": value,
                    "occurrence_count": count,
                }
            )

    if not candidate_tokens:
        fallback_counter = Counter()
        for item in color_values:
            value = item.get("value")
            if value:
                fallback_counter[str(value)] += item.get("count", 1)
        for value, count in fallback_counter.most_common(12):
            bucket = "surface"
            token_name = f"{bucket}.{_classify_token_name(value)}"
            candidate_tokens.append(
                {
                    "id": stable_id("token_candidate", bucket, token_name, value),
                    "bucket": bucket,
                    "token": token_name,
                    "value": value,
                    "occurrence_count": count,
                }
            )

    risky_hardcodes = [
        item for item in color_values
        if item.get("value", "").startswith("#") and item.get("count", 0) >= 10
    ][:25]

    return {
        "candidate_tokens": candidate_tokens,
        "risky_hardcodes": risky_hardcodes,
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
