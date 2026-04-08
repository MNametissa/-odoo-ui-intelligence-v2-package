# Change Planner Spec

## Goal
Convert a transformation request into an execution plan.

## Implemented now
Current planner profiles:
- `theme-recolor`
- `sidebar-shell`
- `global-glassmorphism`

Current output includes:
- matching change surface,
- impacted modules,
- impacted paths,
- impacted bundles,
- impacted states,
- scope summaries,
- priority anatomies,
- patch targets,
- patch order,
- verification commands,
- verification checklist,
- scenario notes.

## Required Codex extension
Codex must evolve this into a real patch planner using local Odoo source:
- locate exact files to edit,
- generate file-level patch specs and rollback notes,
- account for website/POS/report scope,
- output runtime checkpoints and patch application sequencing.
