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
- `python3 -m odoo_ui_intelligence probe-odoo http://127.0.0.1:8173 --database my_test_db --login admin --password admin --surface-set dialogs --path /odoo/users --wait-for-selector .o_control_panel --action press:Control+k --action wait:.o_command_palette --no-open-apps-menu --artifact-dir ./artifacts/runtime/live_dialog_probe`
- `python3 -m odoo_ui_intelligence probe-odoo-responsive http://127.0.0.1:8173 --database my_test_db --login admin --password admin --surface-set cards --profile phone_portrait --profile tablet_portrait --profile desktop --path /odoo/contacts/3 --wait-for-selector '.o_form_view .o_form_sheet' --no-open-apps-menu --artifact-dir ./artifacts/runtime/live_form_sheet_responsive`
- `python3 -m odoo_ui_intelligence probe-odoo-responsive http://127.0.0.1:8173 --database my_test_db --login admin --password admin --surface-set lists --surface-set inputs --surface-set buttons --profile phone_portrait --profile tablet_portrait --profile desktop --path /odoo/users --wait-for-selector .o_control_panel --no-open-apps-menu --artifact-dir ./artifacts/runtime/live_users_list_responsive`
- `python3 -m odoo_ui_intelligence probe-odoo-responsive http://127.0.0.1:8173 --database my_test_db --login admin --password admin --surface-set reports --profile phone_portrait --profile tablet_portrait --profile desktop --path /report/html/web.preview_externalreport/1 --wait-for-selector .page --no-open-apps-menu --artifact-dir ./artifacts/runtime/live_report_responsive`

Usage pattern:

- run a full scan
- validate the generated registry
- query resolved metrics or change surfaces
- inspect docs for human-readable synthesis
- use `--surface-set shell|dialogs|cards|buttons|inputs|lists|reports` to target broader runtime packs
- use `--path`, `--wait-for-selector`, and repeatable `--action` steps to probe route-specific and interactive states
- runtime probes written under `artifacts/runtime/` are automatically synced back into the generated registry when one is present
- consume JSON artifacts for agentic automation
