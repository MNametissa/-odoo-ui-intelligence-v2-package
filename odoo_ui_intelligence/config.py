from __future__ import annotations

from collections import OrderedDict

INTERESTING_EXTENSIONS = {".xml", ".js", ".scss", ".css", ".py"}
STYLE_EXTENSIONS = {".scss", ".css"}
XML_EXTENSIONS = {".xml"}
JS_EXTENSIONS = {".js"}

STATE_PATTERNS = OrderedDict(
    [
        ("hover", [":hover", " hover", "o_hover"]),
        ("focus", [":focus", ":focus-visible", "focus-within", "o_focused"]),
        ("active", [":active", ".active", "o_active"]),
        ("selected", ["selected", "is-selected", "o_selected"]),
        ("disabled", [":disabled", "disabled", "o_disabled"]),
        ("readonly", ["readonly", "read_only", "o_readonly"]),
        ("editable", ["editable", "o_editable"]),
        ("loading", ["loading", "is-loading", "o_loading"]),
        ("empty", ["empty", "o_empty", "nocontent"]),
        ("error", ["error", "invalid", "o_error"]),
        ("success", ["success", "valid", "o_success"]),
        ("warning", ["warning", "o_warning"]),
        ("info", ["info", "o_info"]),
        ("collapsed", ["collapsed", "o_collapsed"]),
        ("expanded", ["expanded", "o_expanded", "show"]),
        ("compact", ["compact", "dense", "o_dense"]),
        ("mobile", ["mobile", "o-mobile", "@media"]),
    ]
)

COMPONENT_MARKERS = OrderedDict(
    [
        ("webclient", ["WebClient", "o_web_client", "webclient"]),
        ("action_container", ["ActionContainer", "action_container", "action-manager"]),
        ("main_components_container", ["MainComponentsContainer", "main_components_container"]),
        ("control_panel", ["o_control_panel", "control_panel", "ControlPanel"]),
        ("breadcrumb", ["breadcrumb", "breadcrumbs"]),
        ("button", ["btn", "button", "oe_stat_button", "o_form_button"]),
        ("icon_button", ["icon-button", "fa-", "oi-", "btn-icon"]),
        ("stat_button", ["oe_stat_button", "o_stat_button"]),
        ("badge", ["badge", "o_badge"]),
        ("label", ["<label", "o_form_label"]),
        ("pill_tag", ["tag", "pill", "o_tag"]),
        ("alert", ["alert", "notification", "o_notification"]),
        ("card", ["card", "o_kanban_record", "o_card"]),
        ("panel", ["panel", "o_panel", "o_setting_box"]),
        ("dropdown", ["dropdown", "o-dropdown"]),
        ("popover", ["popover"]),
        ("tooltip", ["tooltip"]),
        ("dialog", ["modal", "dialog", "o_dialog"]),
        ("input", ["<input", "<textarea", "<select", "Field", "field_widget"]),
        ("checkbox", ["checkbox"]),
        ("radio", ["radio"]),
        ("toggle", ["toggle", "switch"]),
        ("notebook_tab", ["notebook", "nav-tabs"]),
        ("list_row", ["o_list_view", "<tree", "<list", "o_data_row"]),
        ("pagination", ["pager", "pagination"]),
        ("search_control", ["searchview", "o_searchview", "o_search_panel"]),
        ("date_time_control", ["date", "datetime", "daterange", "calendar"]),
        ("statusbar", ["statusbar", "o_statusbar"]),
        ("chatter", ["chatter", "mail_thread"]),
        ("kanban_card", ["kanban", "o_kanban_record"]),
        ("activity_item", ["activity"]),
        ("menu_item", ["menu", "app_menu"]),
        ("navbar", ["navbar", "o_main_navbar", "topbar"]),
        ("systray", ["systray"]),
        ("owl_component", ["Component", "@odoo/owl"]),
    ]
)

PATTERN_DEFINITIONS = OrderedDict(
    [
        ("control_panel_pattern", ["o_control_panel", "control_panel"]),
        ("list_toolbar_pattern", ["o_list_buttons", "list_controller", "pager"]),
        ("search_filter_action_pattern", ["searchview", "filter", "groupby", "favorite"]),
        ("record_header_pattern", ["<header", "statusbar", "button_box"]),
        ("notebook_section_pattern", ["notebook", "page string"]),
        ("stat_block_pattern", ["oe_stat_button", "o_stat_button"]),
        ("kanban_card_layout_pattern", ["kanban", "o_kanban_record"]),
        ("empty_state_pattern", ["o_view_nocontent", "nocontent"]),
        ("warning_error_info_pattern", ["alert", "warning", "error", "info"]),
        ("chatter_interaction_pattern", ["chatter", "mail_thread"]),
        ("attachment_document_pattern", ["attachment", "document"]),
        ("graph_pivot_wrapper_pattern", ["graph", "pivot"]),
        ("dashboard_tile_pattern", ["board", "dashboard"]),
        ("dialog_action_layout_pattern", ["modal-footer", "dialog"]),
        ("inline_edit_pattern", ["editable", "inline"]),
        ("readonly_edit_switching_pattern", ["o_form_readonly", "o_form_editable"]),
        ("contextual_action_pattern", ["action", "dropdown-menu", "systray"]),
        ("mobile_collapse_pattern", ["collapse", "offcanvas", "@media"]),
    ]
)

CHANGE_SURFACE_DEFS = OrderedDict(
    [
        (
            "global_recolor",
            {
                "description": "Global recoloring and removal of residual Odoo color traces.",
                "keywords": ["color", "background", "border-color", "$o-", "--", "navbar", "badge", "btn"],
            },
        ),
        (
            "theme_switcher",
            {
                "description": "Runtime or build-time theme switching across backend and frontend surfaces.",
                "keywords": ["dark", "theme", "pre_variables", "assets_backend", "assets_frontend", "session"],
            },
        ),
        (
            "shell_navigation_sidebar",
            {
                "description": "Shell redesign, sidebar insertion, top navigation replacement, and systray alignment.",
                "keywords": ["navbar", "menu", "systray", "webclient", "action_container", "home_menu", "layout"],
            },
        ),
        (
            "spacing_normalization",
            {
                "description": "Normalization of spacing, density, sizing, and layout rhythm.",
                "keywords": ["margin", "padding", "gap", "spacer", "sheet", "container", "px", "rem"],
            },
        ),
        (
            "border_radius_cleanup",
            {
                "description": "Cleanup of border, radius, and shadow consistency.",
                "keywords": ["border", "radius", "box-shadow", "shadow", "outline"],
            },
        ),
        (
            "hover_focus_state_cleanup",
            {
                "description": "State harmonization for hover, focus, active, selected, disabled, and readonly/edit states.",
                "keywords": ["hover", "focus", "active", "selected", "disabled", "readonly", "editable"],
            },
        ),
        (
            "cross_app_harmonization",
            {
                "description": "Shared UI normalization across app-specific divergences and override-heavy modules.",
                "keywords": ["kanban", "form", "list", "settings", "dialog", "search", "app", "module"],
            },
        ),
        (
            "report_print_restyling",
            {
                "description": "Printed and PDF report restyling across QWeb layouts, report assets, and print-specific CSS.",
                "keywords": ["report_assets_common", "report_assets_pdf", "external_layout", "html_container", "report/", "print"],
            },
        ),
    ]
)

GLOBAL_WEB_FILES = [
    "addons/web/__manifest__.py",
    "addons/web/static/src/scss/pre_variables.scss",
    "addons/web/static/src/scss/ui.scss",
    "addons/web/static/src/webclient/navbar/navbar.scss",
]
