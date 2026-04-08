# Release Note — 2026-04-08

## Title

`V2 MCP access and responsive shell proof workflow`

## Summary

This update turns the repository into a stronger execution workspace for Codex-driven Odoo UI transformations. It adds a local MCP server, a workspace-bound service layer, responsive shell proof utilities, sandbox addon support, richer V2 artifacts, and test coverage for the new flows.

## Highlights

- added a local MCP server entrypoint for registry, V2 artifacts, docs, and runtime proof tools
- added a workspace service layer so CLI, MCP, and tests can operate on an explicit workspace root
- added sandbox shell-proof infrastructure and a disposable addon for sidebar-aware shell transformation validation
- expanded runtime and responsive probe coverage for shell, overlays, and mobile behavior
- regenerated V2 artifacts and registry outputs to reflect the latest transformation model
- added tests for MCP, sandbox helpers, and shell proof addon behavior

## User-Facing Impact

- Codex can now access the workspace through MCP instead of reading raw files only
- shell/sidebar work is documented and runtime-proven across desktop and mobile profiles
- responsive and runtime probes are part of the supported workflow, not just an external helper path
- the repository is more suitable for agent-guided planning, verification, and residue review

## Validation

- `python -m unittest discover -s tests -v`
- `python -m unittest tests.test_mcp_server -v`
- `WorkspaceService('.').doctor()` with all checks passing

## Notes

- local heavy inputs such as the Odoo ZIP and runtime virtualenv are intentionally excluded from version control
- the MCP server is configured to run on demand from Codex rather than as a permanent background daemon
