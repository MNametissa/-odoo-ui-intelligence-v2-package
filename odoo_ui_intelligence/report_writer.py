from __future__ import annotations

from pathlib import Path

from .schema import ENTITY_KEYS
from .utils import write_text


ANALYZER_DOCS = {
    "source_cartographer": "Maps modules, manifests, layers, and UI-relevant files from the real Odoo source tree, including `addons/` and `odoo/addons/`.",
    "application_mapper": "Groups modules into application domains and identifies shared-vs-app-specific UI responsibility.",
    "view_mapper": "Extracts `ir.ui.view` structures, view types, flags, and inheritance links.",
    "xml_pattern_mapper": "Clusters recurring XML wrappers and structural motifs that influence future UI refactors.",
    "template_mapper": "Maps QWeb and static XML templates, inheritance, and call relationships.",
    "js_owl_mapper": "Detects OWL components, JS entities, registries, services, and patch hotspots.",
    "component_mapper": "Maps real and pseudo-components across XML, JS, and styles.",
    "component_family_mapper": "Normalizes Odoo-specific families such as navbar, form sheet, kanban card, POS product card, and report layout block.",
    "pattern_mapper": "Builds higher-order UI patterns across components, XML structures, and view behavior.",
    "report_surface_mapper": "Maps report templates, print asset bundles, inline preview styles, and PDF-facing report stylesheets.",
    "style_auditor": "Extracts tokens, literals, selectors, duplicates, and hardcoded visual constants.",
    "resolved_metrics": "Resolves exact or token-backed values for critical UI metrics like navbar height and card radii.",
    "override_tracker": "Tracks asset extensions, view inheritance, template inheritance, JS patches, and CSS force points.",
    "state_variant_analyzer": "Maps states and variants that must be harmonized together.",
    "change_surface_mapper": "Identifies the coordinated technical surfaces required for future UI transformations.",
    "trap_analyzer": "Records residue risks, fragile chains, hotspot overrides, and hidden dependency traps.",
    "coverage_mapper": "Computes strict source-scope and UI-surface coverage across Community roots.",
    "comparative": "Documents what to absorb, adapt, or reject from UI/UX Pro Max.",
    "uupm_reference_indexer": "Indexes UI/UX Pro Max references with provenance, categories, keywords, and search-ready metadata.",
    "registry_architect": "Documents the registry schema, stable IDs, and artifact generation strategy.",
    "usage_layer": "Documents CLI usage, partial rescans, query entry points, and update flows.",
    "runtime_proof": "Normalizes browser runtime artifacts into runtime proofs, responsive summaries, and profile-aware evidence.",
}


def _bullets(items, key="value", count_key="count", limit=10):
    lines = []
    for item in items[:limit]:
        label = item.get(key) if isinstance(item, dict) else item
        count = item.get(count_key) if isinstance(item, dict) else None
        lines.append(f"- `{label}`: {count}" if count is not None else f"- `{label}`")
    return "\n".join(lines) if lines else "- none"


def _paths(paths, limit=12):
    lines = [f"- `{path}`" for path in paths[:limit]]
    return "\n".join(lines) if lines else "- none"


def write_docs(root: Path, registry: dict, comparative_summary: dict, testing_summary: dict | None = None) -> None:
    docs_root = root / "docs"
    reports_root = root / "reports"
    analyzer_root = root / "analyzers"
    meta = registry["meta"]
    coverage = meta["coverage"]
    coverage_detail = meta.get("coverage_detail", {})
    foundations = registry["foundations"]
    top_traps = registry["traps"][:15]
    top_surfaces = registry["change_surfaces"][:10]
    resolved_metrics = registry["resolved_metrics"][:20]
    uupm_refs = registry["uupm_references"][:20]

    write_text(
        docs_root / "README.md",
        "\n".join(
            [
                "# Documentation Index",
                "",
                "- `architecture.md`: package structure and execution flow",
                "- `taxonomy.md`: registry taxonomy and analyzer ownership",
                "- `data-model.md`: entity model and stable-ID rules",
                "- `ui-ux-pro-max-analysis.md`: comparative analysis and indexed reference strategy",
                "- `analysis-method.md`: scan heuristics and assumptions",
                "- `report-surfaces.md`: printed and PDF report styling surfaces",
                "- `change-surfaces.md`: future refactor attachment points",
                "- `resolved-metrics.md`: resolved navbar/card/report metrics and evidence chains",
                "- `hardcodes-report.md`: style/value extraction findings",
                "- `traps-report.md`: hidden dependency and residue hotspots",
                "- `mapping-coverage.md`: quantitative scan coverage",
                "- `developer-usage.md`: CLI usage and query flow",
                "- `testing-report.md`: executed validation and current gaps",
            ]
        ),
    )
    write_text(
        docs_root / "architecture.md",
        f"""# Architecture

The package is organized as a source-grounded analysis pipeline:

1. Source cartography over the local Odoo 19 Community tree.
2. Layer analyzers for views, templates, JS/OWL, styles, assets, states, reports, and overrides.
3. Resolution analyzers for component families and exact/token-backed UI metrics.
4. Comparative indexing over UI/UX Pro Max.
5. Registry, docs, and query artifacts generation under `registry/generated/`, `reports/`, and `docs/`.

Current scan metadata:

- Source root: `{meta['source_root']}`
- Source reference: `{meta.get('source_reference', {}).get('odoo_git_commit') or 'not available'}`
- Comparative root: `{meta.get('comparative_root') or 'not provided'}`
- Comparative reference: `{meta.get('source_reference', {}).get('comparative_git_commit') or 'not available'}`
- Modules scanned: {coverage['modules_scanned']}
- Files scanned: {coverage['files_scanned']}
- Resolved metrics: {coverage['resolved_metrics_mapped']}
- UI/UX Pro Max references indexed: {coverage['uupm_references_indexed']}

Design principle: hidden UI dependencies are treated as present until layer evidence narrows them.
""",
    )
    write_text(
        docs_root / "taxonomy.md",
        f"""# Taxonomy

Registry entities:

{chr(10).join(f"- `{key}`" for key in ['meta', *ENTITY_KEYS])}

Transformation-facing taxonomy:

- Foundations: colors, spacing, borders, radii, typography, durations, breakpoints.
- Structures: views, XML patterns, templates, registries, assets, reports.
- Families: navbar, form sheet, kanban card, dashboard card, POS card, website card, report layout block.
- Behavioral surfaces: JS entities, OWL components, states, variants, overrides.
- Refactor control surfaces: change surfaces, traps, findings, runtime proofs.
- Comparative surfaces: UI/UX Pro Max references, crosswalk-ready indexed concepts.
""",
    )
    write_text(
        docs_root / "data-model.md",
        f"""# Data Model

Stable IDs are generated from deterministic source coordinates so rescans can compare artifacts over time.

Integrity assumptions:

- Every entity except `foundations` carries a stable `id`.
- `files` remain the anchor for most cross-layer entities.
- `component_families` normalize broad component buckets into Odoo-specific transform targets.
- `resolved_metrics` always point to `metric_evidence` and `style_resolution_chains`.
- `runtime_proofs` can remain `source_only`; they must never imply browser validation when none was executed.
- `runtime_surface_profiles` hold selector-level browser observations per profile.
- `responsive_runtime_summaries` hold breakpoint and presence deltas derived from browser evidence.

Artifact strategy:

- `registry/generated/registry.json`: full registry snapshot
- `registry/generated/summary.json`: compact metrics plus detailed coverage
- per-entity JSON slices for incremental consumers
- markdown docs for developers and agents
- CLI query surfaces over generated artifacts
""",
    )
    write_text(
        docs_root / "ui-ux-pro-max-analysis.md",
        f"""# UI/UX Pro Max Comparative Analysis

Headline:

- {comparative_summary.get('headline', 'n/a')}

Useful ideas to absorb:

{chr(10).join(f"- {item}" for item in comparative_summary.get('useful_ideas', []))}

Insufficiencies for Odoo UI transformation work:

{chr(10).join(f"- {item}" for item in comparative_summary.get('insufficiencies', []))}

Absorb:

{chr(10).join(f"- {item}" for item in comparative_summary.get('absorb', []))}

Reject:

{chr(10).join(f"- {item}" for item in comparative_summary.get('reject', []))}

Indexed references:

- Total indexed references: {len(registry['uupm_references'])}
- Categories: {", ".join(sorted({item['category'] for item in registry['uupm_references']})) if registry['uupm_references'] else 'none'}

Reference samples:

{chr(10).join(f"- `{item['path']}` [{item['category']}] - {item['title']}" for item in uupm_refs[:12]) if uupm_refs else '- none'}
""",
    )
    write_text(
        docs_root / "analysis-method.md",
        """# Analysis Method

The scan uses practical heuristics instead of pretending Odoo UI can be understood from one layer:

- manifest parsing for module and asset boundaries across `addons/` and `odoo/addons/`
- XML parsing for `ir.ui.view` records and structural wrappers
- QWeb/static XML scanning for template inheritance and asset calls
- JS scanning for OWL components, registries, services, templates, and patches
- report scanning for `web.html_container`, `web.external_layout`, `web.report_assets_common`, `web.report_assets_pdf`, and print-specific stylesheets
- SCSS/CSS/XML/JS literal extraction for colors, dimensions, durations, typography, and breakpoints
- component family normalization so cards/shell/report surfaces are not treated as a single vague bucket
- resolved metric extraction for critical UI values such as navbar height and card radii
- comparative indexing for UI/UX Pro Max references, catalogs, scripts, templates, and docs
- change-surface heuristics for future recolor, shell, sidebar, radius, spacing, and state cleanup tasks
- trap heuristics for residue risk, specificity, patch hotspots, and divergent override chains
""",
    )
    report_surface_lines = ["# Report Surfaces", ""]
    for item in registry["report_surfaces"][:40]:
        line = f"- `{item['kind']}`: `{item['path']}`"
        if item.get("bundle"):
            line += f" via `{item['bundle']}`"
        if item.get("template_calls"):
            line += f" calls {', '.join(item['template_calls'][:4])}"
        if item.get("inline_style_count"):
            line += f" inline_styles={item['inline_style_count']}"
        report_surface_lines.append(line)
    write_text(docs_root / "report-surfaces.md", "\n".join(report_surface_lines))
    write_text(
        docs_root / "change-surfaces.md",
        "# Change Surfaces\n\n"
        + "\n\n".join(
            [
                f"## {surface['name']}\n\n{surface['description']}\n\nPaths:\n\n{_paths(surface['paths'])}\n\nHidden dependencies:\n\n"
                + "\n".join(f"- {item}" for item in surface["hidden_dependencies"])
                for surface in top_surfaces
            ]
        ),
    )
    write_text(
        docs_root / "resolved-metrics.md",
        "# Resolved Metrics\n\n"
        + "\n\n".join(
            [
                f"## {item['family']} / {item['metric']}\n\n"
                f"- Value: `{item['value']}`\n"
                f"- Breakpoint: `{item['breakpoint']}`\n"
                f"- Confidence: `{item['confidence']}`\n"
                f"- Source path: `{item['source_path']}`\n"
                f"- Line hits: `{item['line_hits']}`"
                for item in resolved_metrics
            ]
        ),
    )
    write_text(
        docs_root / "hardcodes-report.md",
        f"""# Hardcodes Report

Top hex colors:

{_bullets(foundations.get('top_hex_colors', []))}

Top dimensions:

{_bullets(foundations.get('top_dimensions', []))}

Top durations:

{_bullets(foundations.get('top_durations', []))}

Top breakpoints:

{_bullets(foundations.get('top_breakpoints', []))}

Interpretation:

- Repeated raw literals are potential residue sources during theme and normalization work.
- Variable layers exist, but raw style values still appear often enough to require cross-layer cleanup.
""",
    )
    write_text(
        docs_root / "traps-report.md",
        "# Trap Report\n\n"
        + "\n\n".join(
            [
                f"## {trap['kind']}\n\nSeverity: `{trap['severity']}`\n\n{trap['summary']}\n\nPaths:\n\n{_paths(trap['paths'])}"
                for trap in top_traps
            ]
        ),
    )
    write_text(
        docs_root / "mapping-coverage.md",
        f"""# Mapping Coverage

Coverage metrics:

- Modules scanned: {coverage['modules_scanned']}
- Files scanned: {coverage['files_scanned']}
- Views mapped: {coverage['views_mapped']}
- Templates mapped: {coverage['templates_mapped']}
- Report surfaces mapped: {coverage['report_surfaces_mapped']}
- Components mapped: {coverage['components_mapped']}
- Component families mapped: {coverage['component_families_mapped']}
- Resolved metrics mapped: {coverage['resolved_metrics_mapped']}
- Runtime proofs tracked: {coverage['runtime_proofs_mapped']}
- Runtime surface profiles tracked: {coverage.get('runtime_surface_profiles_mapped', 0)}
- Responsive runtime summaries tracked: {coverage.get('responsive_runtime_summaries_mapped', 0)}
- UI/UX Pro Max references indexed: {coverage['uupm_references_indexed']}

Detailed source-scope coverage:

- Modules percent: {coverage_detail.get('source_scope_coverage', {}).get('modules_percent', 0.0)}%
- Files percent: {coverage_detail.get('source_scope_coverage', {}).get('files_percent', 0.0)}%
- UI-relevant files percent: {coverage_detail.get('ui_surface_coverage', {}).get('ui_relevant_files_percent', 0.0)}%
""",
    )
    testing_lines = ["# Testing Report", ""]
    if testing_summary:
        testing_lines.extend(
            [
                f"- Command: `{testing_summary.get('command', 'n/a')}`",
                f"- Passed: {testing_summary.get('passed', 'n/a')}",
                f"- Failed: {testing_summary.get('failed', 'n/a')}",
                f"- Notes: {testing_summary.get('notes', 'n/a')}",
            ]
        )
    else:
        testing_lines.append("- Validation status will be populated after test execution.")
    write_text(docs_root / "testing-report.md", "\n".join(testing_lines))
    write_text(
        docs_root / "developer-usage.md",
        """# Developer Usage

Core commands:

- `python3 -m odoo_ui_intelligence scan --source <odoo-root> --comparative <uupm-root>`
- `python3 -m odoo_ui_intelligence validate`
- `python3 -m odoo_ui_intelligence install`
- `python3 -m odoo_ui_intelligence doctor`
- `python3 -m odoo_ui_intelligence query "what is the desktop navbar height"`
- `python3 -m odoo_ui_intelligence resolve-style --family card.form_sheet --metric radius`
- `python3 -m odoo_ui_intelligence what-breaks shell_navigation_sidebar`
- `python3 -m odoo_ui_intelligence coverage`
- `python3 -m odoo_ui_intelligence uupm-search token`
- `python3 -m odoo_ui_intelligence probe-runtime ./examples/runtime_probe_sample.html --selector .sample-nav`

Usage pattern:

- run a full scan
- validate the generated registry
- inspect `artifacts/source-roots.json` to confirm the stable Odoo/comparative path reference
- query resolved metrics or change surfaces
- inspect docs for human-readable synthesis
- consume JSON artifacts for agentic automation
""",
    )
    write_text(reports_root / "summary.md", docs_root.joinpath("mapping-coverage.md").read_text(encoding="utf-8"))
    for analyzer_name, description in ANALYZER_DOCS.items():
        write_text(analyzer_root / analyzer_name / "README.md", f"# {analyzer_name}\n\n{description}\n")
