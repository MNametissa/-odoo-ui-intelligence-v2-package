# Data Model

Stable IDs are generated from deterministic source coordinates so rescans can compare artifacts over time.

Integrity assumptions:

- Every entity except `foundations` carries a stable `id`.
- `files` remain the anchor for most cross-layer entities.
- `component_families` normalize broad component buckets into Odoo-specific transform targets.
- `resolved_metrics` always point to `metric_evidence` and `style_resolution_chains`.
- `runtime_proofs` can remain `source_only`; they must never imply browser validation when none was executed.
- `runtime_surface_profiles` hold selector-level browser observations per profile.
- `responsive_runtime_summaries` hold breakpoint and presence deltas derived from browser evidence.

Artifact strategy:

- `registry/generated/registry.json`: full registry snapshot
- `registry/generated/summary.json`: compact metrics plus detailed coverage
- per-entity JSON slices for incremental consumers
- markdown docs for developers and agents
- CLI query surfaces over generated artifacts
