# Token Bridge Spec

## Goal
Translate Odoo legacy styles into semantic token candidates.

## Implemented now
The repository derives token candidates grouped by:
- shell
- surface
- feedback
- control
- report

It also:
- flags risky color hardcodes,
- emits resolved metric bridges tied to actual Odoo source files,
- persists enough source-path evidence to identify patchable token origins.

## Required Codex extension
Codex must:
- map token candidates to actual theming files in local Odoo,
- create a patchable token layer for theme and glassmorphism scenarios,
- keep report and backend tokens separate where needed,
- document exclusions and migration rules.
