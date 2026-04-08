# Developer Usage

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
