import { patch } from "@web/core/utils/patch";
import { SampleShell } from "sample_ui/static/src/js/sample_component";

patch(SampleShell.prototype, {
    mounted() {
        this.el.classList.add("o_patched_shell");
    },
});
