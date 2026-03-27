{
    "name": "Sample UI Extension",
    "category": "Sales/CRM",
    "depends": ["sample_ui", "web"],
    "data": ["views/sample_ui_ext_views.xml"],
    "assets": {
        "web.assets_backend": [
            "sample_ui_ext/static/src/js/patch.js",
            "sample_ui_ext/static/src/scss/overrides.scss",
        ],
    },
}
