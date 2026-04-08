# Residue Hunter Spec

## Goal
Detect what will remain after a transformation.

## Implemented now
The current residue hunter already:
- distinguishes key profiles (`theme-recolor`, `sidebar-shell`, `global-glassmorphism`),
- surfaces matching change-surface data,
- returns candidate style residues,
- returns candidate color residues,
- returns candidate asset residues,
- returns matching traps,
- includes report surfaces where relevant,
- summarizes hit scopes and dark-mode paths.

## Required Codex extension
Codex must add:
- post-patch residue scans against the real edited Odoo tree,
- runtime/browser residue checks,
- whitelist-aware residue verdicts,
- report and dark-mode residue coverage,
- module-scope residue summaries.
