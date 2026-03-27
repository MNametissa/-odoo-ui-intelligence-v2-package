# Analysis Method

The scan uses practical heuristics instead of pretending Odoo UI can be understood from one layer:

- manifest parsing for module and asset boundaries across `addons/` and `odoo/addons/`
- XML parsing for `ir.ui.view` records and structural wrappers
- QWeb/static XML scanning for template inheritance and asset calls
- JS scanning for OWL components, registries, services, templates, and patches
- report scanning for `web.html_container`, `web.external_layout`, `web.report_assets_common`, `web.report_assets_pdf`, and print-specific stylesheets
- SCSS/CSS/XML/JS literal extraction for colors, dimensions, durations, typography, and breakpoints
- component family normalization so cards/shell/report surfaces are not treated as a single vague bucket
- resolved metric extraction for critical UI values such as navbar height and card radii
- comparative indexing for UI/UX Pro Max references, catalogs, scripts, templates, and docs
- change-surface heuristics for future recolor, shell, sidebar, radius, spacing, and state cleanup tasks
- trap heuristics for residue risk, specificity, patch hotspots, and divergent override chains
