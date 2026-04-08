from __future__ import annotations

import json
from pathlib import Path


DEFAULT_STYLE_PROPS = [
    "height",
    "width",
    "min-height",
    "min-width",
    "margin-top",
    "margin-right",
    "margin-bottom",
    "margin-left",
    "padding",
    "padding-top",
    "padding-right",
    "padding-bottom",
    "padding-left",
    "border-radius",
    "border-top-left-radius",
    "border-top-right-radius",
    "border-color",
    "border-width",
    "background-color",
    "color",
    "border-bottom-color",
    "border-bottom-width",
    "font-size",
    "font-weight",
    "font-family",
    "line-height",
    "box-shadow",
    "position",
    "display",
    "gap",
    "text-align",
    "justify-content",
    "align-items",
    "overflow",
    "overflow-y",
    "opacity",
]

DEFAULT_APPS_MENU_SELECTORS = [
    ".o_navbar_apps_menu button",
    ".o_app_menu .dropdown-toggle",
    ".o-menu-toggle",
    ".o_menu_brand",
]

SURFACE_SELECTOR_SETS = {
    "shell": [
        ".o_main_navbar",
        ".o_menu_brand",
        ".o_navbar_apps_menu",
        ".o-dropdown--menu",
        ".o_control_panel",
        ".o_action_manager",
        ".o_web_client",
    ],
    "dialogs": [
        ".o_dialog",
        ".modal .modal-content",
        ".modal .modal-header",
        ".modal .modal-footer",
        ".modal .btn",
        ".o_dialog .modal-content",
        ".o_command_palette",
        ".o_command_palette_search input",
    ],
    "cards": [
        ".o_form_view .o_form_sheet_bg > .o_form_sheet",
        ".o_form_view .o_form_sheet",
        ".o_kanban_renderer .o_kanban_record",
        ".o_kanban_record",
        ".product-card",
    ],
    "buttons": [
        ".btn",
        ".btn-primary",
        ".btn-secondary",
        ".o_cp_buttons .btn",
        ".o_form_button_edit",
    ],
    "inputs": [
        ".o_input",
        "input.form-control",
        ".form-control",
        ".o_searchview input",
        ".o_field_widget input",
    ],
    "lists": [
        ".o_list_renderer .o_data_row",
        ".o_list_renderer td",
        ".o_list_renderer th",
        ".o_list_renderer .o_list_table",
    ],
    "reports": [
        ".o_report_layout",
        ".o_body_html",
        ".o_body_pdf",
        ".page",
        ".article",
    ],
    "secondary_shell": [
        ".o_v2_shell_sidebar",
        ".o_v2_shell_proof_button",
        ".o_v2_shell_main_components_container",
        ".o_notification_manager",
        ".o_notification",
        ".o_notification_close",
        ".o-overlay-container",
        ".o-overlay-item",
        ".o_dialog",
        ".modal",
        ".modal-dialog",
        ".modal-content",
        ".modal-header",
        ".modal-footer",
        ".o_searchview_dropdown_toggler",
        ".o_search_bar_menu",
    ],
}

DEFAULT_ODOO_SELECTORS = list(dict.fromkeys(SURFACE_SELECTOR_SETS["shell"]))

RESPONSIVE_PROFILES = {
    "phone_portrait": {
        "viewport": {"width": 390, "height": 844},
        "is_mobile": True,
        "has_touch": True,
        "device_scale_factor": 3,
    },
    "phone_landscape": {
        "viewport": {"width": 844, "height": 390},
        "is_mobile": True,
        "has_touch": True,
        "device_scale_factor": 3,
    },
    "tablet_portrait": {
        "viewport": {"width": 768, "height": 1024},
        "is_mobile": True,
        "has_touch": True,
        "device_scale_factor": 2,
    },
    "tablet_landscape": {
        "viewport": {"width": 1024, "height": 768},
        "is_mobile": True,
        "has_touch": True,
        "device_scale_factor": 2,
    },
    "laptop": {
        "viewport": {"width": 1366, "height": 768},
        "is_mobile": False,
        "has_touch": False,
        "device_scale_factor": 1,
    },
    "desktop": {
        "viewport": {"width": 1440, "height": 1024},
        "is_mobile": False,
        "has_touch": False,
        "device_scale_factor": 1,
    },
    "wide": {
        "viewport": {"width": 1920, "height": 1080},
        "is_mobile": False,
        "has_touch": False,
        "device_scale_factor": 1,
    },
}

JS_COMPUTED_STYLES = """(el, props) => {
    const computed = window.getComputedStyle(el);
    const out = {};
    for (const prop of props) {
        out[prop] = computed.getPropertyValue(prop);
    }
    return out;
}"""

JS_VISIBLE_NAV = """
() => Array.from(document.querySelectorAll('[class*="navbar"], [class*="menu"], [class*="systray"]'))
  .filter((el) => el.offsetParent === null ? false : true)
  .slice(0, 60)
  .map((el) => ({
      tag: el.tagName,
      classes: el.className,
      text: (el.textContent || '').trim().slice(0, 120),
  }))
"""

JS_ACTIVE_ELEMENT = """
() => {
    const el = document.activeElement;
    if (!el) {
        return null;
    }
    return {
        tag: el.tagName,
        id: el.id || "",
        classes: el.className || "",
        name: el.getAttribute("name") || "",
        role: el.getAttribute("role") || "",
        ariaLabel: el.getAttribute("aria-label") || "",
        text: (el.textContent || "").trim().slice(0, 120),
    };
}
"""


def normalize_style_props(raw_props: list[str] | None = None) -> list[str]:
    if not raw_props:
        return list(DEFAULT_STYLE_PROPS)
    cleaned: list[str] = []
    seen: set[str] = set()
    for item in raw_props:
        prop = item.strip()
        if not prop or prop in seen:
            continue
        seen.add(prop)
        cleaned.append(prop)
    return cleaned or list(DEFAULT_STYLE_PROPS)


def resolve_target_url(url: str) -> str:
    if "://" not in url and Path(url).exists():
        return Path(url).resolve().as_uri()
    return url


def build_odoo_login_url(base_url: str, database: str | None = None) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/web/login") or base.endswith("/web/login/"):
        return f"{base}?db={database}" if database and "db=" not in base else base
    if base.endswith("/odoo") or base.endswith("/web"):
        return f"{base_url.rstrip('/')}/login?db={database}" if database else f"{base_url.rstrip('/')}/login"
    return f"{base}/web/login?db={database}" if database else f"{base}/web/login"


def build_odoo_target_url(base_url: str, path_hint: str | None = None) -> str | None:
    if not path_hint:
        return None
    base = base_url.rstrip("/")
    cleaned = path_hint.strip()
    if not cleaned:
        return None
    if cleaned.startswith("http://") or cleaned.startswith("https://"):
        return cleaned
    if not cleaned.startswith("/"):
        cleaned = f"/{cleaned}"
    return f"{base}{cleaned}"


def list_responsive_profiles() -> list[str]:
    return list(RESPONSIVE_PROFILES.keys())


def list_surface_sets() -> list[str]:
    return list(SURFACE_SELECTOR_SETS.keys())


def normalize_surface_sets(surface_sets: list[str] | None = None) -> list[str]:
    if not surface_sets:
        return ["shell"]
    normalized = []
    seen = set()
    for surface_set in surface_sets:
        name = surface_set.strip()
        if not name or name in seen:
            continue
        if name not in SURFACE_SELECTOR_SETS:
            raise ValueError(f"unknown_surface_set:{name}")
        seen.add(name)
        normalized.append(name)
    return normalized or ["shell"]


def build_probe_selectors(surface_sets: list[str] | None = None, selectors: list[str] | None = None) -> list[str]:
    ordered = []
    seen = set()
    normalized_surface_sets = normalize_surface_sets(surface_sets) if surface_sets is not None or not selectors else []
    for surface_set in normalized_surface_sets:
        for selector in SURFACE_SELECTOR_SETS[surface_set]:
            if selector in seen:
                continue
            seen.add(selector)
            ordered.append(selector)
    for selector in selectors or []:
        cleaned = selector.strip()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        ordered.append(cleaned)
    return ordered or list(DEFAULT_ODOO_SELECTORS)


def parse_probe_actions(actions: list[str] | None = None) -> list[dict]:
    parsed_actions: list[dict] = []
    for raw_action in actions or []:
        cleaned = raw_action.strip()
        if not cleaned:
            continue
        if ":" not in cleaned:
            raise ValueError(f"invalid_probe_action:{cleaned}")
        kind, payload = cleaned.split(":", 1)
        kind = kind.strip().lower()
        payload = payload.strip()
        if kind not in {"click", "hover", "wait", "press", "fill", "sleep"} or not payload:
            raise ValueError(f"invalid_probe_action:{cleaned}")
        if kind == "fill":
            if "=" not in payload:
                raise ValueError(f"invalid_probe_action:{cleaned}")
            selector, value = payload.rsplit("=", 1)
            selector = selector.strip()
            if not selector:
                raise ValueError(f"invalid_probe_action:{cleaned}")
            parsed_actions.append({"kind": kind, "selector": selector, "value": value})
            continue
        if kind == "sleep":
            try:
                milliseconds = int(payload)
            except ValueError as exc:
                raise ValueError(f"invalid_probe_action:{cleaned}") from exc
            if milliseconds < 0:
                raise ValueError(f"invalid_probe_action:{cleaned}")
            parsed_actions.append({"kind": kind, "milliseconds": milliseconds})
            continue
        key = "selector" if kind in {"click", "hover", "wait"} else "value"
        parsed_actions.append({"kind": kind, key: payload})
    return parsed_actions


def normalize_responsive_profiles(profiles: list[str] | None = None) -> list[str]:
    if not profiles:
        return list_responsive_profiles()
    normalized = []
    seen = set()
    for profile in profiles:
        name = profile.strip()
        if not name or name in seen:
            continue
        if name not in RESPONSIVE_PROFILES:
            raise ValueError(f"unknown_responsive_profile:{name}")
        seen.add(name)
        normalized.append(name)
    return normalized


def parse_viewport_spec(spec: str) -> tuple[int, int]:
    cleaned = spec.strip().lower()
    if "x" not in cleaned:
        raise ValueError(f"invalid_viewport_spec:{spec}")
    width_text, height_text = cleaned.split("x", 1)
    try:
        width = int(width_text)
        height = int(height_text)
    except ValueError as exc:
        raise ValueError(f"invalid_viewport_spec:{spec}") from exc
    if width <= 0 or height <= 0:
        raise ValueError(f"invalid_viewport_spec:{spec}")
    return width, height


def infer_responsive_profile(width: int, height: int) -> dict:
    if width <= 480:
        return {
            "viewport": {"width": width, "height": height},
            "is_mobile": True,
            "has_touch": True,
            "device_scale_factor": 3,
        }
    if width <= 1024:
        return {
            "viewport": {"width": width, "height": height},
            "is_mobile": True,
            "has_touch": True,
            "device_scale_factor": 2,
        }
    return {
        "viewport": {"width": width, "height": height},
        "is_mobile": False,
        "has_touch": False,
        "device_scale_factor": 1,
    }


def build_responsive_configs(profiles: list[str] | None = None, viewport_specs: list[str] | None = None) -> list[dict]:
    configs = []
    if profiles is None:
        normalized_profiles = [] if viewport_specs else list_responsive_profiles()
    else:
        normalized_profiles = normalize_responsive_profiles(profiles)
    for profile_name in normalized_profiles:
        configs.append({"name": profile_name, **RESPONSIVE_PROFILES[profile_name]})
    for spec in viewport_specs or []:
        width, height = parse_viewport_spec(spec)
        configs.append({"name": f"custom_{width}x{height}", **infer_responsive_profile(width, height)})
    return configs


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2))


def _collect_selector_results(page, selectors: list[str], style_props: list[str]) -> list[dict]:
    results = []
    for selector in selectors:
        locator = page.locator(selector).first
        count = page.locator(selector).count()
        if count == 0:
            results.append({"selector": selector, "found": False, "styles": {}})
            continue
        styles = locator.evaluate(JS_COMPUTED_STYLES, style_props)
        results.append({"selector": selector, "found": True, "styles": styles})
    return results


def _selector_results_to_map(results: list[dict]) -> dict[str, dict]:
    return {item["selector"]: item for item in results}


def summarize_responsive_matrix(profile_payloads: list[dict], baseline_profile: str = "desktop") -> dict:
    by_name = {item["profile"]: item for item in profile_payloads}
    baseline = by_name.get(baseline_profile)
    if baseline is None:
        baseline = profile_payloads[0] if profile_payloads else None
    if baseline is None:
        return {"baseline_profile": baseline_profile, "diffs": [], "profiles": []}

    baseline_map = _selector_results_to_map(baseline["selectors"])
    diffs = []
    for payload in profile_payloads:
        current_map = _selector_results_to_map(payload["selectors"])
        selector_diffs = []
        for selector, baseline_item in baseline_map.items():
            current_item = current_map.get(selector)
            if not current_item:
                selector_diffs.append({"selector": selector, "issue": "missing_in_profile"})
                continue
            if not baseline_item.get("found") and not current_item.get("found"):
                continue
            if baseline_item.get("found") != current_item.get("found"):
                selector_diffs.append(
                    {
                        "selector": selector,
                        "issue": "presence_changed",
                        "baseline_found": baseline_item.get("found"),
                        "profile_found": current_item.get("found"),
                    }
                )
                continue
            for prop, baseline_value in baseline_item.get("styles", {}).items():
                current_value = current_item.get("styles", {}).get(prop)
                if current_value != baseline_value:
                    selector_diffs.append(
                        {
                            "selector": selector,
                            "property": prop,
                            "baseline": baseline_value,
                            "profile": current_value,
                        }
                    )
        diffs.append({"profile": payload["profile"], "changes": selector_diffs})
    return {
        "baseline_profile": baseline["profile"],
        "profiles": [payload["profile"] for payload in profile_payloads],
        "diffs": diffs,
    }


def _run_probe_actions(page, actions: list[dict]) -> None:
    for action in actions:
        kind = action["kind"]
        if kind == "click":
            page.locator(action["selector"]).first.click()
        elif kind == "hover":
            page.locator(action["selector"]).first.hover()
        elif kind == "wait":
            page.wait_for_selector(action["selector"], timeout=30000)
        elif kind == "press":
            page.keyboard.press(action["value"])
        elif kind == "fill":
            page.locator(action["selector"]).first.fill(action["value"])
        elif kind == "sleep":
            page.wait_for_timeout(action["milliseconds"])
    if actions:
        page.wait_for_timeout(600)


def _capture_odoo_session(
    page,
    login_url: str,
    target_url: str | None,
    login: str,
    password: str,
    selectors: list[str],
    style_props: list[str],
    artifact_dir: Path | None = None,
    open_apps_menu: bool = True,
    surface_sets: list[str] | None = None,
    wait_for_selector: str | None = None,
    actions: list[dict] | None = None,
) -> dict:
    page.goto(login_url, wait_until="domcontentloaded")
    page.wait_for_selector("input[name='login']", timeout=30000)
    if artifact_dir:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(artifact_dir / "login.png"), full_page=True)
    page.fill("input[name='login']", login)
    page.fill("input[name='password']", password)
    page.click("button[type='submit']")
    page.wait_for_selector(".o_main_navbar", timeout=30000)
    page.wait_for_timeout(1500)
    if target_url:
        page.goto(target_url, wait_until="domcontentloaded")
        if wait_for_selector:
            page.wait_for_selector(wait_for_selector, timeout=30000)
        else:
            page.wait_for_timeout(1200)
    opened_selector = None
    if open_apps_menu:
        for selector in DEFAULT_APPS_MENU_SELECTORS:
            try:
                locator = page.locator(selector)
                if locator.count() > 0:
                    locator.first.click()
                    page.wait_for_timeout(1000)
                    opened_selector = selector
                    break
            except Exception:
                continue
    parsed_actions = actions or []
    _run_probe_actions(page, parsed_actions)
    if artifact_dir:
        page.screenshot(path=str(artifact_dir / "webclient.png"), full_page=True)
    if artifact_dir:
        page.screenshot(path=str(artifact_dir / "apps_menu.png"), full_page=True)

    results = _collect_selector_results(page, selectors, style_props)
    payload = {
        "final_url": page.url,
        "selectors": results,
        "visible_nav_nodes": page.evaluate(JS_VISIBLE_NAV),
        "active_element": page.evaluate(JS_ACTIVE_ELEMENT),
        "apps_menu_opened_by": opened_selector,
        "surface_sets": surface_sets or ["shell"],
        "path_hint": target_url,
        "wait_for_selector": wait_for_selector,
        "actions": parsed_actions,
        "artifacts": {
            "login_screenshot": str(artifact_dir / "login.png") if artifact_dir else None,
            "webclient_screenshot": str(artifact_dir / "webclient.png") if artifact_dir else None,
            "apps_menu_screenshot": str(artifact_dir / "apps_menu.png") if artifact_dir else None,
            "runtime_proof_json": str(artifact_dir / "runtime-proof.json") if artifact_dir else None,
        },
    }
    if artifact_dir:
        _write_json(artifact_dir / "runtime-proof.json", payload)
    return payload


def probe_runtime(url: str, selectors: list[str], style_props: list[str], viewport: tuple[int, int] = (1440, 1024)) -> dict:
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        return {
            "available": False,
            "error": f"playwright_not_available:{type(exc).__name__}",
            "results": [],
        }

    target_url = resolve_target_url(url)
    style_props = normalize_style_props(style_props)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": viewport[0], "height": viewport[1]})
        page.goto(target_url, wait_until="domcontentloaded")
        results = _collect_selector_results(page, selectors, style_props)
        browser.close()
    return {
        "available": True,
        "url": target_url,
        "viewport": {"width": viewport[0], "height": viewport[1]},
        "results": results,
    }


def probe_odoo_runtime(
    base_url: str,
    login: str,
    password: str,
    selectors: list[str] | None = None,
    surface_sets: list[str] | None = None,
    style_props: list[str] | None = None,
    database: str | None = None,
    viewport: tuple[int, int] = (1440, 1024),
    artifact_dir: str | None = None,
    open_apps_menu: bool = True,
    path_hint: str | None = None,
    wait_for_selector: str | None = None,
    actions: list[str] | None = None,
) -> dict:
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        return {
            "available": False,
            "error": f"playwright_not_available:{type(exc).__name__}",
            "results": [],
        }

    login_url = build_odoo_login_url(base_url, database=database)
    target_url = build_odoo_target_url(base_url, path_hint=path_hint)
    style_props = normalize_style_props(style_props)
    surface_sets = normalize_surface_sets(surface_sets)
    selectors = build_probe_selectors(surface_sets=surface_sets, selectors=selectors)
    parsed_actions = parse_probe_actions(actions)
    outdir = Path(artifact_dir).resolve() if artifact_dir else None

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": viewport[0], "height": viewport[1]})
        session_payload = _capture_odoo_session(
            page,
            login_url=login_url,
            target_url=target_url,
            login=login,
            password=password,
            selectors=selectors,
            style_props=style_props,
            artifact_dir=outdir,
            open_apps_menu=open_apps_menu,
            surface_sets=surface_sets,
            wait_for_selector=wait_for_selector,
            actions=parsed_actions,
        )
        payload = {
            "available": True,
            "base_url": base_url,
            "login_url": login_url,
            "target_url": target_url,
            "database": database,
            "viewport": {"width": viewport[0], "height": viewport[1]},
            **session_payload,
        }
        if outdir:
            _write_json(outdir / "runtime-proof.json", payload)
        browser.close()
    return payload


def probe_odoo_responsive_matrix(
    base_url: str,
    login: str,
    password: str,
    selectors: list[str] | None = None,
    surface_sets: list[str] | None = None,
    style_props: list[str] | None = None,
    database: str | None = None,
    profiles: list[str] | None = None,
    viewport_specs: list[str] | None = None,
    artifact_dir: str | None = None,
    open_apps_menu: bool = True,
    path_hint: str | None = None,
    wait_for_selector: str | None = None,
    actions: list[str] | None = None,
) -> dict:
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        return {
            "available": False,
            "error": f"playwright_not_available:{type(exc).__name__}",
            "profiles": [],
        }

    login_url = build_odoo_login_url(base_url, database=database)
    target_url = build_odoo_target_url(base_url, path_hint=path_hint)
    style_props = normalize_style_props(style_props)
    surface_sets = normalize_surface_sets(surface_sets)
    selectors = build_probe_selectors(surface_sets=surface_sets, selectors=selectors)
    parsed_actions = parse_probe_actions(actions)
    profile_configs = build_responsive_configs(profiles=profiles, viewport_specs=viewport_specs)
    outdir = Path(artifact_dir).resolve() if artifact_dir else None
    profile_payloads = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        for profile in profile_configs:
            profile_name = profile["name"]
            context = browser.new_context(
                viewport=profile["viewport"],
                is_mobile=profile["is_mobile"],
                has_touch=profile["has_touch"],
                device_scale_factor=profile["device_scale_factor"],
            )
            page = context.new_page()
            profile_dir = outdir / profile_name if outdir else None
            session_payload = _capture_odoo_session(
                page,
                login_url=login_url,
                target_url=target_url,
                login=login,
                password=password,
                selectors=selectors,
                style_props=style_props,
                artifact_dir=profile_dir,
                open_apps_menu=open_apps_menu,
                surface_sets=surface_sets,
                wait_for_selector=wait_for_selector,
                actions=parsed_actions,
            )
            profile_payload = {
                "profile": profile_name,
                "viewport": profile["viewport"],
                "is_mobile": profile["is_mobile"],
                "has_touch": profile["has_touch"],
                "target_url": target_url,
                **session_payload,
            }
            if profile_dir:
                _write_json(profile_dir / "runtime-proof.json", profile_payload)
            profile_payloads.append(profile_payload)
            context.close()
        browser.close()

    summary = summarize_responsive_matrix(profile_payloads, baseline_profile="desktop")
    payload = {
        "available": True,
        "base_url": base_url,
        "login_url": login_url,
        "target_url": target_url,
        "database": database,
        "profiles": profile_payloads,
        "summary": summary,
        "artifacts_root": str(outdir) if outdir else None,
    }
    if outdir:
        _write_json(outdir / "responsive-matrix.json", payload)
    return payload
