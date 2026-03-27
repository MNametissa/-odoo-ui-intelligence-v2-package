{
    "name": "Sample UI",
    "category": "Sales/CRM",
    "depends": ["web"],
    "data": ["views/sample_views.xml"],
    "assets": {
        "web.assets_backend": [
            "sample_ui/static/src/js/sample_component.js",
            "sample_ui/static/src/scss/sample.scss",
            "sample_ui/static/src/xml/sample_templates.xml",
        ],
        "web.report_assets_common": [
            "sample_ui/static/src/css/report_sample.css",
        ],
    },
}
