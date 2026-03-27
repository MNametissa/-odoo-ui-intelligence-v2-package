from odoo import http


class SampleUIController(http.Controller):
    @http.route("/sample-ui", type="http", auth="public")
    def sample_ui(self):
        return "ok"
