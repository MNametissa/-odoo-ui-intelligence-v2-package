# Codex Handoff

## What Codex receives
- local `odoo19c` ZIP or extracted tree,
- this repository,
- current registry outputs,
- V2 artifacts,
- docs/specs/backlogs,
- AGENT contract.

## What Codex must do next
1. Re-scan the real local Odoo tree.
2. Rebuild V2 artifacts.
3. Choose a concrete transformation request.
4. Run `plan-change`.
5. Patch the local Odoo tree.
6. Run residue and state parity checks.
7. Run runtime/responsive checks.
8. Update backlogs and docs.

## Rule
Codex must not reduce the goal to the examples. Sidebar, recolor, and glassmorphism are proof cases, not system limits.
