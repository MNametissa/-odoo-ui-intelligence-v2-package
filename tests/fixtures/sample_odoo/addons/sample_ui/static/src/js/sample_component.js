import { registry } from "@web/core/registry";
import { Component } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class SampleShell extends Component {
    static template = "sample_ui.NavShell";
    setup() {
        this.action = useService("action");
    }
}

registry.category("actions").add("sample_ui.shell", SampleShell);
