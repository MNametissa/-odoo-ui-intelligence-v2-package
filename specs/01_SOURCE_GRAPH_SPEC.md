# Source Graph Spec

## Goal
Represent Odoo UI as a graph of modules, views, templates, JS/OWL entities, component families, patterns, assets, change surfaces, and traps.

## Current implementation
The repository already derives:
- nodes from major registry collections,
- edges from relationships,
- edges from view inheritance,
- path co-location edges,
- module membership edges,
- change-surface and trap targeting edges.

## Codex follow-up
Codex should enrich the graph with live local source details from `odoo19c`:
- explicit asset-bundle ordering,
- `ir.ui.view` inheritance chains,
- template inheritance chains,
- JS/OWL import graphs,
- CSS selector ownership and override lineage,
- scenario-specific graph slices.
