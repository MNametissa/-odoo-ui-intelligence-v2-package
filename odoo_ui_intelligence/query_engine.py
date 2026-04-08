from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .embedded_index import search_query_index


def load_registry(root: Path) -> dict:
    registry_path = root / "registry" / "generated" / "registry.json"
    return json.loads(registry_path.read_text(encoding="utf-8"))


def _search_metrics(registry: dict, family: str | None = None, metric: str | None = None) -> list[dict]:
    items = registry.get("resolved_metrics", [])
    if family:
        items = [item for item in items if item.get("family") == family]
    if metric:
        items = [item for item in items if item.get("metric") == metric]
    return items


def _search_runtime_surface_profiles(registry: dict, family: str | None = None, profile: str | None = None) -> list[dict]:
    items = registry.get("runtime_surface_profiles", [])
    if family:
        items = [item for item in items if item.get("family") == family]
    if profile:
        items = [item for item in items if item.get("profile") == profile]
    return items


def _search_responsive_summaries(registry: dict, family: str | None = None, profile: str | None = None) -> list[dict]:
    items = registry.get("responsive_runtime_summaries", [])
    if family:
        items = [item for item in items if item.get("family") == family]
    if profile:
        items = [item for item in items if item.get("profile") == profile]
    return items


QUESTION_FAMILY_KEYWORDS = [
    ("control panel", "control_panel.default"),
    ("navbar", "navbar.desktop"),
    ("dialog", "dialog.modal"),
    ("modal", "dialog.modal"),
    ("command palette", "dialog.command_palette"),
    ("button", "button.base"),
    ("input", "input.base"),
    ("field", "input.base"),
    ("list", "list.row"),
    ("card", "card.form_sheet"),
    ("kanban", "card.kanban_record"),
    ("report", "report.layout"),
    ("print", "report.layout"),
]


def infer_family_from_question(question: str) -> str | None:
    lower = question.lower()
    for token, family in QUESTION_FAMILY_KEYWORDS:
        if token in lower:
            return family
    return None


def resolve_style(registry: dict, family: str | None = None, metric: str | None = None) -> dict:
    metrics = _search_metrics(registry, family=family, metric=metric)
    evidence_map = {item["id"]: [] for item in metrics}
    for entry in registry.get("metric_evidence", []):
        if entry.get("metric_id") in evidence_map:
            evidence_map[entry["metric_id"]].append(entry)
    proof_map = {item["id"]: [] for item in metrics}
    for entry in registry.get("runtime_proofs", []):
        if entry.get("metric_id") in proof_map:
            proof_map[entry["metric_id"]].append(entry)
    return {
        "metrics": [
            {
                **metric_item,
                "evidence": evidence_map.get(metric_item["id"], []),
                "runtime_proofs": proof_map.get(metric_item["id"], []),
            }
            for metric_item in metrics
        ]
    }


def what_breaks(registry: dict, surface_name: str) -> dict:
    surface = next((item for item in registry.get("change_surfaces", []) if item.get("name") == surface_name), None)
    related_traps = []
    if surface:
        surface_paths = set(surface.get("paths", []))
        for trap in registry.get("traps", []):
            if surface_paths.intersection(trap.get("paths", [])):
                related_traps.append(trap)
    return {"surface": surface, "traps": related_traps[:20]}


def search_uupm_references(registry: dict, query: str, limit: int = 20) -> dict:
    tokens = [token for token in query.lower().replace("/", " ").replace("-", " ").split() if len(token) > 2]
    hits = []
    for reference in registry.get("uupm_references", []):
        haystack = " ".join(
            [
                reference.get("path", ""),
                reference.get("title", ""),
                reference.get("summary", ""),
                " ".join(reference.get("keywords", [])),
            ]
        ).lower()
        score = sum(1 for token in tokens if token in haystack)
        if score:
            hits.append(reference)
    hits.sort(key=lambda item: sum(1 for token in tokens if token in " ".join([item.get("path", ""), item.get("title", ""), item.get("summary", "")]).lower()), reverse=True)
    return {"references": hits[:limit]}


def runtime_surface_summary(registry: dict, family: str, baseline_profile: str = "desktop") -> dict:
    profiles = _search_runtime_surface_profiles(registry, family=family)
    profiles_by_name = {}
    for item in profiles:
        profiles_by_name.setdefault(item.get("profile"), []).append(item)
    diffs = _search_responsive_summaries(registry, family=family)
    return {
        "family": family,
        "baseline_profile": baseline_profile,
        "profiles": sorted(profiles_by_name.keys()),
        "surfaces": profiles,
        "responsive_changes": diffs,
    }


def responsive_disappearance_report(registry: dict, target_profile: str = "phone_portrait") -> list[dict]:
    results = []
    seen = set()
    for item in registry.get("responsive_runtime_summaries", []):
        if item.get("profile") != target_profile or item.get("issue") != "presence_changed":
            continue
        if item.get("baseline_found") and not item.get("profile_found"):
            marker = (item.get("profile"), item.get("family"), item.get("selector"))
            if marker in seen:
                continue
            seen.add(marker)
            results.append(item)
    return results


def responsive_change_report(registry: dict, family: str | None = None, profile: str | None = None) -> dict:
    changes = _search_responsive_summaries(registry, family=family, profile=profile)
    by_profile = {}
    for item in changes:
        by_profile.setdefault(item.get("profile"), 0)
        by_profile[item.get("profile")] += 1
    return {
        "family": family,
        "profile": profile,
        "changes": changes,
        "counts_by_profile": by_profile,
    }


def responsive_change_ranking(registry: dict, profile: str | None = None) -> list[dict]:
    ranking: dict[str, int] = {}
    for item in registry.get("responsive_runtime_summaries", []):
        if profile and item.get("profile") != profile:
            continue
        family = item.get("family") or "unknown"
        ranking[family] = ranking.get(family, 0) + 1
    return [
        {"family": family, "change_count": count}
        for family, count in sorted(ranking.items(), key=lambda pair: pair[1], reverse=True)
    ]


def answer_query(registry: dict, question: str, index_root: Path | None = None) -> dict[str, Any]:
    lower = question.lower()
    fallback_matches = search_query_index(index_root or Path(__file__).resolve().parents[1], question, limit=8)
    family = infer_family_from_question(question)
    if "navbar" in lower and ("height" in lower or "hauteur" in lower):
        return {
            "question": question,
            "kind": "resolved_metric",
            "answer": resolve_style(registry, family="navbar.desktop", metric="height")["metrics"],
            "matches": fallback_matches,
        }
    if ("responsive" in lower or "breakpoint" in lower or "viewport" in lower) and family:
        return {
            "question": question,
            "kind": "responsive_runtime_summary",
            "answer": runtime_surface_summary(registry, family=family),
            "matches": fallback_matches,
        }
    if ("mobile" in lower or "responsive" in lower) and ("disappear" in lower or "collapse" in lower or "hide" in lower):
        return {
            "question": question,
            "kind": "responsive_disappearance",
            "answer": responsive_disappearance_report(registry),
            "matches": fallback_matches,
        }
    if ("report" in lower or "print" in lower) and ("responsive" in lower or "breakpoint" in lower or "mobile" in lower or "viewport" in lower):
        return {
            "question": question,
            "kind": "responsive_runtime_summary",
            "answer": runtime_surface_summary(registry, family="report.layout"),
            "matches": fallback_matches,
        }
    if ("which" in lower or "what" in lower or "quels" in lower or "quelles" in lower) and ("change most" in lower or "most responsive" in lower or "le plus" in lower or "plus de changements" in lower):
        profile = "phone_portrait" if "phone" in lower or "mobile" in lower else None
        return {
            "question": question,
            "kind": "responsive_change_ranking",
            "answer": responsive_change_ranking(registry, profile=profile)[:20],
            "matches": fallback_matches,
        }
    if "card" in lower and ("radius" in lower or "rayon" in lower):
        return {
            "question": question,
            "kind": "resolved_metric",
            "answer": [item for item in resolve_style(registry, family=None, metric=None)["metrics"] if item.get("family", "").startswith("card.")],
            "matches": fallback_matches,
        }
    if ("input" in lower or "field" in lower) and ("responsive" in lower or "breakpoint" in lower or "mobile" in lower or "viewport" in lower):
        return {
            "question": question,
            "kind": "responsive_runtime_summary",
            "answer": runtime_surface_summary(registry, family="input.base"),
            "matches": fallback_matches,
        }
    if family and ("runtime" in lower or "proof" in lower or "computed" in lower):
        return {
            "question": question,
            "kind": "runtime_surface_summary",
            "answer": runtime_surface_summary(registry, family=family),
            "matches": fallback_matches,
        }
    if "hardcoded" in lower or ("color" in lower and "hide" in lower):
        return {
            "question": question,
            "kind": "hardcodes",
            "answer": registry.get("foundations", {}).get("top_hex_colors", []),
            "matches": fallback_matches,
        }
    if "override" in lower:
        counts = {}
        for override in registry.get("overrides", []):
            module = override.get("module")
            counts[module] = counts.get(module, 0) + 1
        ranked = [{"module": key, "override_count": value} for key, value in sorted(counts.items(), key=lambda item: item[1], reverse=True)]
        return {"question": question, "kind": "override_ranking", "answer": ranked[:20], "matches": fallback_matches}
    if "navbar" in lower or "sidebar" in lower:
        return {
            "question": question,
            "kind": "change_surface",
            "answer": what_breaks(registry, "shell_navigation_sidebar"),
            "matches": fallback_matches,
        }
    if "uupm" in lower or "ui/ux pro max" in lower or "reference" in lower:
        return {
            "question": question,
            "kind": "uupm_reference",
            "answer": search_uupm_references(registry, question, limit=12)["references"],
            "matches": fallback_matches,
        }
    return {
        "question": question,
        "kind": "fts_fallback",
        "answer": fallback_matches,
    }
