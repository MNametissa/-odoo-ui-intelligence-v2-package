# Odoo UI Transformation Intelligence Package

This package turns a local Odoo 19 Community source tree into a transformation-intelligence registry, not just a UI catalog. It scans `addons/` plus `odoo/addons/`, maps views/templates/JS/OWL/assets/reports/overrides, resolves critical style metrics, measures strict coverage, and indexes UI/UX Pro Max references with provenance.

Primary workflow:

```bash
cd odoo-ui-intelligence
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

Key outputs live in:

- `registry/generated/` for JSON artifacts
- `docs/` for transformation-oriented documentation
- `reports/` for condensed markdown reports
- `artifacts/` for execution summaries

High-value generated artifacts include:

- `coverage_reports.json`
- `component_families.json`
- `resolved_metrics.json`
- `metric_evidence.json`
- `style_resolution_chains.json`
- `runtime_proofs.json`
- `runtime_surface_profiles.json`
- `responsive_runtime_summaries.json`
- `uupm_references.json`

The package assumes hidden UI dependencies exist everywhere in Odoo until evidence narrows them.


## V2 transformation layer

This repository now ships an initial V2 implementation under `odoo_ui_intelligence/v2/`.

### New CLI commands
- `odoo-ui-intel build-v2`
- `odoo-ui-intel graph-impact TARGET`
- `odoo-ui-intel plan-change REQUEST`
- `odoo-ui-intel find-residue REQUEST`
- `odoo-ui-intel verify-state-parity [--scope shell|surface|control|...]`
- `odoo-ui-intel token-bridge`
- `odoo-ui-intel-mcp --workspace-root <workspace-root>`

### New coordination folders
- `docs/` — human-facing architecture and implementation notes
- `specs/` — Codex-followable contracts
- `backlogs/` — execution and verification tracking
- `AGENT.md` / `AGENTS.md` — local agent operating contract

## MCP server

The repository now includes a local MCP server entrypoint that exposes the generated
registry, V2 artifacts, docs, and runtime operations as MCP resources/tools.

Typical setup:

```bash
cd odoo-ui-intelligence
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[mcp]'
odoo-ui-intel-mcp --workspace-root "$(pwd)"
```

Codex can then be pointed at the server via an `mcp_servers` entry that runs:

```bash
.venv/bin/python -m odoo_ui_intelligence.mcp_server --workspace-root /absolute/path/to/odoo-ui-intelligence
```
