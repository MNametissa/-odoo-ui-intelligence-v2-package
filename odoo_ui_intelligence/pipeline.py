from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import json
import re
import subprocess

from .analyzers import (
    application_mapper,
    change_surface_mapper,
    comparative,
    component_family_mapper,
    component_mapper,
    coverage_mapper,
    js_owl_mapper,
    override_tracker,
    pattern_mapper,
    report_surface_mapper,
    resolved_metrics,
    source_cartographer,
    state_variant_analyzer,
    style_auditor,
    template_mapper,
    trap_analyzer,
    uupm_reference_indexer,
    view_mapper,
    xml_pattern_mapper,
)
from .report_writer import write_docs
from .install import install_embedded_runtime
from .runtime_proof import build_runtime_proofs, integrate_runtime_artifacts
from .schema import ENTITY_KEYS, write_schema_files
from .utils import write_json, read_text
from .v2 import build_v2_artifacts


def _seed_taxonomy(root: Path) -> None:
    seed_root = root / "registry" / "seed"
    write_json(
        seed_root / "taxonomy_seed.json",
        {
            "change_surfaces": [
                "global_recolor",
                "theme_switcher",
                "shell_navigation_sidebar",
                "spacing_normalization",
                "border_radius_cleanup",
                "hover_focus_state_cleanup",
                "cross_app_harmonization",
                "report_print_restyling",
            ],
            "core_layers": ["manifest", "view_xml", "template_xml", "javascript", "style", "controller_py"],
            "query_examples": [
                "what is the desktop navbar height",
                "what are the active card radii",
                "where are the hardcoded Odoo colors",
                "what breaks if I replace the navbar with a sidebar",
            ],
        },
    )


def _coverage(registry: dict) -> dict:
    return {
        "modules_scanned": len(registry["modules"]),
        "files_scanned": len(registry["files"]),
        "view_files_scanned": sum(1 for item in registry["files"] if item["layer"] == "view_xml"),
        "views_mapped": len(registry["views"]),
        "view_links_mapped": len(registry["view_inheritance_links"]),
        "templates_mapped": len(registry["templates"]),
        "report_surfaces_mapped": len(registry["report_surfaces"]),
        "js_entities_mapped": len(registry["js_entities"]),
        "owl_components_mapped": len(registry["owl_components"]),
        "components_mapped": len(registry["components"]),
        "component_families_mapped": len(registry["component_families"]),
        "patterns_mapped": len(registry["patterns"]),
        "assets_mapped": len(registry["assets"]),
        "overrides_mapped": len(registry["overrides"]),
        "style_values_mapped": len(registry["style_values"]),
        "resolved_metrics_mapped": len(registry["resolved_metrics"]),
        "runtime_proofs_mapped": len(registry["runtime_proofs"]),
        "runtime_surface_profiles_mapped": len(registry["runtime_surface_profiles"]),
        "responsive_runtime_summaries_mapped": len(registry["responsive_runtime_summaries"]),
        "uupm_references_indexed": len(registry["uupm_references"]),
        "traps_mapped": len(registry["traps"]),
        "change_surfaces_mapped": len(registry["change_surfaces"]),
    }


def _dedupe_entities(registry: dict) -> dict:
    for key in ENTITY_KEYS:
        if key == "foundations":
            continue
        value = registry.get(key)
        if not isinstance(value, list):
            continue
        seen = set()
        deduped = []
        for item in value:
            entity_id = item.get("id") if isinstance(item, dict) else None
            marker = entity_id or repr(item)
            if marker in seen:
                continue
            seen.add(marker)
            deduped.append(item)
        registry[key] = deduped
    return registry


def _write_registry(root: Path, registry: dict) -> None:
    generated_root = root / "registry" / "generated"
    write_json(generated_root / "registry.json", registry)
    for key, value in registry.items():
        if key == "meta":
            continue
        write_json(generated_root / f"{key}.json", value)
    write_json(
        generated_root / "summary.json",
        {
            "meta": registry["meta"],
            "coverage": registry["meta"]["coverage"],
            "coverage_detail": registry["meta"].get("coverage_detail", {}),
        },
    )
    write_json(root / "artifacts" / "execution-summary.json", registry["meta"])
    write_json(root / "artifacts" / "source-roots.json", registry["meta"].get("source_reference", {}))


def _git_commit(path: Path | None) -> str | None:
    if not path or not path.exists():
        return None
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return None
    return result.stdout.strip() or None


def _detect_odoo_series(source_root: Path) -> str | None:
    release_path = source_root / "odoo" / "release.py"
    if not release_path.exists():
        return None
    match = re.search(r"version_info\s*=\s*\((\d+),\s*(\d+),", read_text(release_path))
    if not match:
        return None
    return f"{match.group(1)}.{match.group(2)}"


def write_registry_outputs(root: Path, registry: dict) -> dict:
    registry = _dedupe_entities(registry)
    registry["meta"]["coverage"] = _coverage(registry)
    write_schema_files(root)
    _seed_taxonomy(root)
    _write_registry(root, registry)
    build_v2_artifacts(root, registry)
    install_embedded_runtime(root)
    return registry


def _load_optional_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(read_text(path))


def sync_runtime_registry(root: Path) -> dict:
    registry_path = root / "registry" / "generated" / "registry.json"
    if not registry_path.exists():
        raise FileNotFoundError("registry_not_found")
    registry = json.loads(read_text(registry_path))
    runtime_data = integrate_runtime_artifacts(root, registry["resolved_metrics"], registry["metric_evidence"])
    registry["resolved_metrics"] = runtime_data["resolved_metrics"]
    registry["metric_evidence"] = runtime_data["metric_evidence"]
    registry["runtime_proofs"] = runtime_data["runtime_proofs"]
    registry["runtime_surface_profiles"] = runtime_data["runtime_surface_profiles"]
    registry["responsive_runtime_summaries"] = runtime_data["responsive_runtime_summaries"]
    registry = write_registry_outputs(root, registry)
    comparative_summary = _load_optional_json(root / "artifacts" / "comparative-summary.json")
    testing_summary = _load_optional_json(root / "artifacts" / "testing-summary.json")
    if comparative_summary:
        write_docs(root, registry, comparative_summary, testing_summary=testing_summary)
    return registry


def run_scan(
    source_root: Path,
    output_root: Path,
    comparative_root: Path | None = None,
    module_filter: str | None = None,
    testing_summary: dict | None = None,
) -> dict:
    cartography = source_cartographer.analyze(source_root)
    coverage_data = coverage_mapper.analyze(source_root, cartography["modules"], cartography["files"])
    applications = application_mapper.analyze(cartography["modules"])
    view_data = view_mapper.analyze(source_root, cartography["files"])
    xml_patterns = xml_pattern_mapper.analyze(source_root, cartography["files"])
    template_data = template_mapper.analyze(source_root, cartography["files"])
    report_surface_data = report_surface_mapper.analyze(source_root, cartography["files"])
    js_data = js_owl_mapper.analyze(source_root, cartography["files"])
    style_data = style_auditor.analyze(source_root, cartography["files"])
    resolved_metric_data = resolved_metrics.analyze(source_root)
    state_data = state_variant_analyzer.analyze(source_root, cartography["files"])
    component_data = component_mapper.analyze(source_root, cartography["files"])
    component_family_data = component_family_mapper.analyze(cartography["files"], component_data["components"], report_surface_data["report_surfaces"])
    pattern_data = pattern_mapper.analyze(component_data["components"], xml_patterns["xml_patterns"], view_data["views"])
    override_data = override_tracker.analyze(
        source_root,
        cartography["files"],
        view_data["view_inheritance_links"],
        js_data["js_entities"],
        template_data["templates"],
    )
    change_surface_data = change_surface_mapper.analyze(
        cartography["files"],
        style_data["style_values"],
        component_data["components"],
        pattern_data["patterns"],
        override_data["overrides"],
        state_data["component_states"],
        report_surface_data["report_surfaces"],
    )
    trap_data = trap_analyzer.analyze(
        style_data["style_values"],
        override_data["overrides"],
        change_surface_data["change_surfaces"],
        state_data["component_states"],
        style_data["selectors"],
        applications["modules"],
        report_surface_data["report_surfaces"],
    )
    comparative_data = comparative.analyze(comparative_root)
    uupm_reference_data = uupm_reference_indexer.analyze(comparative_root)
    runtime_data = integrate_runtime_artifacts(output_root, resolved_metric_data["resolved_metrics"], resolved_metric_data["metric_evidence"])
    runtime_proofs = runtime_data["runtime_proofs"] or build_runtime_proofs(resolved_metric_data["resolved_metrics"])
    registry = {
        "meta": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source_root": str(source_root),
            "comparative_root": str(comparative_root) if comparative_root else None,
            "source_reference": {
                "odoo_root": str(source_root),
                "odoo_series": _detect_odoo_series(source_root),
                "odoo_git_commit": _git_commit(source_root),
                "comparative_root": str(comparative_root) if comparative_root else None,
                "comparative_git_commit": _git_commit(comparative_root) if comparative_root else None,
            },
            "module_filter": module_filter,
            "layer_counts": cartography["summary"]["layer_counts"],
            "coverage_detail": coverage_data["coverage"],
            "uupm_summary": uupm_reference_data["uupm_summary"],
        },
        "applications": applications["applications"],
        "modules": applications["modules"],
        "files": cartography["files"],
        "views": view_data["views"],
        "view_inheritance_links": view_data["view_inheritance_links"],
        "xml_patterns": xml_patterns["xml_patterns"],
        "templates": template_data["templates"],
        "report_surfaces": report_surface_data["report_surfaces"],
        "js_entities": js_data["js_entities"],
        "owl_components": js_data["owl_components"],
        "foundations": style_data["foundations"],
        "style_values": style_data["style_values"],
        "color_values": style_data["color_values"],
        "components": component_data["components"],
        "component_families": component_family_data["component_families"],
        "component_variants": state_data["component_variants"],
        "component_states": state_data["component_states"],
        "patterns": pattern_data["patterns"],
        "assets": override_data["assets"],
        "selectors": style_data["selectors"],
        "classes": style_data["classes"],
        "overrides": override_data["overrides"],
        "change_surfaces": change_surface_data["change_surfaces"],
        "traps": trap_data["traps"],
        "duplication_groups": style_data["duplication_groups"],
        "findings": trap_data["findings"],
        "reports": comparative_data["reports"],
        "resolved_metrics": runtime_data["resolved_metrics"],
        "metric_evidence": runtime_data["metric_evidence"],
        "style_resolution_chains": resolved_metric_data["style_resolution_chains"],
        "breakpoint_profiles": resolved_metric_data["breakpoint_profiles"],
        "runtime_proofs": runtime_proofs,
        "runtime_surface_profiles": runtime_data["runtime_surface_profiles"],
        "responsive_runtime_summaries": runtime_data["responsive_runtime_summaries"],
        "coverage_reports": coverage_data["coverage_reports"],
        "uupm_references": uupm_reference_data["uupm_references"],
        "relationships": template_data["relationships"] + js_data["relationships"],
    }
    registry = write_registry_outputs(output_root, registry)
    write_json(output_root / "artifacts" / "comparative-summary.json", comparative_data["comparative_summary"])
    write_json(output_root / "artifacts" / "uupm-summary.json", uupm_reference_data["uupm_summary"])
    if testing_summary:
        write_json(output_root / "artifacts" / "testing-summary.json", testing_summary)
    write_docs(output_root, registry, comparative_data["comparative_summary"], testing_summary=testing_summary)
    return registry
