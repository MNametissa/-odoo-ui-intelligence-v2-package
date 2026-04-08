# Architecture

The package is organized as a source-grounded analysis pipeline:

1. Source cartography over the local Odoo 19 Community tree.
2. Layer analyzers for views, templates, JS/OWL, styles, assets, states, reports, and overrides.
3. Resolution analyzers for component families and exact/token-backed UI metrics.
4. Comparative indexing over UI/UX Pro Max.
5. Registry, docs, and query artifacts generation under `registry/generated/`, `reports/`, and `docs/`.

Current scan metadata:

- Source root: `/home/mnametissa/ERP/odoo19c_v2_patch`
- Source reference: `not available`
- Comparative root: `/home/mnametissa/development/tools/odoo_registry/external/ui-ux-pro-max-skill`
- Comparative reference: `506d923`
- Modules scanned: 639
- Files scanned: 20426
- Resolved metrics: 59
- UI/UX Pro Max references indexed: 231

Design principle: hidden UI dependencies are treated as present until layer evidence narrows them.
