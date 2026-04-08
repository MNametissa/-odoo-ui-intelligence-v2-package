{
    "name": "Odoo UI Shell Proof",
    "summary": "Disposable shell proof for navbar demotion and breadcrumb decoupling.",
    "version": "19.0.1.0.0",
    "category": "Hidden",
    "license": "LGPL-3",
    "author": "Codex",
    "depends": ["web"],
    "installable": True,
    "assets": {
        "web.assets_backend": [
            "odoo_ui_shell_proof/static/src/js/webclient_shell_proof.js",
            "odoo_ui_shell_proof/static/src/scss/shell_proof.scss",
            "odoo_ui_shell_proof/static/src/xml/shell_proof.xml",
        ],
    },
}
