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
- priority anatomies,
- patch order,
- verification commands,
- scenario notes.

## Required Codex extension
Codex must evolve this into a real patch planner using local Odoo source:
- locate exact files to edit,
- generate file-level patch specs,
- account for website/POS/report scope,
- output rollback notes and runtime checkpoints.
