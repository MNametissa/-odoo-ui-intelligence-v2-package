from __future__ import annotations

import json
from pathlib import Path
import re

from .ids import stable_id


SELECTOR_TO_FAMILY = {
    ".o_main_navbar": "navbar.desktop",
    ".o_navbar_apps_menu": "navbar.desktop",
    ".o_menu_brand": "navbar.desktop",
    ".o_control_panel": "control_panel.default",
    ".o_dropdown--menu": "dropdown.menu",
    ".o-dropdown--menu": "dropdown.menu",
    ".modal .modal-content": "dialog.modal",
    ".o_dialog .modal-content": "dialog.modal",
    ".o_dialog": "dialog.modal",
    ".o_command_palette": "dialog.command_palette",
    ".o_command_palette_search input": "dialog.command_palette",
    ".modal .btn": "button.base",
    ".o_dialog .btn": "button.base",
    ".btn": "button.base",
    ".btn-primary": "button.base",
    ".btn-secondary": "button.base",
    ".o_form_view .o_form_sheet": "card.form_sheet",
    ".o_form_view .o_form_sheet_bg > .o_form_sheet": "card.form_sheet",
    ".o_kanban_record": "card.kanban_record",
    ".o_kanban_renderer .o_kanban_record": "card.kanban_record",
    ".product-card": "card.pos_product",
    ".o_input": "input.base",
    "input.form-control": "input.base",
    ".form-control": "input.base",
    ".o_searchview input": "input.base",
    ".o_field_widget input": "input.base",
    ".o_list_renderer .o_data_row": "list.row",
    ".o_list_renderer td": "list.row",
    ".o_list_renderer th": "list.row",
    ".o_list_renderer .o_list_table": "list.row",
    ".o_report_layout": "report.layout",
    ".o_body_html": "report.layout",
    ".o_body_pdf": "report.layout",
    ".page": "report.page",
    ".article": "report.page",
}

FAMILY_RUNTIME_METRIC_MAP = {
    "navbar.desktop": {
        "height": "height",
        "entry_border_radius": "border-radius",
        "padding_top": "padding-top",
        "padding_bottom": "padding-bottom",
        "font_size_runtime_rule": "font-size",
        "background_runtime_rule": "background-color",
    },
    "control_panel.default": {
        "height": "height",
        "background_color": "background-color",
        "border_bottom": "border-bottom-width",
    },
    "dropdown.menu": {
        "font_size": "font-size",
        "radius": "border-radius",
        "margin_top": "margin-top",
        "margin_bottom": "margin-bottom",
    },
    "dialog.modal": {
        "radius": "border-radius",
        "footer_text_align": "text-align",
        "mobile_button_width": "width",
        "full_header_height": "height",
        "full_footer_box_shadow": "box-shadow",
    },
    "dialog.command_palette": {
        "radius": "border-radius",
        "width": "width",
        "box_shadow": "box-shadow",
        "search_font_size": "font-size",
    },
    "list.row": {
        "border_bottom_width": "border-bottom-width",
    },
    "button.base": {
        "padding": "padding-top",
        "font_size": "font-size",
        "border_radius": "border-radius",
        "disabled_border_color": "border-color",
        "focus_hover_box_shadow": "box-shadow",
        "focus_visible_box_shadow": "box-shadow",
    },
    "button.touch": {
        "padding": "padding-top",
        "font_size": "font-size",
    },
    "card.form_sheet": {
        "radius": "border-radius",
    },
    "card.kanban_record": {
        "radius": "border-radius",
        "image_radius": "border-top-left-radius",
    },
    "card.pos_product": {
        "image_top_radius": "border-top-left-radius",
        "image_height": "height",
    },
    "search_view.mobile": {
        "header_min_height": "min-height",
        "facet_border_radius": "border-radius",
        "filter_padding": "padding-top",
    },
    "input.base": {
        "border_bottom_width": "border-bottom-width",
        "padding_top": "padding-top",
        "padding_right": "padding-right",
        "padding_bottom": "padding-bottom",
        "padding_left": "padding-left",
        "background_color": "background-color",
        "font_size": "font-size",
        "border_radius": "border-radius",
    },
    "report.layout": {
        "padding_top": "padding-top",
        "padding_right": "padding-right",
        "padding_bottom": "padding-bottom",
        "padding_left": "padding-left",
        "font_family": "font-family",
        "line_height": "line-height",
        "color": "color",
    },
    "report.page": {
        "padding_top": "padding-top",
        "padding_right": "padding-right",
        "padding_bottom": "padding-bottom",
        "padding_left": "padding-left",
        "font_size": "font-size",
    },
}


def _relative_path(path: Path, root: Path) -> str:
    try:
        return str(path.resolve().relative_to(root.resolve()))
    except ValueError:
        return str(path.resolve())


def _camel_to_kebab(name: str) -> str:
    return re.sub(r"(?<!^)([A-Z])", r"-\1", name).lower()


def _normalize_styles(styles: dict) -> dict:
    normalized = {}
    for key, value in (styles or {}).items():
        normalized[_camel_to_kebab(key)] = value
    return normalized


def _infer_family(selector: str) -> str | None:
    if selector in SELECTOR_TO_FAMILY:
        return SELECTOR_TO_FAMILY[selector]
    for known_selector, family in SELECTOR_TO_FAMILY.items():
        if selector.startswith(known_selector) or known_selector in selector:
            return family
    return None


def _normalize_single_payload(payload: dict, artifact_path: str, artifact_kind: str, profile_name: str = "single") -> list[dict]:
    viewport = payload.get("viewport") or {}
    normalized = []
    raw_selectors = payload.get("selectors")
    if isinstance(raw_selectors, dict):
        selector_items = raw_selectors.values()
    elif isinstance(raw_selectors, list):
        selector_items = raw_selectors
    elif isinstance(payload.get("results"), list):
        selector_items = payload.get("results", [])
    else:
        selector_items = []
    for item in selector_items:
        if not isinstance(item, dict):
            continue
        selector = item.get("selector")
        if not selector:
            continue
        normalized.append(
            {
                "id": stable_id("runtime_surface_profile", artifact_path, profile_name, selector),
                "artifact_path": artifact_path,
                "artifact_kind": artifact_kind,
                "profile": profile_name,
                "viewport": viewport,
                "is_mobile": payload.get("is_mobile"),
                "has_touch": payload.get("has_touch"),
                "final_url": payload.get("final_url"),
                "selector": selector,
                "family": _infer_family(selector),
                "found": item.get("found", True),
                "styles": _normalize_styles(item.get("styles", {})),
                "apps_menu_opened_by": payload.get("apps_menu_opened_by"),
                "surface_sets": payload.get("surface_sets", []),
                "path_hint": payload.get("path_hint"),
                "wait_for_selector": payload.get("wait_for_selector"),
            }
        )
    return normalized


def load_runtime_artifacts(root: Path) -> dict:
    runtime_root = root / "artifacts" / "runtime"
    surface_profiles: list[dict] = []
    responsive_summaries: list[dict] = []
    if not runtime_root.exists():
        return {
            "runtime_surface_profiles": surface_profiles,
            "responsive_runtime_summaries": responsive_summaries,
        }

    ignored_runtime_paths: set[Path] = set()
    for matrix_path in sorted(runtime_root.rglob("responsive-matrix.json")):
        payload = json.loads(matrix_path.read_text(encoding="utf-8"))
        artifact_path = _relative_path(matrix_path, root)
        for profile_payload in payload.get("profiles", []):
            profile_name = profile_payload.get("profile", "unknown")
            profile_runtime_path = matrix_path.parent / profile_name / "runtime-proof.json"
            ignored_runtime_paths.add(profile_runtime_path.resolve())
            surface_profiles.extend(
                _normalize_single_payload(profile_payload, artifact_path, artifact_kind="responsive_matrix", profile_name=profile_name)
            )
        summary = payload.get("summary", {})
        baseline_profile = summary.get("baseline_profile")
        for profile_diff in summary.get("diffs", []):
            profile_name = profile_diff.get("profile", "unknown")
            for change in profile_diff.get("changes", []):
                selector = change.get("selector")
                marker = change.get("property") or change.get("issue") or "change"
                responsive_summaries.append(
                    {
                        "id": stable_id("responsive_runtime_summary", artifact_path, profile_name, selector or "unknown", marker),
                        "artifact_path": artifact_path,
                        "baseline_profile": baseline_profile,
                        "profile": profile_name,
                        "selector": selector,
                        "family": _infer_family(selector or ""),
                        "property": change.get("property"),
                        "issue": change.get("issue"),
                        "baseline": change.get("baseline"),
                        "observed": change.get("profile"),
                        "baseline_found": change.get("baseline_found"),
                        "profile_found": change.get("profile_found"),
                    }
                )

    for runtime_path in sorted(runtime_root.rglob("runtime-proof.json")):
        if runtime_path.resolve() in ignored_runtime_paths:
            continue
        payload = json.loads(runtime_path.read_text(encoding="utf-8"))
        artifact_path = _relative_path(runtime_path, root)
        surface_profiles.extend(_normalize_single_payload(payload, artifact_path, artifact_kind="single_runtime"))

    return {
        "runtime_surface_profiles": surface_profiles,
        "responsive_runtime_summaries": responsive_summaries,
    }


def _build_observation_map(surface_profiles: list[dict]) -> dict[tuple[str, str], list[dict]]:
    observation_map: dict[tuple[str, str], list[dict]] = {}
    for entry in surface_profiles:
        family = entry.get("family")
        if not family or not entry.get("found"):
            continue
        metric_map = FAMILY_RUNTIME_METRIC_MAP.get(family, {})
        if not metric_map:
            continue
        styles = entry.get("styles", {})
        for metric_name, style_prop in metric_map.items():
            observed_value = styles.get(style_prop)
            if observed_value in (None, ""):
                continue
            observation = {
                "family": family,
                "metric": metric_name,
                "observed_value": observed_value,
                "selector": entry.get("selector"),
                "profile": entry.get("profile", "single"),
                "viewport": entry.get("viewport", {}),
                "artifact_path": entry.get("artifact_path"),
                "style_property": style_prop,
                "is_mobile": entry.get("is_mobile"),
                "has_touch": entry.get("has_touch"),
                "final_url": entry.get("final_url"),
            }
            observation_map.setdefault((family, metric_name), []).append(observation)
    return observation_map


def integrate_runtime_artifacts(root: Path, resolved_metrics: list[dict], metric_evidence: list[dict]) -> dict:
    artifacts = load_runtime_artifacts(root)
    observation_map = _build_observation_map(artifacts["runtime_surface_profiles"])
    runtime_proofs: list[dict] = []
    runtime_metric_evidence: list[dict] = []
    augmented_metrics: list[dict] = []

    for metric in resolved_metrics:
        key = (metric.get("family"), metric.get("metric"))
        observations = observation_map.get(key, [])
        metric_confidence = "source_plus_runtime" if observations else metric.get("confidence", "source_only")
        augmented_metric = {**metric, "confidence": metric_confidence}
        if observations:
            augmented_metric["runtime_profiles_available"] = [item["profile"] for item in observations]
            augmented_metric["runtime_observed_values"] = [
                {"profile": item["profile"], "value": item["observed_value"], "selector": item["selector"]}
                for item in observations[:12]
            ]
        augmented_metrics.append(augmented_metric)
        runtime_proofs.append(
            {
                "id": stable_id("runtime_proof", metric["id"], "source"),
                "metric_id": metric["id"],
                "status": "source_plus_runtime" if observations else "source_only",
                "confidence": metric_confidence,
                "selector": observations[0]["selector"] if observations else None,
                "breakpoint": metric.get("breakpoint", "base"),
                "profile": observations[0]["profile"] if observations else None,
                "viewport": observations[0]["viewport"] if observations else None,
                "observed_value": observations[0]["observed_value"] if observations else None,
                "artifact_path": observations[0]["artifact_path"] if observations else None,
                "notes": (
                    "Runtime/browser validation captured for this metric."
                    if observations
                    else "Runtime/browser validation has not yet been executed for this metric in the current scan."
                ),
            }
        )
        for observation in observations[1:]:
            runtime_proofs.append(
                {
                    "id": stable_id("runtime_proof", metric["id"], observation["profile"], observation["selector"]),
                    "metric_id": metric["id"],
                    "status": "source_plus_runtime",
                    "confidence": "source_plus_runtime",
                    "selector": observation["selector"],
                    "breakpoint": observation["profile"],
                    "profile": observation["profile"],
                    "viewport": observation["viewport"],
                    "observed_value": observation["observed_value"],
                    "artifact_path": observation["artifact_path"],
                    "notes": f"Responsive runtime observation from {observation['profile']}.",
                }
            )
        for observation in observations:
            runtime_metric_evidence.append(
                {
                    "id": stable_id("metric_evidence", metric["id"], observation["artifact_path"], observation["profile"]),
                    "metric_id": metric["id"],
                    "path": observation["artifact_path"],
                    "line_hits": [],
                    "evidence_type": "runtime",
                    "selector": observation["selector"],
                    "profile": observation["profile"],
                    "viewport": observation["viewport"],
                    "observed_value": observation["observed_value"],
                    "style_property": observation["style_property"],
                    "final_url": observation["final_url"],
                }
            )

    return {
        "resolved_metrics": augmented_metrics,
        "metric_evidence": [*metric_evidence, *runtime_metric_evidence],
        "runtime_proofs": runtime_proofs,
        "runtime_surface_profiles": artifacts["runtime_surface_profiles"],
        "responsive_runtime_summaries": artifacts["responsive_runtime_summaries"],
    }


def build_runtime_proofs(resolved_metrics: list[dict]) -> list[dict]:
    proofs = []
    for metric in resolved_metrics:
        proofs.append(
            {
                "id": stable_id("runtime_proof", metric["id"], "source"),
                "metric_id": metric["id"],
                "status": "source_only",
                "confidence": metric["confidence"],
                "selector": None,
                "breakpoint": metric.get("breakpoint", "base"),
                "profile": None,
                "viewport": None,
                "observed_value": None,
                "artifact_path": None,
                "notes": "Runtime/browser validation has not yet been executed for this metric in the current scan.",
            }
        )
    return proofs
