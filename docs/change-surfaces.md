# Change Surfaces

## global_recolor

Global recoloring and removal of residual Odoo color traces.

Paths:

- `addons/account/__manifest__.py`
- `addons/account/data/mail_template_data.xml`
- `addons/account/report/account_hash_integrity_templates.xml`
- `addons/account/report/account_invoice_report_view.xml`
- `addons/account/static/src/components/currency_form/open_decimal_precision_btn.js`
- `addons/account/static/src/components/currency_form/open_decimal_precision_btn_template.xml`
- `addons/account/static/src/components/grouped_view_widget/grouped_view_widget.xml`
- `addons/account/static/src/components/product_catalog/search/search_panel.scss`
- `addons/account/static/src/css/account_payment.scss`
- `addons/account/static/src/css/report_invoice.css`
- `addons/account/views/report_invoice.xml`
- `addons/account/views/report_payment_receipt_templates.xml`

Hidden dependencies:

- Bootstrap and Odoo pre-variable layers both contribute color surfaces.
- Module-local SCSS and XML literals can survive central token changes.
- Template and JS-driven state classes can reintroduce Odoo traces after palette swaps.
- Printed report assets and inline preview styles can preserve old colors after backend cleanup.

## theme_switcher

Runtime or build-time theme switching across backend and frontend surfaces.

Paths:

- `addons/account/report/account_hash_integrity_templates.xml`
- `addons/account/report/account_invoice_report_view.xml`
- `addons/account/static/src/css/report_invoice.css`
- `addons/account/views/report_invoice.xml`
- `addons/account/views/report_payment_receipt_templates.xml`
- `addons/account/views/report_statement.xml`
- `addons/account/views/report_templates.xml`
- `addons/account_edi_ubl_cii/report/account_edi_ubl_cii_report_templates.xml`
- `addons/account_test/report/accounting_assert_test_reports.xml`
- `addons/account_test/report/report_account_test_templates.xml`
- `addons/crm/report/crm_activity_report_views.xml`
- `addons/crm/report/crm_opportunity_report_views.xml`

Hidden dependencies:

- Asset bundle boundaries split light and dark surfaces.
- Template-level asset calls and session-driven client state can block partial theme implementations.
- Report preview and PDF bundles do not automatically follow backend theme toggles.

## shell_navigation_sidebar

Shell redesign, sidebar insertion, top navigation replacement, and systray alignment.

Paths:

- `addons/account/views/account_menuitem.xml`
- `addons/account/views/base_document_layout_views.xml`
- `addons/account/wizard/base_document_layout.py`
- `addons/account_payment/views/account_payment_menus.xml`
- `addons/account_peppol/data/mail_templates_email_layouts.xml`
- `addons/auth_signup/views/webclient_templates.xml`
- `addons/auth_totp/static/tests/totp_flow.js`
- `addons/base_automation/static/src/group_config_menu_patch.js`
- `addons/bus/static/src/debug/bus_logs_menu_item.js`
- `addons/bus/static/src/debug/bus_logs_menu_item.xml`
- `addons/calendar/static/src/activity/activity_menu_patch.js`
- `addons/calendar/static/src/activity/activity_menu_patch.xml`

Hidden dependencies:

- Navbar, app menu, systray, action container, and shell styles are distributed across XML, JS, and SCSS.
- Top-level navigation changes require structural template and registry-aware controller alignment.

## spacing_normalization

Normalization of spacing, density, sizing, and layout rhythm.

Paths:

- `addons/account/report/account_hash_integrity_templates.xml`
- `addons/account/report/account_invoice_report_view.xml`
- `addons/account/static/src/components/account_move_form/account_move_form.js`
- `addons/account/static/src/components/account_move_form/account_move_form_notebook.xml`
- `addons/account/static/src/components/account_payment_term_form/payment_term_line_ids.js`
- `addons/account/static/src/components/currency_form/form_controller.js`
- `addons/account/static/src/components/currency_form/open_decimal_precision_btn.js`
- `addons/account/static/src/components/currency_form/open_decimal_precision_btn_template.xml`
- `addons/account/static/src/components/product_catalog/kanban_controller.js`
- `addons/account/static/src/components/product_catalog/kanban_model.js`
- `addons/account/static/src/components/product_catalog/kanban_record.js`
- `addons/account/static/src/components/product_catalog/kanban_view.js`

Hidden dependencies:

- Shared layout rhythm is spread across Bootstrap variables, generic web UI SCSS, and app-specific surfaces.

## border_radius_cleanup

Cleanup of border, radius, and shadow consistency.

Paths:

- `addons/account/report/account_hash_integrity_templates.xml`
- `addons/account/report/account_invoice_report_view.xml`
- `addons/account/static/src/components/account_file_uploader/account_file_uploader.scss`
- `addons/account/static/src/components/bill_guide/bill_guide.scss`
- `addons/account/static/src/components/document_state/document_state_field.scss`
- `addons/account/static/src/components/product_catalog/kanban_controller.js`
- `addons/account/static/src/components/product_catalog/kanban_model.js`
- `addons/account/static/src/components/product_catalog/kanban_record.js`
- `addons/account/static/src/components/product_catalog/kanban_view.js`
- `addons/account/static/src/components/product_catalog/search/search_panel.scss`
- `addons/account/static/src/components/product_label_section_and_note_field/product_label_section_and_note_field.scss`
- `addons/account/static/src/components/section_and_note_fields_backend/section_and_note_backend.scss`

Hidden dependencies:

- Radius and border residues persist in app-local components even after global variable cleanup.

## hover_focus_state_cleanup

State harmonization for hover, focus, active, selected, disabled, and readonly/edit states.

Paths:

- `addons/account/static/src/components/product_catalog/search/search_model.js`
- `addons/account/static/src/components/product_catalog/search/search_panel.js`
- `addons/account/static/src/components/product_catalog/search/search_panel.scss`
- `addons/account/static/src/components/product_catalog/search/search_panel.xml`
- `addons/account/static/src/components/x2many_buttons/x2many_buttons.js`
- `addons/account/static/src/components/x2many_buttons/x2many_buttons.xml`
- `addons/account/static/src/js/search/search_bar/search_bar.js`
- `addons/account/static/src/scss/account_searchpanel.scss`
- `addons/account/static/src/views/account_move_list/account_move_list_controller.js`
- `addons/account/static/src/views/account_move_list/account_move_list_controller.xml`
- `addons/account/static/src/views/account_move_list/account_move_list_renderer.js`
- `addons/account/static/src/views/account_move_list/account_move_list_renderer.xml`

Hidden dependencies:

- Hover without focus parity and readonly/edit mode transitions create invisible regression zones.

## cross_app_harmonization

Shared UI normalization across app-specific divergences and override-heavy modules.

Paths:

- `addons/account/__init__.py`
- `addons/account/__manifest__.py`
- `addons/account/controllers/__init__.py`
- `addons/account/controllers/catalog.py`
- `addons/account/controllers/download_docs.py`
- `addons/account/controllers/portal.py`
- `addons/account/controllers/terms.py`
- `addons/account/controllers/tests_shared_js_python.py`
- `addons/account/data/account_data.xml`
- `addons/account/data/account_incoterms_data.xml`
- `addons/account/data/account_reports_data.xml`
- `addons/account/data/account_tour.xml`

Hidden dependencies:

- Similar structures are implemented differently across modules, especially list/form/kanban shells and settings screens.

## report_print_restyling

Printed and PDF report restyling across QWeb layouts, report assets, and print-specific CSS.

Paths:

- `addons/account/__manifest__.py`
- `addons/account/report/__init__.py`
- `addons/account/report/account_hash_integrity_templates.py`
- `addons/account/report/account_hash_integrity_templates.xml`
- `addons/account/report/account_invoice_report.py`
- `addons/account/report/account_invoice_report_view.xml`
- `addons/account/static/src/css/report_invoice.css`
- `addons/account/views/report_invoice.xml`
- `addons/account/views/report_payment_receipt_templates.xml`
- `addons/account/views/report_statement.xml`
- `addons/account/views/report_templates.xml`
- `addons/account_check_printing/__init__.py`

Hidden dependencies:

- QWeb report templates, report asset bundles, and PDF reset layers must change together.
- Inline preview styles and company-attachment driven SCSS can leave print-specific residue behind.
- External layout variants create layout-specific divergence even when report content templates are shared.