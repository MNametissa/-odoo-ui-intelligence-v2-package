from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .pipeline import run_scan, sync_runtime_registry
from .install import doctor, install_embedded_runtime
from .query_engine import answer_query, load_registry, resolve_style, search_uupm_references, what_breaks
from .runtime_probe import (
    list_surface_sets,
    list_responsive_profiles,
    probe_odoo_responsive_matrix,
    probe_odoo_runtime,
    probe_runtime,
)
from .schema import validate_registry
from .utils import read_text
from .v2 import load_v2_artifacts, build_v2_artifacts, graph_impact, plan_change, find_residue, verify_state_parity, build_token_bridge


def _default_root() -> Path:
    return Path(__file__).resolve().parents[1]


def cmd_scan(args) -> int:
    output_root = _default_root()
    registry = run_scan(
        Path(args.source).resolve(),
        output_root,
        Path(args.comparative).resolve() if args.comparative else None,
        module_filter=args.module,
    )
    print(
        f"scanned modules={len(registry['modules'])} files={len(registry['files'])} "
        f"views={len(registry['views'])} templates={len(registry['templates'])} "
        f"resolved_metrics={len(registry['resolved_metrics'])} uupm_refs={len(registry['uupm_references'])}"
    )
    return 0


def cmd_rescan_module(args) -> int:
    return cmd_scan(args)


def cmd_validate(args) -> int:
    output_root = _default_root()
    registry_path = output_root / "registry" / "generated" / "registry.json"
    if not registry_path.exists():
        print("registry_not_found", file=sys.stderr)
        return 1
    registry = json.loads(read_text(registry_path))
    errors = validate_registry(registry)
    if errors:
        for error in errors:
            print(error)
        return 1
    print("registry_valid")
    return 0


def _load_generated_registry() -> dict:
    return load_registry(_default_root())


def _sync_runtime_if_possible() -> None:
    registry_path = _default_root() / "registry" / "generated" / "registry.json"
    if registry_path.exists():
        sync_runtime_registry(_default_root())


def cmd_query(args) -> int:
    print(json.dumps(answer_query(_load_generated_registry(), args.question), indent=2, ensure_ascii=False))
    return 0


def cmd_resolve_style(args) -> int:
    print(json.dumps(resolve_style(_load_generated_registry(), family=args.family, metric=args.metric), indent=2, ensure_ascii=False))
    return 0


def cmd_what_breaks(args) -> int:
    print(json.dumps(what_breaks(_load_generated_registry(), args.surface), indent=2, ensure_ascii=False))
    return 0


def cmd_coverage(args) -> int:
    registry = _load_generated_registry()
    print(json.dumps(registry["meta"].get("coverage_detail", {}), indent=2, ensure_ascii=False))
    return 0


def cmd_uupm_search(args) -> int:
    print(json.dumps(search_uupm_references(_load_generated_registry(), args.query, limit=args.limit), indent=2, ensure_ascii=False))
    return 0


def cmd_install(args) -> int:
    print(json.dumps(install_embedded_runtime(_default_root()), indent=2, ensure_ascii=False))
    return 0


def cmd_doctor(args) -> int:
    print(json.dumps(doctor(_default_root()), indent=2, ensure_ascii=False))
    return 0


def cmd_probe_runtime(args) -> int:
    props = args.props.split(",") if args.props else ["height", "padding-top", "padding-bottom", "border-radius", "background-color"]
    payload = probe_runtime(args.url, selectors=args.selector, style_props=[item.strip() for item in props if item.strip()], viewport=(args.width, args.height))
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_probe_odoo(args) -> int:
    props = args.props.split(",") if args.props else None
    payload = probe_odoo_runtime(
        args.base_url,
        login=args.login,
        password=args.password,
        database=args.database,
        selectors=args.selector,
        surface_sets=args.surface_set,
        style_props=[item.strip() for item in props if item.strip()] if props else None,
        viewport=(args.width, args.height),
        artifact_dir=args.artifact_dir,
        open_apps_menu=not args.no_open_apps_menu,
        path_hint=args.path,
        wait_for_selector=args.wait_for_selector,
        actions=args.action,
    )
    if payload.get("available") and args.artifact_dir:
        _sync_runtime_if_possible()
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_probe_odoo_responsive(args) -> int:
    props = args.props.split(",") if args.props else None
    profiles = args.profile
    if not profiles and not args.viewport:
        profiles = list_responsive_profiles()
    payload = probe_odoo_responsive_matrix(
        args.base_url,
        login=args.login,
        password=args.password,
        database=args.database,
        selectors=args.selector,
        surface_sets=args.surface_set,
        style_props=[item.strip() for item in props if item.strip()] if props else None,
        profiles=profiles,
        viewport_specs=args.viewport,
        artifact_dir=args.artifact_dir,
        open_apps_menu=not args.no_open_apps_menu,
        path_hint=args.path,
        wait_for_selector=args.wait_for_selector,
        actions=args.action,
    )
    if payload.get("available") and args.artifact_dir:
        _sync_runtime_if_possible()
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0




def cmd_build_v2(args) -> int:
    root = _default_root()
    registry = _load_generated_registry()
    artifacts = build_v2_artifacts(root, registry)
    print(json.dumps({
        "summary": load_v2_artifacts(root).get("summary", {}),
        "artifact_keys": sorted(artifacts.keys()),
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_graph_impact(args) -> int:
    root = _default_root()
    artifacts = load_v2_artifacts(root)
    graph = artifacts.get("source_graph") or build_v2_artifacts(root, _load_generated_registry())["source_graph"]
    print(json.dumps(graph_impact(graph, args.target, depth=args.depth, limit=args.limit), indent=2, ensure_ascii=False))
    return 0


def cmd_plan_change(args) -> int:
    root = _default_root()
    registry = _load_generated_registry()
    artifacts = load_v2_artifacts(root)
    if not artifacts:
        artifacts = build_v2_artifacts(root, registry)
    print(json.dumps(plan_change(registry, artifacts["source_graph"], artifacts["semantic_anatomy"], args.request), indent=2, ensure_ascii=False))
    return 0


def cmd_find_residue(args) -> int:
    print(json.dumps(find_residue(_load_generated_registry(), args.request), indent=2, ensure_ascii=False))
    return 0


def cmd_verify_state_parity(args) -> int:
    print(json.dumps(verify_state_parity(_load_generated_registry(), scope=args.scope), indent=2, ensure_ascii=False))
    return 0


def cmd_token_bridge(args) -> int:
    print(json.dumps(build_token_bridge(_load_generated_registry()), indent=2, ensure_ascii=False))
    return 0

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Odoo UI transformation intelligence CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Run a full source scan")
    scan.add_argument("--source", required=True, help="Path to Odoo 19 source tree")
    scan.add_argument("--comparative", help="Path to the UI/UX Pro Max repository")
    scan.add_argument("--module", help="Optional module filter marker")
    scan.set_defaults(func=cmd_scan)

    rescan = sub.add_parser("rescan-module", help="Run a rescan for a module context")
    rescan.add_argument("--source", required=True, help="Path to Odoo 19 source tree")
    rescan.add_argument("--comparative", help="Path to the UI/UX Pro Max repository")
    rescan.add_argument("--module", required=True, help="Module name")
    rescan.set_defaults(func=cmd_rescan_module)

    validate = sub.add_parser("validate", help="Validate the generated registry")
    validate.set_defaults(func=cmd_validate)

    query = sub.add_parser("query", help="Answer a transformation question from the registry")
    query.add_argument("question", help="Natural-language query")
    query.set_defaults(func=cmd_query)

    resolve = sub.add_parser("resolve-style", help="Resolve known style metrics by component family")
    resolve.add_argument("--family", help="Component family, e.g. navbar.desktop or card.form_sheet")
    resolve.add_argument("--metric", help="Metric name, e.g. height or radius")
    resolve.set_defaults(func=cmd_resolve_style)

    breaks = sub.add_parser("what-breaks", help="Explain change-surface dependencies and nearby traps")
    breaks.add_argument("surface", help="Change surface name")
    breaks.set_defaults(func=cmd_what_breaks)

    coverage = sub.add_parser("coverage", help="Print detailed coverage metrics")
    coverage.set_defaults(func=cmd_coverage)

    uupm = sub.add_parser("uupm-search", help="Search indexed UI/UX Pro Max references")
    uupm.add_argument("query", help="Reference search query")
    uupm.add_argument("--limit", type=int, default=20, help="Maximum number of references")
    uupm.set_defaults(func=cmd_uupm_search)

    install = sub.add_parser("install", help="Bootstrap embedded query/runtime support for an installed registry")
    install.set_defaults(func=cmd_install)

    doctor = sub.add_parser("doctor", help="Check embedded install and runtime readiness")
    doctor.set_defaults(func=cmd_doctor)

    probe = sub.add_parser("probe-runtime", help="Collect computed styles for selectors on a URL or local HTML file")
    probe.add_argument("url", help="URL or local HTML file path")
    probe.add_argument("--selector", action="append", required=True, help="CSS selector to probe. Repeat for multiple selectors.")
    probe.add_argument("--props", help="Comma-separated CSS properties to collect")
    probe.add_argument("--width", type=int, default=1440, help="Viewport width")
    probe.add_argument("--height", type=int, default=1024, help="Viewport height")
    probe.set_defaults(func=cmd_probe_runtime)

    odoo_probe = sub.add_parser("probe-odoo", help="Login to a live Odoo instance and collect shell/runtime proof")
    odoo_probe.add_argument("base_url", help="Base Odoo URL, e.g. http://127.0.0.1:8173")
    odoo_probe.add_argument("--login", required=True, help="Odoo login")
    odoo_probe.add_argument("--password", required=True, help="Odoo password")
    odoo_probe.add_argument("--database", help="Database name")
    odoo_probe.add_argument("--selector", action="append", help="CSS selector to probe. Repeat for multiple selectors.")
    odoo_probe.add_argument("--surface-set", action="append", choices=list_surface_sets(), help="Named selector pack to probe. Repeat to combine packs.")
    odoo_probe.add_argument("--props", help="Comma-separated CSS properties to collect")
    odoo_probe.add_argument("--artifact-dir", help="Optional artifact output directory")
    odoo_probe.add_argument("--path", help="Optional post-login path, e.g. /odoo/action-123 or /report/html/module.report/1")
    odoo_probe.add_argument("--wait-for-selector", help="Optional CSS selector to wait for after navigation")
    odoo_probe.add_argument(
        "--action",
        action="append",
        help="Optional scripted browser action. Repeatable. Format: click:SELECTOR, hover:SELECTOR, wait:SELECTOR, press:KEY, fill:SELECTOR=VALUE, sleep:MILLISECONDS",
    )
    odoo_probe.add_argument("--no-open-apps-menu", action="store_true", help="Skip automatic apps-menu expansion before capture")
    odoo_probe.add_argument("--width", type=int, default=1440, help="Viewport width")
    odoo_probe.add_argument("--height", type=int, default=1024, help="Viewport height")
    odoo_probe.set_defaults(func=cmd_probe_odoo)

    responsive_probe = sub.add_parser("probe-odoo-responsive", help="Collect responsive shell/runtime proof across multiple screen profiles")
    responsive_probe.add_argument("base_url", help="Base Odoo URL, e.g. http://127.0.0.1:8173")
    responsive_probe.add_argument("--login", required=True, help="Odoo login")
    responsive_probe.add_argument("--password", required=True, help="Odoo password")
    responsive_probe.add_argument("--database", help="Database name")
    responsive_probe.add_argument("--selector", action="append", help="CSS selector to probe. Repeat for multiple selectors.")
    responsive_probe.add_argument("--surface-set", action="append", choices=list_surface_sets(), help="Named selector pack to probe. Repeat to combine packs.")
    responsive_probe.add_argument("--props", help="Comma-separated CSS properties to collect")
    responsive_probe.add_argument("--profile", action="append", choices=list_responsive_profiles(), help="Responsive profile to include. Repeat to limit the matrix.")
    responsive_probe.add_argument("--viewport", action="append", help="Additional custom viewport, e.g. 320x568 or 2560x1440")
    responsive_probe.add_argument("--artifact-dir", help="Optional artifact output directory")
    responsive_probe.add_argument("--path", help="Optional post-login path, e.g. /odoo/action-123 or /report/html/module.report/1")
    responsive_probe.add_argument("--wait-for-selector", help="Optional CSS selector to wait for after navigation")
    responsive_probe.add_argument(
        "--action",
        action="append",
        help="Optional scripted browser action. Repeatable. Format: click:SELECTOR, hover:SELECTOR, wait:SELECTOR, press:KEY, fill:SELECTOR=VALUE, sleep:MILLISECONDS",
    )
    responsive_probe.add_argument("--no-open-apps-menu", action="store_true", help="Skip automatic apps-menu expansion before capture")
    responsive_probe.set_defaults(func=cmd_probe_odoo_responsive)

    build_v2 = sub.add_parser("build-v2", help="Build V2 graph/anatomy/token/state artifacts")
    build_v2.set_defaults(func=cmd_build_v2)

    graph_cmd = sub.add_parser("graph-impact", help="Show impacted graph neighborhood for a target token")
    graph_cmd.add_argument("target", help="Token, family, path fragment, or surface to inspect")
    graph_cmd.add_argument("--depth", type=int, default=2, help="Traversal depth")
    graph_cmd.add_argument("--limit", type=int, default=60, help="Maximum impacted nodes")
    graph_cmd.set_defaults(func=cmd_graph_impact)

    plan_cmd = sub.add_parser("plan-change", help="Generate a change plan for a transformation request")
    plan_cmd.add_argument("request", help="Natural-language transformation request")
    plan_cmd.set_defaults(func=cmd_plan_change)

    residue_cmd = sub.add_parser("find-residue", help="Find likely residues for a transformation request")
    residue_cmd.add_argument("request", help="Transformation request or scenario label")
    residue_cmd.set_defaults(func=cmd_find_residue)

    parity_cmd = sub.add_parser("verify-state-parity", help="Summarize state coverage gaps")
    parity_cmd.add_argument("--scope", help="Optional scope: shell, surface, control, or path/family fragment")
    parity_cmd.set_defaults(func=cmd_verify_state_parity)

    token_cmd = sub.add_parser("token-bridge", help="Generate semantic token bridge candidates")
    token_cmd.set_defaults(func=cmd_token_bridge)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)



if __name__ == "__main__":
    raise SystemExit(main())
