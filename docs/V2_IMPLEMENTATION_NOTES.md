# V2 Implementation Notes

## What has been implemented in this repository
This repository now includes a first executable V2 layer under `odoo_ui_intelligence/v2/`.

### Implemented now
- `source_graph.py`
- `semantic_anatomy.py`
- `change_planner.py`
- `residue_hunter.py`
- `state_parity.py`
- `token_bridge.py`
- `build.py`

### What these modules already do
- derive a graph from registry entities and relationships,
- derive canonical anatomies for shell/control-panel/forms/dialogs/lists/kanban/reports,
- generate change plans for transformation requests,
- hunt likely residues by scenario,
- summarize state coverage gaps,
- generate token-bridge candidates,
- persist V2 artifacts to `artifacts/v2/`.

## What remains for Codex/local
Codex must continue from this base using the real local `odoo19c` ZIP and a live Odoo instance.
The remaining work is implementation-heavy and runtime-heavy:
- patch planning connected to real file edits,
- instance-backed responsive and state proofs,
- residue checks after actual theme/sidebar patches,
- Odoo-local scenario execution.
