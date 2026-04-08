# MCP Server

## Purpose

Expose the Odoo UI Intelligence workspace as a local MCP server for Codex and other MCP clients.

The server is implemented in `odoo_ui_intelligence/mcp_server.py` and backed by the
workspace-bound service layer in `odoo_ui_intelligence/workspace_service.py`.

## Environment setup

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[mcp]'
```

## Run directly

```bash
odoo-ui-intel-mcp --workspace-root "$(pwd)"
```

Or:

```bash
.venv/bin/python -m odoo_ui_intelligence.mcp_server --workspace-root "$(pwd)"
```

## Exposed MCP resources

Static resources:

- `odoo-ui-intel://workspace/status`
- `odoo-ui-intel://registry/summary`
- `odoo-ui-intel://registry/full`
- `odoo-ui-intel://artifacts/v2/summary`
- `odoo-ui-intel://artifacts/source-roots`
- `odoo-ui-intel://reports/summary`

Resource templates:

- `odoo-ui-intel://registry/entity/{name}`
- `odoo-ui-intel://artifacts/v2/{name}`
- `odoo-ui-intel://docs/page/{name}`
- `odoo-ui-intel://reports/page/{name}`

## Exposed MCP tools

- `workspace_status`
- `runtime_capabilities`
- `scan`
- `rescan_module`
- `validate`
- `install`
- `doctor`
- `build_v2`
- `query`
- `resolve_style`
- `what_breaks`
- `coverage`
- `uupm_search`
- `graph_impact`
- `plan_change`
- `find_residue`
- `verify_state_parity`
- `token_bridge`
- `probe_runtime`
- `probe_odoo`
- `probe_odoo_responsive`

## Codex wiring

Example `~/.codex/config.toml` entry:

```toml
[mcp_servers.odoo_ui_intelligence_v2]
command = "/absolute/path/to/repo/.venv/bin/python"
args = [
  "-m",
  "odoo_ui_intelligence.mcp_server",
  "--workspace-root",
  "/absolute/path/to/repo",
]
startup_timeout_sec = 20.0
tool_timeout_sec = 600.0
required = false
```

## Notes

- The MCP server is workspace-bound: it serves one workspace root per process.
- `scan` persists registry/docs/artifacts into the configured workspace root.
- Runtime proof tools can update runtime artifacts and then sync them back into the registry.
- `query` uses the workspace-local SQLite FTS index when it exists.
