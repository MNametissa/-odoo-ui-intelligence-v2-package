import { patch } from "@web/core/utils/patch";
import { ActionContainer } from "@web/webclient/actions/action_container";
import { MainComponentsContainer } from "@web/core/main_components_container";
import { WebClient } from "@web/webclient/webclient";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { _t } from "@web/core/l10n/translation";
import { useService } from "@web/core/utils/hooks";
import { onMounted, onPatched, onWillUnmount } from "@odoo/owl";

const BODY_CLASSES = ["o_v2_shell_proof", "o_v2_shell_sidebar_ready"];
const ROOT_CLASSES = ["o_v2_shell_sidebar_ready"];
const PROOF_NOTIFICATION_CLASS = "o_v2_shell_proof_notification";

function syncViewportClasses(body, root) {
    const isDesktop = window.innerWidth >= 992;
    body.classList.toggle("o_v2_shell_desktop", isDesktop);
    body.classList.toggle("o_v2_shell_mobile", !isDesktop);
    if (root) {
        root.classList.toggle("o_v2_shell_desktop", isDesktop);
        root.classList.toggle("o_v2_shell_mobile", !isDesktop);
    }
}

function syncActionContainer(component) {
    if (!component.el) {
        return;
    }
    component.el.classList.add("o_v2_shell_action_container");
    const isDesktop = document.body.classList.contains("o_v2_shell_desktop") && !document.body.classList.contains("o_v2_shell_fullscreen");
    component.el.dataset.sidebarAware = isDesktop ? "desktop" : "stacked";
    component.el.dataset.sidebarDisabled = component.el.querySelector(":disabled") ? "true" : "false";
    const actionSurface = component.el.querySelector(".o_action");
    if (actionSurface) {
        actionSurface.classList.add("o_v2_shell_action_surface");
        actionSurface.dataset.sidebarAware = isDesktop ? "desktop" : "stacked";
    }
}

function launchProofNotification(component, options = {}) {
    if (!component.notificationService) {
        return;
    }
    component.notificationService.add(
        options.message || _t("Sidebar-aware shell notification proof is active inside the content lane."),
        {
            title: options.title || _t("Shell Proof"),
            type: options.type || "info",
            sticky: options.sticky ?? true,
            className: [PROOF_NOTIFICATION_CLASS, options.className].filter(Boolean).join(" "),
        }
    );
}

function launchProofDialog(component) {
    if (!component.dialogService) {
        return;
    }
    component.dialogService.add(ConfirmationDialog, {
        title: _t("Sidebar-Aware Overlay Proof"),
        body: _t(
            "This confirmation dialog is opened from the disposable shell proof addon to verify that dialogs stay aligned with the reserved content lane."
        ),
        confirmLabel: _t("Trigger success toast"),
        cancelLabel: _t("Close"),
        confirmClass: "btn-primary o_v2_shell_proof_dialog_confirm",
        confirm: () => {
            launchProofNotification(component, {
                title: _t("Dialog Confirmed"),
                message: _t("The proof dialog closed successfully inside the sidebar-aware shell."),
                type: "success",
            });
        },
    });
}

function handleShellProofHotkeys(component, event) {
    if (!event.altKey || !event.shiftKey) {
        return;
    }
    if (event.code === "KeyD") {
        event.preventDefault();
        launchProofDialog(component);
        return;
    }
    if (event.code === "KeyN") {
        event.preventDefault();
        launchProofNotification(component);
    }
}

function wireShellProofControls(component) {
    const root = document.body.querySelector(".o_v2_shell_sidebar_panel");
    if (!root) {
        return;
    }
    for (const button of root.querySelectorAll(".o_v2_shell_proof_button")) {
        button.onclick = () => {
            if (button.dataset.proofAction === "dialog") {
                launchProofDialog(component);
            } else if (button.dataset.proofAction === "notification") {
                launchProofNotification(component);
            }
        };
    }
}

function syncMainComponentsContainer(component) {
    if (!component.el) {
        return;
    }
    component.el.classList.add("o_v2_shell_main_components_container");
    component.el.setAttribute("data-sidebar-ready", "true");
    const isDesktop = document.body.classList.contains("o_v2_shell_desktop") && !document.body.classList.contains("o_v2_shell_fullscreen");
    const contentLane = document.body.querySelector(".o_v2_shell_content_lane");
    if (contentLane && component.el.parentElement !== contentLane) {
        contentLane.append(component.el);
    }
    component.el.dataset.sidebarAware = isDesktop ? "desktop" : "stacked";
    component.el.dataset.sidebarReadonly = component.el.querySelector("[readonly], .o_readonly") ? "true" : "false";
    component.el.dataset.overlayState = component.el.querySelector(".o_overlay_container, .o-overlay-container, .o_dialog, .o_notification")
        ? "active"
        : "idle";
    component.el.dataset.notificationState = component.el.querySelector(".o_notification_manager .o_notification")
        ? "active"
        : "idle";
    component.el.dataset.dialogState = component.el.querySelector(".o_dialog .modal-content") ? "active" : "idle";
    if (isDesktop) {
        component.el.style.position = "absolute";
        component.el.style.inset = "0";
        component.el.style.width = "100%";
        component.el.style.height = "100%";
        component.el.style.minWidth = "0";
        component.el.style.minHeight = "0";
        component.el.style.pointerEvents = "none";
    } else {
        component.el.style.removeProperty("position");
        component.el.style.removeProperty("inset");
        component.el.style.removeProperty("width");
        component.el.style.removeProperty("height");
        component.el.style.removeProperty("min-width");
        component.el.style.removeProperty("min-height");
        component.el.style.removeProperty("pointer-events");
    }
}

function syncShellProofState(component) {
    const body = document.body;
    const root = body.querySelector(".o_web_client");
    for (const className of BODY_CLASSES) {
        body.classList.add(className);
    }
    body.classList.toggle("o_v2_shell_fullscreen", Boolean(component.state?.fullscreen));
    body.style.setProperty(
        "--o-v2-shell-navbar-offset",
        component.state?.fullscreen ? "0px" : "var(--o-v2-shell-navbar-height)"
    );
    if (root) {
        for (const className of ROOT_CLASSES) {
            root.classList.add(className);
        }
        root.classList.toggle("o_v2_shell_fullscreen", Boolean(component.state?.fullscreen));
    }
    syncViewportClasses(body, root);
    const isDesktop = body.classList.contains("o_v2_shell_desktop") && !body.classList.contains("o_v2_shell_fullscreen");
    body.dataset.v2ShellLayout = body.classList.contains("o_v2_shell_fullscreen")
        ? "fullscreen"
        : isDesktop
          ? "desktop-reflow"
          : "mobile-stack";
    const workspace = body.querySelector(".o_v2_shell_workspace");
    const contentLane = body.querySelector(".o_v2_shell_content_lane");
    const actionContainer = body.querySelector(".o_action_manager");
    const mainComponentsContainer = body.querySelector(".o-main-components-container");
    const sidebar = body.querySelector(".o_v2_shell_sidebar");
    if (workspace) {
        workspace.dataset.sidebarLayout = isDesktop ? "desktop-reflow" : "stacked";
    }
    if (contentLane) {
        contentLane.dataset.sidebarLayout = isDesktop ? "desktop-reflow" : "stacked";
    }
    if (actionContainer) {
        actionContainer.classList.add("o_v2_shell_action_container");
        actionContainer.dataset.sidebarAware = isDesktop ? "desktop" : "stacked";
    }
    if (mainComponentsContainer) {
        mainComponentsContainer.classList.add("o_v2_shell_main_components_container");
        mainComponentsContainer.setAttribute("data-sidebar-ready", "true");
        mainComponentsContainer.dataset.sidebarAware = isDesktop ? "desktop" : "stacked";
        mainComponentsContainer.dataset.overlayState = mainComponentsContainer.querySelector(".o_overlay_container, .o-overlay-container, .o_dialog, .o_notification")
            ? "active"
            : "idle";
        mainComponentsContainer.dataset.notificationState = mainComponentsContainer.querySelector(".o_notification_manager .o_notification")
            ? "active"
            : "idle";
        mainComponentsContainer.dataset.dialogState = mainComponentsContainer.querySelector(".o_dialog .modal-content")
            ? "active"
            : "idle";
    }
    if (sidebar) {
        sidebar.dataset.sidebarLayout = isDesktop ? "desktop-reflow" : "stacked";
    }
    body.dataset.v2ShellSecondaryState =
        body.querySelector(".o_v2_shell_main_components_container[data-overlay-state='active']") ||
        body.querySelector(".o_v2_shell_main_components_container[data-notification-state='active']") ||
        body.querySelector(".o_v2_shell_main_components_container[data-dialog-state='active']")
            ? "active"
            : "idle";
}

function cleanupShellProofState() {
    const body = document.body;
    const root = body.querySelector(".o_web_client");
    for (const className of BODY_CLASSES) {
        body.classList.remove(className);
    }
    body.classList.remove("o_v2_shell_fullscreen");
    body.classList.remove("o_v2_shell_desktop", "o_v2_shell_mobile");
    body.style.removeProperty("--o-v2-shell-navbar-offset");
    body.style.removeProperty("--o-v2-shell-sidebar-reserved-width");
    delete body.dataset.v2ShellLayout;
    delete body.dataset.v2ShellSecondaryState;
    if (root) {
        for (const className of ROOT_CLASSES) {
            root.classList.remove(className);
        }
        root.classList.remove("o_v2_shell_fullscreen");
        root.classList.remove("o_v2_shell_desktop", "o_v2_shell_mobile");
    }
}

patch(WebClient.prototype, {
    setup() {
        super.setup(...arguments);
        this.dialogService = useService("dialog");
        this.notificationService = useService("notification");
        this._v2ShellProofKeyHandler = (event) => handleShellProofHotkeys(this, event);
        onMounted(() => {
            window.addEventListener("keydown", this._v2ShellProofKeyHandler);
            syncShellProofState(this);
            wireShellProofControls(this);
        });
        onPatched(() => {
            syncShellProofState(this);
            wireShellProofControls(this);
        });
        onWillUnmount(() => {
            window.removeEventListener("keydown", this._v2ShellProofKeyHandler);
            cleanupShellProofState();
        });
    },
});

patch(ActionContainer.prototype, {
    setup() {
        super.setup(...arguments);
        onMounted(() => syncActionContainer(this));
        onPatched(() => syncActionContainer(this));
    },
});

patch(MainComponentsContainer.prototype, {
    setup() {
        super.setup(...arguments);
        onMounted(() => syncMainComponentsContainer(this));
        onPatched(() => syncMainComponentsContainer(this));
    },
});
