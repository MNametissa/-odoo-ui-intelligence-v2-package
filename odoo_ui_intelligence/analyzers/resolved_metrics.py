from __future__ import annotations

import re
from pathlib import Path

import tinycss2

from ..ids import stable_id
from ..utils import read_text


SCSS_ASSIGN_RE = re.compile(r"(?m)^\s*(\$[\w-]+)\s*:\s*([^;]+);")
CSS_ASSIGN_RE = re.compile(r"(?m)^\s*(--[\w-]+)\s*:\s*([^;]+);")


def _extract_lines(text: str, needle: str, limit: int = 6) -> list[int]:
    hits = []
    for number, line in enumerate(text.splitlines(), start=1):
        if needle in line:
            hits.append(number)
            if len(hits) >= limit:
                break
    return hits


def _clean_value(raw: str) -> str:
    return raw.replace("!default", "").strip()


def _add_metric(metrics, evidence, chains, family_name, metric_name, value, unit, confidence, source_path, lines, chain, breakpoint="base", state="default"):
    metric_id = stable_id("resolved_metric", family_name, metric_name, breakpoint, state)
    metrics.append(
        {
            "id": metric_id,
            "family": family_name,
            "metric": metric_name,
            "breakpoint": breakpoint,
            "state": state,
            "value": value,
            "unit": unit,
            "confidence": confidence,
            "source_path": source_path,
            "line_hits": lines,
            "resolution_chain_id": stable_id("style_chain", family_name, metric_name, breakpoint, state),
        }
    )
    evidence.append(
        {
            "id": stable_id("metric_evidence", metric_id, source_path),
            "metric_id": metric_id,
            "path": source_path,
            "line_hits": lines,
            "evidence_type": "source",
        }
    )
    chains.append(
        {
            "id": stable_id("style_chain", family_name, metric_name, breakpoint, state),
            "metric_id": metric_id,
            "family": family_name,
            "metric": metric_name,
            "steps": chain,
        }
    )


def _add_property_metric(metrics, evidence, chains, family_name, metric_name, source_path, text, property_name, selector_hint, breakpoint="base", state="default", confidence="source_only"):
    for number, line in enumerate(text.splitlines(), start=1):
        if selector_hint in line or property_name in line:
            pass
    lines = []
    values = []
    parsed = tinycss2.parse_stylesheet(text, skip_comments=True, skip_whitespace=True)
    for rule in parsed:
        if rule.type != "qualified-rule":
            continue
        selector = tinycss2.serialize(rule.prelude).strip()
        if selector_hint not in selector:
            continue
        declarations = tinycss2.parse_declaration_list(rule.content, skip_comments=True, skip_whitespace=True)
        for declaration in declarations:
            if declaration.type != "declaration" or declaration.name != property_name:
                continue
            values.append(tinycss2.serialize(declaration.value).strip())
    if not values:
        return
    for number, line in enumerate(text.splitlines(), start=1):
        if property_name in line:
            lines.append(number)
            if len(lines) >= 4:
                break
    value = values[0]
    _add_metric(
        metrics,
        evidence,
        chains,
        family_name,
        metric_name,
        value,
        None,
        confidence,
        source_path,
        lines,
        [
            f"{property_name} declaration parsed for selector containing {selector_hint}",
            f"tinycss2 extracted value {value}",
        ],
        breakpoint=breakpoint,
        state=state,
    )


def analyze(source_root: Path) -> dict:
    metrics = []
    evidence = []
    chains = []
    breakpoint_profiles = []

    navbar_vars = source_root / "addons" / "web" / "static" / "src" / "webclient" / "navbar" / "navbar.variables.scss"
    navbar_scss = source_root / "addons" / "web" / "static" / "src" / "webclient" / "navbar" / "navbar.scss"
    primary_vars = source_root / "addons" / "web" / "static" / "src" / "scss" / "primary_variables.scss"
    bootstrap_overridden = source_root / "addons" / "web" / "static" / "src" / "scss" / "bootstrap_overridden.scss"
    bootstrap_variables = source_root / "addons" / "web" / "static" / "lib" / "bootstrap" / "scss" / "_variables.scss"
    form_controller = source_root / "addons" / "web" / "static" / "src" / "views" / "form" / "form_controller.scss"
    kanban_record = source_root / "addons" / "web" / "static" / "src" / "views" / "kanban" / "kanban_record.scss"
    pos_product_card = source_root / "addons" / "point_of_sale" / "static" / "src" / "app" / "components" / "product_card" / "product_card.scss"
    control_panel = source_root / "addons" / "web" / "static" / "src" / "search" / "control_panel" / "control_panel.scss"
    search_view = source_root / "addons" / "web" / "static" / "src" / "search" / "search_panel" / "search_view.scss"
    dropdown = source_root / "addons" / "web" / "static" / "src" / "core" / "dropdown" / "dropdown.scss"
    dialog = source_root / "addons" / "web" / "static" / "src" / "core" / "dialog" / "dialog.scss"
    list_renderer = source_root / "addons" / "web" / "static" / "src" / "views" / "list" / "list_renderer.scss"
    webclient = source_root / "addons" / "web" / "static" / "src" / "webclient" / "webclient.scss"
    bootstrap_review = source_root / "addons" / "web" / "static" / "src" / "scss" / "bootstrap_review.scss"
    bootstrap_review_backend = source_root / "addons" / "web" / "static" / "src" / "scss" / "bootstrap_review_backend.scss"
    fields_scss = source_root / "addons" / "web" / "static" / "src" / "views" / "fields" / "fields.scss"
    report_scss = source_root / "addons" / "web" / "static" / "src" / "webclient" / "actions" / "reports" / "report.scss"
    report_bootstrap = source_root / "addons" / "web" / "static" / "src" / "webclient" / "actions" / "reports" / "bootstrap_overridden_report.scss"

    if navbar_vars.exists() and navbar_scss.exists():
        navbar_text = read_text(navbar_vars)
        navbar_css_text = read_text(navbar_scss)
        navbar_lines = _extract_lines(navbar_text, "$o-navbar-height")
        match = re.search(r"\$o-navbar-height:\s*([^;]+);", navbar_text)
        value = _clean_value(match.group(1)) if match else "unknown"
        _add_metric(
            metrics,
            evidence,
            chains,
            "navbar.desktop",
            "height",
            value,
            value[-2:] if value.endswith(("px", "em", "rem")) else None,
            "source_plus_runtime" if False else "source_only",
            "addons/web/static/src/webclient/navbar/navbar.variables.scss",
            navbar_lines,
            [
                "$o-navbar-height in navbar.variables.scss",
                "--o-navbar-height printed in navbar.scss",
                ".o_main_navbar height uses var(--o-navbar-height)",
            ],
        )
        radius_match = re.search(r"\$o-navbar-entry-border-radius:\s*([^;]+);", navbar_text)
        if radius_match:
            radius_value = _clean_value(radius_match.group(1))
            _add_metric(
                metrics,
                evidence,
                chains,
                "navbar.desktop",
                "entry_border_radius",
                radius_value,
                radius_value[-2:] if radius_value.endswith(("px", "em", "rem")) else None,
                "source_only",
                "addons/web/static/src/webclient/navbar/navbar.variables.scss",
                _extract_lines(navbar_text, "$o-navbar-entry-border-radius"),
                [
                    "$o-navbar-entry-border-radius in navbar.variables.scss",
                    "%-main-navbar-entry-base border-radius uses $o-navbar-entry-border-radius",
                ],
            )
        for var_name, metric_name in (
            ("$o-navbar-padding-v", "padding_vertical"),
            ("$o-navbar-entry-padding-h", "entry_padding_horizontal"),
            ("$o-navbar-entry-font-size", "entry_font_size"),
            ("$o-navbar-entry-color", "entry_color"),
            ("$o-navbar-entry-color--hover", "entry_color_hover"),
            ("$o-navbar-entry-bg--hover", "entry_background_hover"),
            ("$o-navbar-background", "background"),
            ("$o-navbar-border-bottom", "border_bottom"),
        ):
            match = re.search(rf"{re.escape(var_name)}:\s*([^;]+);", navbar_text)
            if not match:
                continue
            raw_value = _clean_value(match.group(1))
            _add_metric(
                metrics,
                evidence,
                chains,
                "navbar.desktop",
                metric_name,
                raw_value,
                "token" if raw_value.startswith("$") or raw_value.startswith("rgba") else None,
                "source_only",
                "addons/web/static/src/webclient/navbar/navbar.variables.scss",
                _extract_lines(navbar_text, var_name),
                [f"{var_name} declared in navbar.variables.scss"],
            )
        _add_property_metric(
            metrics,
            evidence,
            chains,
            "navbar.desktop",
            "padding_top",
            "addons/web/static/src/webclient/navbar/navbar.scss",
            navbar_css_text,
            "padding-top",
            ".o_main_navbar",
        )
        _add_property_metric(
            metrics,
            evidence,
            chains,
            "navbar.desktop",
            "padding_bottom",
            "addons/web/static/src/webclient/navbar/navbar.scss",
            navbar_css_text,
            "padding-bottom",
            ".o_main_navbar",
        )
        _add_property_metric(
            metrics,
            evidence,
            chains,
            "navbar.desktop",
            "background_runtime_rule",
            "addons/web/static/src/webclient/navbar/navbar.scss",
            navbar_css_text,
            "background",
            ".o_main_navbar",
        )
        _add_property_metric(
            metrics,
            evidence,
            chains,
            "navbar.desktop",
            "font_size_runtime_rule",
            "addons/web/static/src/webclient/navbar/navbar.scss",
            navbar_css_text,
            "font-size",
            ".o_main_navbar",
        )

    if primary_vars.exists() and bootstrap_overridden.exists() and bootstrap_variables.exists():
        primary_text = read_text(primary_vars)
        bootstrap_text = read_text(bootstrap_overridden)
        for var_name, family_name in (
            ("$o-border-radius", "card.bootstrap"),
            ("$o-border-radius-sm", "card.bootstrap"),
            ("$o-border-radius-lg", "card.bootstrap"),
        ):
            match = re.search(rf"{re.escape(var_name)}:\s*([^;]+);", primary_text)
            if not match:
                continue
            raw = _clean_value(match.group(1))
            metric_name = {
                "$o-border-radius": "radius",
                "$o-border-radius-sm": "radius_sm",
                "$o-border-radius-lg": "radius_lg",
            }[var_name]
            _add_metric(
                metrics,
                evidence,
                chains,
                family_name,
                metric_name,
                raw,
                "token",
                "source_only",
                "addons/web/static/src/scss/primary_variables.scss",
                _extract_lines(primary_text, var_name),
                [
                    f"{var_name} declared in primary_variables.scss",
                    "$border-radius aliases set in bootstrap_overridden.scss",
                    "$card-border-radius resolves from Bootstrap variable layer",
                ],
            )
        for var_name, metric_name in (
            ("$o-input-padding-y", "padding_y_compact"),
            ("$o-input-padding-x", "padding_x_compact"),
            ("$o-input-bg", "background_token"),
            ("$o-input-border-required", "required_border_color"),
        ):
            match = re.search(rf"{re.escape(var_name)}:\s*([^;]+);", primary_text)
            if not match:
                continue
            raw = _clean_value(match.group(1))
            _add_metric(
                metrics,
                evidence,
                chains,
                "input.base",
                metric_name,
                raw,
                "token",
                "source_only",
                "addons/web/static/src/scss/primary_variables.scss",
                _extract_lines(primary_text, var_name),
                [f"{var_name} declared in primary_variables.scss"],
            )
        for var_name, family_name, metric_name in (
            ("$modal-content-border-radius", "dialog.modal", "radius"),
            ("$popover-border-radius", "popover.default", "radius"),
        ):
            match = re.search(rf"{re.escape(var_name)}:\s*([^;]+);", bootstrap_text)
            if not match:
                continue
            raw = _clean_value(match.group(1))
            _add_metric(
                metrics,
                evidence,
                chains,
                family_name,
                metric_name,
                raw,
                "token",
                "source_only",
                "addons/web/static/src/scss/bootstrap_overridden.scss",
                _extract_lines(bootstrap_text, var_name),
                [f"{var_name} declared in bootstrap_overridden.scss"],
            )
        for var_name, metric_name in (
            ("$input-btn-padding-y", "padding_y"),
            ("$input-btn-padding-x", "padding_x"),
            ("$input-btn-padding-y-sm", "padding_y_sm"),
            ("$input-btn-padding-x-sm", "padding_x_sm"),
            ("$input-btn-padding-y-lg", "padding_y_lg"),
            ("$input-btn-padding-x-lg", "padding_x_lg"),
        ):
            match = re.search(rf"{re.escape(var_name)}:\s*([^;]+);", bootstrap_text)
            if not match:
                continue
            raw = _clean_value(match.group(1))
            _add_metric(
                metrics,
                evidence,
                chains,
                "input.base",
                metric_name,
                raw,
                "token",
                "source_only",
                "addons/web/static/src/scss/bootstrap_overridden.scss",
                _extract_lines(bootstrap_text, var_name),
                [f"{var_name} declared in bootstrap_overridden.scss", "Bootstrap input/button shared padding variable."],
            )
        for var_name, metric_name in (
            ("$btn-font-weight", "font_weight"),
            ("$btn-border-radius-lg", "border_radius"),
        ):
            match = re.search(rf"{re.escape(var_name)}:\s*([^;]+);", bootstrap_text)
            if not match:
                continue
            raw = _clean_value(match.group(1))
            _add_metric(
                metrics,
                evidence,
                chains,
                "button.base",
                metric_name,
                raw,
                "token",
                "source_only",
                "addons/web/static/src/scss/bootstrap_overridden.scss",
                _extract_lines(bootstrap_text, var_name),
                [f"{var_name} declared in bootstrap_overridden.scss"],
            )

    if form_controller.exists():
        form_text = read_text(form_controller)
        _add_metric(
            metrics,
            evidence,
            chains,
            "card.form_sheet",
            "radius",
            "0",
            "raw",
            "source_only",
            "addons/web/static/src/views/form/form_controller.scss",
            _extract_lines(form_text, "--formView-sheet-border-radius: 0"),
            [
                "--formView-sheet-border-radius defaults to 0 in form controller",
                "card.form_sheet mobile/base radius falls back to 0",
            ],
            breakpoint="mobile",
        )
        _add_metric(
            metrics,
            evidence,
            chains,
            "card.form_sheet",
            "radius",
            "$border-radius",
            "token",
            "source_only",
            "addons/web/static/src/views/form/form_controller.scss",
            _extract_lines(form_text, "--formView-sheet-border-radius-md"),
            [
                "--formView-sheet-border-radius-md resolves to $border-radius",
                "md+ form sheet uses the shared Bootstrap/Odoo radius token",
            ],
            breakpoint="md_up",
        )
        _add_property_metric(
            metrics,
            evidence,
            chains,
            "card.form_sheet",
            "padding",
            "addons/web/static/src/views/form/form_controller.scss",
            form_text,
            "padding",
            ".o_form_sheet_bg",
        )
        _add_property_metric(
            metrics,
            evidence,
            chains,
            "card.form_sheet",
            "background_color",
            "addons/web/static/src/views/form/form_controller.scss",
            form_text,
            "background-color",
            ".o_form_sheet_bg",
        )
    if kanban_record.exists():
        kanban_text = read_text(kanban_record)
        _add_metric(
            metrics,
            evidence,
            chains,
            "card.kanban_record",
            "attachment_image_radius",
            "$border-radius",
            "token",
            "source_only",
            "addons/web/static/src/views/kanban/kanban_record.scss",
            _extract_lines(kanban_text, "Attachment-Image-border-radius"),
            [
                "Attachment image border radius falls back to $border-radius",
            ],
        )
        _add_metric(
            metrics,
            evidence,
            chains,
            "card.kanban_record",
            "new_button_radius",
            "0",
            "raw",
            "source_only",
            "addons/web/static/src/views/kanban/kanban_record.scss",
            _extract_lines(kanban_text, "border-radius: 0"),
            [
                "o-kanban-button-new explicitly sets border-radius: 0",
            ],
            state="new_button",
        )
        _add_property_metric(
            metrics,
            evidence,
            chains,
            "card.kanban_record",
            "attachment_image_width_rule",
            "addons/web/static/src/views/kanban/kanban_record.scss",
            kanban_text,
            "width",
            ".o_attachment_image > img",
        )
    if pos_product_card.exists():
        pos_text = read_text(pos_product_card)
        _add_metric(
            metrics,
            evidence,
            chains,
            "card.pos_product",
            "image_top_radius",
            "$border-radius-lg",
            "token",
            "source_only",
            "addons/point_of_sale/static/src/app/components/product_card/product_card.scss",
            _extract_lines(pos_text, "$border-radius-lg"),
            [
                "POS product card top image uses $border-radius-lg on top corners",
            ],
        )
        _add_metric(
            metrics,
            evidence,
            chains,
            "card.pos_product",
            "image_top_left_radius",
            "$border-radius-lg",
            "token",
            "source_only",
            "addons/point_of_sale/static/src/app/components/product_card/product_card.scss",
            _extract_lines(pos_text, "border-top-left-radius"),
            [
                "POS product card top-left radius uses $border-radius-lg",
            ],
        )
    if control_panel.exists():
        cp_text = read_text(control_panel)
        _add_property_metric(metrics, evidence, chains, "control_panel.default", "border_bottom", "addons/web/static/src/search/control_panel/control_panel.scss", cp_text, "border-bottom", ".o_control_panel")
        _add_property_metric(metrics, evidence, chains, "control_panel.default", "background_color", "addons/web/static/src/search/control_panel/control_panel.scss", cp_text, "background-color", ".o_control_panel")
        _add_property_metric(metrics, evidence, chains, "control_panel.default", "sticky_z_index", "addons/web/static/src/search/control_panel/control_panel.scss", cp_text, "z-index", ".o_control_panel")
        _add_property_metric(metrics, evidence, chains, "control_panel.default", "actions_min_width_lg", "addons/web/static/src/search/control_panel/control_panel.scss", cp_text, "min-width", ".o_control_panel_actions", breakpoint="lg_up")
    if search_view.exists():
        search_text = read_text(search_view)
        _add_property_metric(metrics, evidence, chains, "search_view.default", "background_color", "addons/web/static/src/search/search_panel/search_view.scss", search_text, "background-color", ".o_searchview")
        _add_property_metric(metrics, evidence, chains, "search_view.default", "border", "addons/web/static/src/search/search_panel/search_view.scss", search_text, "border", ".o_searchview")
        _add_property_metric(metrics, evidence, chains, "search_view.default", "focus_border_color", "addons/web/static/src/search/search_panel/search_view.scss", search_text, "border-color", "&:focus-within", state="focus")
        _add_property_metric(metrics, evidence, chains, "search_view.mobile", "header_min_height", "addons/web/static/src/search/search_panel/search_view.scss", search_text, "min-height", ".o_mobile_search_header")
        _add_property_metric(metrics, evidence, chains, "search_view.mobile", "facet_border_radius", "addons/web/static/src/search/search_panel/search_view.scss", search_text, "border-radius", ".o_searchview_facet", breakpoint="mobile")
        _add_property_metric(metrics, evidence, chains, "search_view.mobile", "filter_padding", "addons/web/static/src/search/search_panel/search_view.scss", search_text, "padding", ".o_mobile_search_filter", breakpoint="mobile")
    if dropdown.exists():
        dropdown_text = read_text(dropdown)
        _add_property_metric(metrics, evidence, chains, "dropdown.menu", "font_size", "addons/web/static/src/core/dropdown/dropdown.scss", dropdown_text, "font-size", ".o-dropdown--menu")
        _add_property_metric(metrics, evidence, chains, "dropdown.menu", "margin_top", "addons/web/static/src/core/dropdown/dropdown.scss", dropdown_text, "margin-top", ".o-dropdown--menu")
        _add_property_metric(metrics, evidence, chains, "dropdown.menu", "margin_bottom", "addons/web/static/src/core/dropdown/dropdown.scss", dropdown_text, "margin-bottom", ".o-dropdown--menu")
        _add_property_metric(metrics, evidence, chains, "dropdown.menu", "focus_background_color", "addons/web/static/src/core/dropdown/dropdown.scss", dropdown_text, "background-color", "&.focus", state="focus")
        _add_property_metric(metrics, evidence, chains, "dropdown.menu", "submenu_margin", "addons/web/static/src/core/dropdown/dropdown.scss", dropdown_text, "margin-top", "&.o-dropdown--menu-submenu")
    if dialog.exists():
        dialog_text = read_text(dialog)
        _add_property_metric(metrics, evidence, chains, "dialog.modal", "footer_text_align", "addons/web/static/src/core/dialog/dialog.scss", dialog_text, "text-align", ".modal-footer")
        _add_property_metric(metrics, evidence, chains, "dialog.modal", "mobile_button_width", "addons/web/static/src/core/dialog/dialog.scss", dialog_text, "width", ".btn", breakpoint="md_down")
        _add_property_metric(metrics, evidence, chains, "dialog.modal", "full_header_height", "addons/web/static/src/core/dialog/dialog.scss", dialog_text, "height", ".modal-header", breakpoint="md_down")
        _add_property_metric(metrics, evidence, chains, "dialog.modal", "full_footer_box_shadow", "addons/web/static/src/core/dialog/dialog.scss", dialog_text, "box-shadow", ".modal-footer", breakpoint="md_down")
    if list_renderer.exists():
        list_text = read_text(list_renderer)
        _add_property_metric(metrics, evidence, chains, "list.row", "border_bottom_width", "addons/web/static/src/views/list/list_renderer.scss", list_text, "border-bottom-width", ".o_data_row")
        _add_property_metric(metrics, evidence, chains, "list.row", "selected_cell_border_bottom_width", "addons/web/static/src/views/list/list_renderer.scss", list_text, "border-bottom-width", ".o_data_row.o_data_row_selected > td", state="selected")
        _add_property_metric(metrics, evidence, chains, "list.row", "invalid_cell_background", "addons/web/static/src/views/list/list_renderer.scss", list_text, "background-color", ".o_data_row.o_selected_row > .o_data_cell.o_invalid_cell", state="invalid")
    if webclient.exists():
        webclient_text = read_text(webclient)
        _add_property_metric(metrics, evidence, chains, "button.touch", "font_size", "addons/web/static/src/webclient/webclient.scss", webclient_text, "font-size", ".btn", breakpoint="touch")
        _add_property_metric(metrics, evidence, chains, "button.touch", "padding", "addons/web/static/src/webclient/webclient.scss", webclient_text, "padding", ".btn", breakpoint="touch")
        _add_property_metric(metrics, evidence, chains, "button.base", "focus_hover_box_shadow", "addons/web/static/src/webclient/webclient.scss", webclient_text, "box-shadow", ".btn:focus:hover", state="focus_hover")
    if bootstrap_review.exists():
        review_text = read_text(bootstrap_review)
        _add_property_metric(metrics, evidence, chains, "button.base", "focus_visible_box_shadow", "addons/web/static/src/scss/bootstrap_review.scss", review_text, "box-shadow", "&:focus-visible", state="focus_visible")
    if bootstrap_review_backend.exists():
        backend_text = read_text(bootstrap_review_backend)
        _add_property_metric(metrics, evidence, chains, "button.group", "gap_margin_left", "addons/web/static/src/scss/bootstrap_review_backend.scss", backend_text, "margin-left", ".btn-group")
        _add_property_metric(metrics, evidence, chains, "button.base", "disabled_border_color", "addons/web/static/src/scss/bootstrap_review_backend.scss", backend_text, "--bs-btn-disabled-border-color", ".btn")
    if fields_scss.exists():
        fields_text = read_text(fields_scss)
        _add_property_metric(metrics, evidence, chains, "input.base", "border_bottom_width", "addons/web/static/src/views/fields/fields.scss", fields_text, "border-width", ".o_input")
        _add_property_metric(metrics, evidence, chains, "input.base", "padding", "addons/web/static/src/views/fields/fields.scss", fields_text, "padding", ".o_input")
        _add_property_metric(metrics, evidence, chains, "input.base", "background_color", "addons/web/static/src/views/fields/fields.scss", fields_text, "background-color", ".o_input")
        _add_property_metric(metrics, evidence, chains, "input.base", "focus_border_color", "addons/web/static/src/views/fields/fields.scss", fields_text, "--o-input-border-color", ".o_field_widget:focus-within", state="focus")
    if report_bootstrap.exists():
        report_bootstrap_text = read_text(report_bootstrap)
        for var_name, metric_name in (
            ("$o-default-report-font", "font_family"),
            ("$o-default-report-margins", "margin_token"),
        ):
            match = re.search(rf"{re.escape(var_name)}:\s*([^;]+);", read_text(report_scss) if report_scss.exists() else "")
            if not match:
                continue
            raw = _clean_value(match.group(1))
            _add_metric(
                metrics,
                evidence,
                chains,
                "report.layout",
                metric_name,
                raw,
                "token",
                "source_only",
                "addons/web/static/src/webclient/actions/reports/report.scss",
                _extract_lines(read_text(report_scss), var_name),
                [f"{var_name} declared in report.scss"],
            )
        for var_name, metric_name in (
            ("$container-padding-x", "padding_x"),
            ("$font-size-base", "font_size"),
            ("$border-radius-lg", "border_radius_lg"),
            ("$table-cell-padding-y", "table_cell_padding_y"),
            ("$table-cell-padding-x", "table_cell_padding_x"),
        ):
            match = re.search(rf"{re.escape(var_name)}:\s*([^;]+);", report_bootstrap_text)
            if not match:
                continue
            raw = _clean_value(match.group(1))
            _add_metric(
                metrics,
                evidence,
                chains,
                "report.page",
                metric_name,
                raw,
                "token",
                "source_only",
                "addons/web/static/src/webclient/actions/reports/bootstrap_overridden_report.scss",
                _extract_lines(report_bootstrap_text, var_name),
                [f"{var_name} declared in bootstrap_overridden_report.scss"],
            )
    if report_scss.exists():
        report_text = read_text(report_scss)
        _add_property_metric(metrics, evidence, chains, "report.layout", "padding", "addons/web/static/src/webclient/actions/reports/report.scss", report_text, "padding", ".o_body_html, .o_body_pdf.o_css_margins")
        _add_property_metric(metrics, evidence, chains, "report.layout", "header_padding_top", "addons/web/static/src/webclient/actions/reports/report.scss", report_text, "padding-top", ".header")
        _add_property_metric(metrics, evidence, chains, "report.layout", "footer_padding_bottom", "addons/web/static/src/webclient/actions/reports/report.scss", report_text, "padding-bottom", ".footer > .o_footer_content")
        _add_property_metric(metrics, evidence, chains, "report.layout", "line_height", "addons/web/static/src/webclient/actions/reports/report.scss", report_text, "line-height", "body")
        _add_property_metric(metrics, evidence, chains, "report.page", "alert_border_radius", "addons/web/static/src/webclient/actions/reports/report.scss", report_text, "border-radius", ".alert")
        _add_property_metric(metrics, evidence, chains, "report.page", "button_radius", "addons/web/static/src/webclient/actions/reports/report.scss", report_text, "border-radius", ".btn")
        _add_property_metric(metrics, evidence, chains, "report.page", "button_font_size", "addons/web/static/src/webclient/actions/reports/report.scss", report_text, "font-size", ".btn")

    if metrics:
        breakpoint_profiles.extend(
            [
                {
                    "id": stable_id("breakpoint_profile", "mobile"),
                    "name": "mobile",
                    "description": "Base/mobile styles before md breakpoint promotion.",
                },
                {
                    "id": stable_id("breakpoint_profile", "md_up"),
                    "name": "md_up",
                    "description": "Styles active at md and above.",
                },
                {
                    "id": stable_id("breakpoint_profile", "base"),
                    "name": "base",
                    "description": "Styles shared across breakpoints unless overridden.",
                },
            ]
        )
    return {
        "resolved_metrics": metrics,
        "metric_evidence": evidence,
        "style_resolution_chains": chains,
        "breakpoint_profiles": breakpoint_profiles,
    }
