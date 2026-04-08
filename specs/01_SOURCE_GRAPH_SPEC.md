# Source Graph Spec

## Goal
Represent Odoo UI as a graph of modules, views, templates, JS/OWL entities, component families, patterns, assets, change surfaces, and traps.

## Current implementation
The repository already derives:
- nodes from major registry collections,
- edges from relationships,
- edges from view inheritance,
- edges from template inheritance and JS-to-template resolution,
- edges from JS import resolution against real addon-relative paths and `@web`-style aliases,
- path co-location edges,
- module membership edges,
- change-surface and trap targeting edges,
- report-surface nodes for report templates and report asset bundles.

## Codex follow-up
Codex should enrich the graph with live local source details from `odoo19c`:
- explicit asset-bundle ordering,
- `ir.ui.view` inheritance chains,
- deeper template inheritance chains and QWeb wrapper lineage,
- JS/OWL import graphs beyond alias/path resolution,
- CSS selector ownership and override lineage,
- scenario-specific graph slices.
