from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from .runtime_probe import list_responsive_profiles, list_surface_sets
from .workspace_service import WorkspaceService


def _default_workspace_root() -> Path:
    return Path(__file__).resolve().parents[1]


def build_server(
    workspace_root: str | Path | None = None,
    *,
    host: str = "127.0.0.1",
    port: int = 8123,
) -> FastMCP:
    service = WorkspaceService(workspace_root or _default_workspace_root())
    instructions = (
        "Use this server as the structured gateway into the Odoo UI Intelligence V2 workspace. "
        "Prefer resources for registry/docs/report reads, and use tools for scans, planning, residue detection, "
        "state parity verification, token bridging, and runtime proof operations."
    )
    mcp = FastMCP(
        "odoo-ui-intelligence-v2",
        instructions=instructions,
        host=host,
        port=port,
    )

    @mcp.resource(
        "odoo-ui-intel://workspace/status",
        name="workspace-status",
        title="Workspace Status",
        description="Current workspace status, installed artifacts, and runtime capabilities.",
        mime_type="application/json",
    )
    def workspace_status_resource() -> dict[str, Any]:
        return service.workspace_status()

    @mcp.resource(
        "odoo-ui-intel://registry/summary",
        name="registry-summary",
        title="Registry Summary",
        description="Compact generated registry summary and coverage metrics.",
        mime_type="application/json",
    )
    def registry_summary_resource() -> dict[str, Any]:
        return service.read_registry_summary()

    @mcp.resource(
        "odoo-ui-intel://registry/full",
        name="registry-full",
        title="Full Registry",
        description="Full generated registry snapshot.",
        mime_type="application/json",
    )
    def registry_full_resource() -> Any:
        return service.load_registry()

    @mcp.resource(
        "odoo-ui-intel://artifacts/v2/summary",
        name="v2-summary",
        title="V2 Summary",
        description="Summary of V2 graph, anatomy, token bridge, and state parity outputs.",
        mime_type="application/json",
    )
    def v2_summary_resource() -> dict[str, Any]:
        return service.read_v2_summary()

    @mcp.resource(
        "odoo-ui-intel://artifacts/source-roots",
        name="source-roots",
        title="Source Roots",
        description="Recorded Odoo/comparative source references for this workspace.",
        mime_type="application/json",
    )
    def source_roots_resource() -> dict[str, Any]:
        status = service.workspace_status()
        return status.get("source_roots", {})

    @mcp.resource(
        "odoo-ui-intel://reports/summary",
        name="reports-summary",
        title="Reports Summary",
        description="Human-readable mapping coverage summary report.",
        mime_type="text/markdown",
    )
    def reports_summary_resource() -> str:
        return service.read_report_page("summary")

    @mcp.resource(
        "odoo-ui-intel://registry/entity/{name}",
        name="registry-entity",
        title="Registry Entity",
        description="Read a generated registry entity JSON file by name, for example views or change_surfaces.",
        mime_type="application/json",
    )
    def registry_entity_resource(name: str) -> Any:
        return service.read_registry_entity(name)

    @mcp.resource(
        "odoo-ui-intel://artifacts/v2/{name}",
        name="v2-artifact",
        title="V2 Artifact",
        description="Read a V2 artifact JSON file by name, for example source_graph or token_bridge.",
        mime_type="application/json",
    )
    def v2_artifact_resource(name: str) -> Any:
        return service.read_v2_artifact(name)

    @mcp.resource(
        "odoo-ui-intel://docs/page/{name}",
        name="docs-page",
        title="Docs Page",
        description="Read a markdown document from the workspace docs directory.",
        mime_type="text/markdown",
    )
    def docs_page_resource(name: str) -> str:
        return service.read_doc_page(name)

    @mcp.resource(
        "odoo-ui-intel://reports/page/{name}",
        name="report-page",
        title="Report Page",
        description="Read a markdown report from the workspace reports directory.",
        mime_type="text/markdown",
    )
    def report_page_resource(name: str) -> str:
        return service.read_report_page(name)

    @mcp.tool(name="workspace_status", structured_output=True)
    def workspace_status() -> dict[str, Any]:
        """Summarize the current workspace, generated artifacts, docs, and runtime capabilities."""
        return service.workspace_status()

    @mcp.tool(name="runtime_capabilities", structured_output=True)
    def runtime_capabilities() -> dict[str, Any]:
        """List the named runtime selector packs and responsive profiles available to probe tools."""
        return service.runtime_capabilities()

    @mcp.tool(name="scan", structured_output=True)
    def scan(source_root: str, comparative_root: str | None = None, module_filter: str | None = None) -> dict[str, Any]:
        """Run a full Odoo source scan into this workspace."""
        return service.scan_source(source_root, comparative_root=comparative_root, module_filter=module_filter)

    @mcp.tool(name="rescan_module", structured_output=True)
    def rescan_module(source_root: str, module: str, comparative_root: str | None = None) -> dict[str, Any]:
        """Run a module-scoped rescan into this workspace."""
        return service.rescan_module(source_root, module=module, comparative_root=comparative_root)

    @mcp.tool(name="validate", structured_output=True)
    def validate() -> dict[str, Any]:
        """Validate the generated registry against the local schema rules."""
        return service.validate_registry()

    @mcp.tool(name="install", structured_output=True)
    def install() -> dict[str, Any]:
        """Rebuild embedded runtime support and the SQLite FTS query index for the workspace."""
        return service.install_runtime_support()

    @mcp.tool(name="doctor", structured_output=True)
    def doctor_tool() -> dict[str, Any]:
        """Check registry/index/runtime readiness for this workspace."""
        return service.doctor()

    @mcp.tool(name="build_v2", structured_output=True)
    def build_v2() -> dict[str, Any]:
        """Build the V2 graph/anatomy/token/state artifacts for the current registry."""
        return service.build_v2()

    @mcp.tool(name="query", structured_output=True)
    def query(question: str) -> dict[str, Any]:
        """Answer a transformation-oriented question from the generated registry and FTS index."""
        return service.query(question)

    @mcp.tool(name="resolve_style", structured_output=True)
    def resolve_style_tool(family: str | None = None, metric: str | None = None) -> dict[str, Any]:
        """Resolve known style metrics by component family and optional metric name."""
        return service.resolve_style(family=family, metric=metric)

    @mcp.tool(name="what_breaks", structured_output=True)
    def what_breaks_tool(surface: str) -> dict[str, Any]:
        """Explain change-surface dependencies and nearby traps for a named surface."""
        return service.what_breaks(surface)

    @mcp.tool(name="coverage", structured_output=True)
    def coverage() -> dict[str, Any]:
        """Return detailed coverage metrics from the generated registry."""
        return service.coverage()

    @mcp.tool(name="uupm_search", structured_output=True)
    def uupm_search(query: str, limit: int = 20) -> dict[str, Any]:
        """Search indexed UI/UX Pro Max references by query."""
        return service.uupm_search(query, limit=limit)

    @mcp.tool(name="graph_impact", structured_output=True)
    def graph_impact_tool(target: str, depth: int = 2, limit: int = 60) -> dict[str, Any]:
        """Traverse the V2 source graph around a target token, path fragment, family, or surface."""
        return service.graph_impact(target, depth=depth, limit=limit)

    @mcp.tool(name="plan_change", structured_output=True)
    def plan_change_tool(request: str) -> dict[str, Any]:
        """Generate an execution-grade change plan for a transformation request."""
        return service.plan_change(request)

    @mcp.tool(name="find_residue", structured_output=True)
    def find_residue_tool(request: str) -> dict[str, Any]:
        """Find likely residue paths and hotspot evidence for a transformation scenario."""
        return service.find_residue(request)

    @mcp.tool(name="verify_state_parity", structured_output=True)
    def verify_state_parity_tool(scope: str | None = None) -> dict[str, Any]:
        """Summarize state coverage gaps for all components or a specific scope."""
        return service.verify_state_parity(scope=scope)

    @mcp.tool(name="token_bridge", structured_output=True)
    def token_bridge() -> dict[str, Any]:
        """Generate semantic token bridge candidates and risky hardcode findings."""
        return service.token_bridge()

    @mcp.tool(name="probe_runtime", structured_output=True)
    def probe_runtime_tool(
        url: str,
        selectors: list[str],
        props: list[str] | None = None,
        width: int = 1440,
        height: int = 1024,
    ) -> dict[str, Any]:
        """Collect computed styles for selectors on a URL or local HTML file."""
        return service.probe_runtime(url, selectors=selectors, props=props, width=width, height=height)

    @mcp.tool(name="probe_odoo", structured_output=True)
    def probe_odoo_tool(
        base_url: str,
        login: str,
        password: str,
        database: str | None = None,
        selectors: list[str] | None = None,
        surface_sets: list[str] | None = None,
        props: list[str] | None = None,
        artifact_dir: str | None = None,
        path: str | None = None,
        wait_for_selector: str | None = None,
        actions: list[str] | None = None,
        no_open_apps_menu: bool = False,
        width: int = 1440,
        height: int = 1024,
    ) -> dict[str, Any]:
        """Log into a live Odoo instance and collect runtime proof for selectors or named surface sets."""
        return service.probe_odoo(
            base_url,
            login=login,
            password=password,
            database=database,
            selectors=selectors,
            surface_sets=surface_sets,
            props=props,
            artifact_dir=artifact_dir,
            path=path,
            wait_for_selector=wait_for_selector,
            actions=actions,
            no_open_apps_menu=no_open_apps_menu,
            width=width,
            height=height,
        )

    @mcp.tool(name="probe_odoo_responsive", structured_output=True)
    def probe_odoo_responsive_tool(
        base_url: str,
        login: str,
        password: str,
        database: str | None = None,
        selectors: list[str] | None = None,
        surface_sets: list[str] | None = None,
        props: list[str] | None = None,
        profiles: list[str] | None = None,
        viewports: list[str] | None = None,
        artifact_dir: str | None = None,
        path: str | None = None,
        wait_for_selector: str | None = None,
        actions: list[str] | None = None,
        no_open_apps_menu: bool = False,
    ) -> dict[str, Any]:
        """Collect responsive runtime proof across named profiles or custom viewport specs."""
        return service.probe_odoo_responsive(
            base_url,
            login=login,
            password=password,
            database=database,
            selectors=selectors,
            surface_sets=surface_sets,
            props=props,
            profiles=profiles,
            viewports=viewports,
            artifact_dir=artifact_dir,
            path=path,
            wait_for_selector=wait_for_selector,
            actions=actions,
            no_open_apps_menu=no_open_apps_menu,
        )

    @mcp.prompt(name="plan_odoo_ui_change")
    def plan_odoo_ui_change(request: str) -> str:
        """Prompt recipe for planning an Odoo UI transformation with this server."""
        return (
            f'Use `plan_change` for "{request}", then inspect `graph_impact`, `find_residue`, '
            "and `verify_state_parity` before proposing any code changes. Read relevant docs pages "
            "and registry entities when you need source-grounded context."
        )

    @mcp.prompt(name="inspect_runtime_surface")
    def inspect_runtime_surface(surface_set: str = "shell") -> str:
        """Prompt recipe for runtime and responsive proof gathering."""
        available_sets = ", ".join(list_surface_sets())
        available_profiles = ", ".join(list_responsive_profiles())
        return (
            f"Use `runtime_capabilities` first, then `probe_odoo` or `probe_odoo_responsive` for the "
            f"`{surface_set}` surface set. Available surface sets: {available_sets}. "
            f"Available profiles: {available_profiles}."
        )

    return mcp


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Odoo UI Intelligence V2 MCP server")
    parser.add_argument(
        "--workspace-root",
        default=str(_default_workspace_root()),
        help="Workspace root containing registry, artifacts, docs, and reports.",
    )
    parser.add_argument(
        "--transport",
        default="stdio",
        choices=["stdio", "sse", "streamable-http"],
        help="Transport to run.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host for HTTP transports.")
    parser.add_argument("--port", type=int, default=8123, help="Port for HTTP transports.")
    args = parser.parse_args(argv)

    server = build_server(args.workspace_root, host=args.host, port=args.port)
    server.run(transport=args.transport)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
