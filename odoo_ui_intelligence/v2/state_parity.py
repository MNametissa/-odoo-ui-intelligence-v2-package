from __future__ import annotations

from collections import defaultdict

STATE_GROUPS = {
    "shell": ["webclient", "action_container", "main_components_container", "navbar", "control_panel", "breadcrumb", "systray"],
    "surface": ["card", "dialog", "panel", "sheet", "kanban_card", "list_row"],
    "control": ["button", "input", "search_control", "date_time_control", "checkbox", "radio", "toggle"],
}

ESSENTIAL_STATES = ["default", "hover", "focus", "active", "selected", "disabled", "readonly", "editable", "mobile"]


def verify_state_parity(registry: dict, scope: str | None = None) -> dict:
    items = registry.get("component_states", [])
    by_component = defaultdict(set)
    for item in items:
        component = item.get("component_name") or item.get("component") or item.get("family") or item.get("name") or "unknown"
        state = item.get("state")
        if state:
            by_component[component].add(state)

    if scope and scope in STATE_GROUPS:
        filtered_components = {name: states for name, states in by_component.items() if any(marker in name for marker in STATE_GROUPS[scope])}
    elif scope:
        filtered_components = {name: states for name, states in by_component.items() if scope in name}
    else:
        filtered_components = dict(by_component)

    results = []
    for name, states in sorted(filtered_components.items()):
        missing = [state for state in ESSENTIAL_STATES if state != "default" and state not in states]
        severity = "low"
        if any(state in missing for state in ["hover", "focus", "active", "selected"]):
            severity = "medium"
        if any(state in missing for state in ["focus", "mobile"]):
            severity = "high"
        results.append({
            "component": name,
            "states_present": sorted(states),
            "states_missing": missing,
            "severity": severity if missing else "ok",
        })

    failing = [item for item in results if item["states_missing"]]
    return {
        "scope": scope or "all",
        "checked_components": len(results),
        "failures": failing[:80],
        "summary": {
            "ok": sum(1 for item in results if not item["states_missing"]),
            "with_gaps": len(failing),
            "high_severity": sum(1 for item in failing if item["severity"] == "high"),
        },
    }
