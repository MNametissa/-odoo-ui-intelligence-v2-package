# Odoo UI Intelligence V2

Odoo UI Intelligence V2 turns a local Odoo 19 Community source tree into a transformation-intelligence workspace. It does not just catalog UI files. It scans real Odoo sources, maps cross-layer dependencies, builds execution-grade V2 artifacts, and helps an agent or developer plan, verify, and runtime-prove UI changes such as shell refactors, recolors, sidebar migrations, and glassmorphism treatments.

Repository description:

`Odoo 19 UI transformation intelligence with V2 planning, responsive proof, and MCP access for Codex.`

## What This Repository Does

- scans `addons/` and `odoo/addons/` from a local Odoo 19 tree
- maps views, templates, JS/OWL, styles, assets, reports, overrides, states, and traps
- resolves critical UI metrics such as navbar heights, radii, and key spacing values
- builds V2 artifacts for source graph analysis, semantic anatomy, token bridging, residue hunting, and state parity checks
- runs browser/runtime probes against live Odoo instances and responsive viewport matrices
- exposes the workspace through an MCP server so Codex can query the registry and use the proof tools directly

## Core Capabilities

- `scan` and `rescan-module` to build the registry from a real Odoo source tree
- `query`, `resolve-style`, `what-breaks`, and `coverage` for structured interrogation
- `build-v2`, `graph-impact`, `plan-change`, `find-residue`, `verify-state-parity`, and `token-bridge` for transformation planning
- `probe-runtime`, `probe-odoo`, and `probe-odoo-responsive` for runtime and responsive proof
- `odoo-ui-intel-mcp` for Codex-facing MCP access to registry data, V2 artifacts, docs, and runtime tools

## Quick Start

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[mcp,runtime,selector]'
python -m odoo_ui_intelligence scan \
  --source /absolute/path/to/odoo-19 \
  --comparative /absolute/path/to/ui-ux-pro-max-skill
python -m odoo_ui_intelligence validate
python -m odoo_ui_intelligence build-v2
python -m odoo_ui_intelligence doctor
python -m unittest discover -s tests -v
```

## Typical Workflow

```bash
python3 -m odoo_ui_intelligence scan \
  --source ../../ui_registry/odoo-19.0 \
  --comparative ../external/ui-ux-pro-max-skill
python3 -m odoo_ui_intelligence validate
python3 -m odoo_ui_intelligence install
python3 -m odoo_ui_intelligence doctor
python3 -m odoo_ui_intelligence coverage
python3 -m odoo_ui_intelligence query "what is the desktop navbar height"
python3 -m odoo_ui_intelligence resolve-style --family card.form_sheet --metric radius
python3 -m odoo_ui_intelligence what-breaks shell_navigation_sidebar
python3 -m odoo_ui_intelligence uupm-search token --limit 5
python3 -m odoo_ui_intelligence probe-runtime ./examples/runtime_probe_sample.html --selector .sample-nav --props height,padding-top,border-radius
python3 -m odoo_ui_intelligence probe-odoo http://127.0.0.1:8173 --database my_test_db --login admin --password admin --surface-set shell --surface-set buttons --artifact-dir ./artifacts/runtime/live_proof
python3 -m odoo_ui_intelligence probe-odoo-responsive http://127.0.0.1:8173 --database my_test_db --login admin --password admin --surface-set shell --surface-set dialogs --surface-set cards --artifact-dir ./artifacts/runtime/responsive_proof
python3 -m odoo_ui_intelligence probe-odoo-responsive http://127.0.0.1:8173 --database my_test_db --login admin --password admin --surface-set inputs --surface-set lists --viewport 320x568 --viewport 2560x1440 --artifact-dir ./artifacts/runtime/custom_responsive_proof
python3 -m unittest discover -s tests -v
```

## Important Outputs

Key outputs live in:

- `registry/generated/` for JSON registry artifacts
- `artifacts/` for execution summaries, runtime outputs, index files, and V2 artifacts
- `reports/` for condensed markdown summaries
- `docs/` for implementation notes, architecture, MCP usage, and transformation guidance

High-value generated artifacts include:

- `registry/generated/registry.json`
- `registry/generated/summary.json`
- `registry/generated/resolved_metrics.json`
- `registry/generated/runtime_proofs.json`
- `registry/generated/runtime_surface_profiles.json`
- `registry/generated/responsive_runtime_summaries.json`
- `artifacts/v2/source_graph.json`
- `artifacts/v2/semantic_anatomy.json`
- `artifacts/v2/token_bridge.json`
- `artifacts/v2/state_parity.json`
- `artifacts/source-roots.json`

## V2 Transformation Layer

The V2 layer lives under `odoo_ui_intelligence/v2/` and is built around six persistent engines:

- Source Graph
- Semantic Anatomy
- Change Planner
- Residue Hunter
- State Parity Verifier
- Token Bridge

Recognized change profiles currently include:

- `theme-recolor`
- `sidebar-shell`
- `global-glassmorphism`

These are not full theme packs. They are transformation profiles that connect intent to impacted paths, patch order, failure points, and verification steps.

## MCP Server

The repository ships a local MCP server entrypoint:

```bash
odoo-ui-intel-mcp --workspace-root "$(pwd)"
```

Or directly:

```bash
.venv/bin/python -m odoo_ui_intelligence.mcp_server --workspace-root /absolute/path/to/odoo-ui-intelligence-v2-package
```

The MCP server exposes:

- registry resources
- V2 artifact resources
- documentation and report resources
- query and planning tools
- runtime proof and responsive probe tools

See [docs/mcp-server.md](docs/mcp-server.md) for the full resource/tool list and a ready-to-paste `~/.codex/config.toml` entry.

## Responsive And Runtime Proof

Responsive support is first-class in the probe layer. Built-in profiles include:

- `phone_portrait`
- `phone_landscape`
- `tablet_portrait`
- `tablet_landscape`
- `laptop`
- `desktop`
- `wide`

The shell/sidebar proof flow includes responsive runtime validation for desktop and mobile collapse behavior, as documented in [docs/V2_IMPLEMENTATION_NOTES.md](docs/V2_IMPLEMENTATION_NOTES.md).

## Documentation

Start here:

- [docs/architecture.md](docs/architecture.md)
- [docs/V2_OVERVIEW.md](docs/V2_OVERVIEW.md)
- [docs/V2_IMPLEMENTATION_NOTES.md](docs/V2_IMPLEMENTATION_NOTES.md)
- [docs/developer-usage.md](docs/developer-usage.md)
- [docs/mcp-server.md](docs/mcp-server.md)
- [docs/github-metadata.md](docs/github-metadata.md)
- [docs/release-note-2026-04-08.md](docs/release-note-2026-04-08.md)

## Topics

Suggested GitHub topics:

- `odoo`
- `odoo19`
- `ui`
- `design-system`
- `mcp`
- `playwright`
- `owl`
- `qweb`
- `responsive-design`
- `static-analysis`

The package assumes hidden UI dependencies exist everywhere in Odoo until evidence narrows them.
