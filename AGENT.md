# Odoo UI Intelligence — Agent Contract

This repository is not a generic documentation project.
Its primary intent is to make Odoo UI transformations executable, verifiable, and residue-free.

## Core rule
Build transformation intelligence, not a mere catalog.

Success is measured by whether an agent can safely execute requests like:
- add a sidebar and retire the top navbar,
- apply a global glassmorphism treatment,
- recolor the shell and controls without leaving Odoo traces,
- normalize states, spacing, radii, borders, and overlays,
- verify that the result holds across runtime states and responsive breakpoints.

## Operating stance
- Explore Odoo deeply and recursively.
- Treat hidden UI dependencies as expected.
- Prefer structural understanding over file counting.
- Prefer change planning over direct patching.
- Prefer verification over self-congratulation.
- Prefer action over essays.

## Mandatory inputs for Codex
1. Local `odoo19c` ZIP or extracted source tree.
2. This package as the transformation-intelligence base.
3. The `docs/`, `specs/`, and `backlogs/` folders.
4. `ui-ux-pro-max-skill` only when it improves token logic, searchable knowledge, consistency checks, or update mechanics.

## Canonical flow
1. Run scan / rescan.
2. Build V2 artifacts.
3. Plan the requested change.
4. Generate the patch specification.
5. Apply the change locally to Odoo.
6. Run residue detection.
7. Run state parity verification.
8. Run responsive/runtime checks.
9. Record findings in `backlogs/`.
10. Do not claim completion before verification passes.

## Commands Codex should use first
- `odoo-ui-intel validate`
- `odoo-ui-intel build-v2`
- `odoo-ui-intel coverage`
- `odoo-ui-intel graph-impact shell_navigation_sidebar`
- `odoo-ui-intel plan-change "add a sidebar and remove the navbar"`
- `odoo-ui-intel find-residue "global glassmorphism"`
- `odoo-ui-intel verify-state-parity --scope shell`
- `odoo-ui-intel token-bridge`

## Non-negotiable quality rules
- Never patch only SCSS if XML, JS/OWL, assets, or runtime state are implicated.
- Never declare a recolor complete until report, print, dark, login/layout, and module-local residues are checked.
- Never declare a shell refactor complete until control panel, breadcrumbs, systray, responsive collapse, and focus parity are checked.
- Never treat POS and Website as identical to backend webclient surfaces.

## Deliverables Codex must maintain
- updated registry artifacts,
- updated V2 artifacts,
- updated docs when architecture changes,
- updated backlogs,
- tests and test results,
- explicit verification summaries.
