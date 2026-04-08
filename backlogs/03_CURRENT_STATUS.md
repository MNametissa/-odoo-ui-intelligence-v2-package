# Current Status

## Implemented by ChatGPT before Codex handoff
- enriched the initial package with a V2 subpackage
- added graph, anatomy, planner, residue, state parity, and token bridge modules
- wired V2 artifact generation into the pipeline
- extended the CLI with V2-oriented commands
- created docs/specs/backlogs and agent contracts
- added 5 new tests, bringing the suite to 50 passing tests

## Implemented by Codex on the real local source
- wired the package to `/home/mnametissa/ERP/odoo19c`
- recorded the stable source reference in `artifacts/source-roots.json`
- rebuilt the registry and V2 artifacts from the real local Odoo 19 tree
- expanded semantic anatomy coverage to backend shell, search, website, portal, POS, and report surfaces
- expanded the source graph with report-surface nodes, template inheritance edges, JS import edges, and JS-to-template edges
- upgraded planner output with impacted bundles, scope summaries, patch targets, and verification checklist data
- upgraded residue output with asset residues, scope summaries, and dark-mode path coverage
- upgraded state extraction/parity to component-scoped shell checks
- upgraded token bridge output to variable-backed candidates, metric bridges, and risky hardcode evidence
- added 4 new tests and brought the suite to 51 passing tests

## Still reserved for Codex/local
- compare the real-source registry against the packaged baseline and record delta hotspots
- connect source-based shell parity gaps to runtime evidence
- turn the current shell-proof addon into a second pass that starts reserving real sidebar width/state
- expand runtime proof from shell to dialogs/control states and then to additional scenarios

## Implemented by Codex on the clean sandbox proof pass
- extracted a clean sandbox core from `./odoo-19.0.zip` to `/home/mnametissa/ERP/odoo19c_v2_patch`
- kept the original `/home/mnametissa/ERP/odoo19c` reference tree untouched for transformation purposes
- added `odoo_ui_intelligence/sandbox.py` plus `scripts/shell_proof_sandbox.py` to prepare sandbox config, addon sync, and metadata
- added the disposable addon `sandbox_addons/odoo_ui_shell_proof`
- applied the first real shell proof through addon assets instead of patching core:
  - compact sticky navbar utility strip
  - shell-ready body/root classes
  - mobile breadcrumb rail rendered in the control panel instead of the navbar host
- booted Odoo successfully on the disposable database `odoo_ui_shell_proof_20260327`
- captured runtime artifacts under `artifacts/runtime/shell_proof/live/` and `artifacts/runtime/shell_proof/responsive/`
- confirmed desktop runtime proof for `.o_v2_shell_navbar`
- confirmed responsive runtime proof that `.o_v2_mobile_breadcrumb_rail` is absent on desktop and present on phone portrait
- cleaned the disposable runtime afterwards: server stopped, test DB dropped, sandbox proof artifacts retained
- synced runtime metrics back into the registry:
  - `runtime_proofs_mapped`: `102`
  - `runtime_surface_profiles_mapped`: `30`
  - `responsive_runtime_summaries_mapped`: `24`
- expanded the test suite to `54` passing tests with new sandbox helper coverage

## Current proof verdict
- The first shell proof pass is successful as a bounded runtime-backed addon transformation.
- The patch is valid for future sidebar work because it reduces navbar dominance and removes the mobile breadcrumb dependency on `.o_navbar_breadcrumbs`.
- The proof is not yet parity-complete:
  - `action_container` still lacks `hover`, `focus`, and `disabled`
  - `main_components_container` still lacks `hover`, `focus`, and `readonly`
- Residue analysis still shows broad backend shell residue and cross-module shell coupling, so this is a proof foundation, not a final shell refactor.

## Implemented by Codex on the sidebar-ready shell pass
- extended the disposable addon `sandbox_addons/odoo_ui_shell_proof` with a real desktop sidebar rail
- kept the original reference tree untouched and continued working only through the sandbox addon path
- added runtime viewport-state classes plus shell markers on the addon proof patch
- made `.o_v2_shell_sidebar` runtime-visible as a fixed desktop rail measured at `296px`
- revalidated the transformed shell on a real backend action screen:
  - `/odoo/contacts`
  - control panel present
  - breadcrumbs present
  - content area present
  - list renderer present
- regenerated runtime artifacts under:
  - `artifacts/runtime/shell_proof/sidebar_home_menu/`
  - `artifacts/runtime/shell_proof/sidebar_contacts_main/`
  - `artifacts/runtime/shell_proof/sidebar_contacts_responsive/`
- captured responsive proof for:
  - `desktop`
  - `wide`
  - `tablet_portrait`
  - `phone_portrait`
- confirmed the responsive shell behavior:
  - desktop keeps the sidebar rail visible
  - phone portrait hides the sidebar rail
  - phone portrait exposes `.o_v2_mobile_breadcrumb_rail`
- kept the test suite green at `58` passing tests

## Updated sidebar-ready verdict
- The project now has a real sidebar-capable shell rail in runtime, not only a navbar-demotion proof.
- The strongest proof artifact is the Contacts action screen at `/odoo/contacts`, where shell, breadcrumbs, control panel, and content coexist.
- The shell is materially closer to sidebar insertion, but not yet fully offset-safe:
  - the sidebar rail is real and measured,
  - `action_container` and `main_components_container` are patched and runtime-visible,
  - their final computed width/offset metrics still do not yet reflect a complete shell-content reflow.
- State parity remains unchanged from the prior pass:
  - `action_container` still lacks `hover`, `focus`, and `disabled`
  - `main_components_container` still lacks `hover`, `focus`, and `readonly`
- Residue remains backend-heavy, with persistent spillover into website, POS, report, portal, and dark-mode scopes.

## Next local priority
- move from a fixed sidebar rail proof to a true shell-content reflow:
  - force `action_container` and `main_components_container` to honor the reserved sidebar width in computed layout metrics,
  - keep proving on `/odoo/contacts`,
  - then add one more action screen and one dialog/state surface before attempting broader shell replacement.

## Implemented by Codex on the shell-content reflow pass
- kept the original `/home/mnametissa/ERP/odoo19c` tree untouched and continued from the clean sandbox `/home/mnametissa/ERP/odoo19c_v2_patch`
- advanced the addon proof from a fixed sidebar reserve into a real `workspace + content_lane` shell structure through `sandbox_addons/odoo_ui_shell_proof`
- updated the change planner so the `sidebar-shell` plan now emits addon overlay targets under `addon_patch_targets`
- rescanned the active sandbox source after the addon update and rebuilt V2 artifacts from the real sandbox state
- revalidated the shell on two backend action screens:
  - `/odoo/contacts`
  - `/odoo/settings`
- proved desktop shell-content reflow with measured widths:
  - sidebar rail: `296px`
  - Contacts content lane / action container: `1144px`
  - Contacts control panel / content: `1143px`
  - Settings content lane / action container: `1144px`
  - Settings control panel / form view: `1143px`
- proved wide desktop reflow on Contacts:
  - content lane / action container: `1624px`
  - control panel / content: `1623px`
- regenerated responsive proof on Contacts for:
  - `desktop`
  - `wide`
  - `tablet_portrait`
  - `phone_portrait`
- confirmed responsive shell behavior still holds:
  - desktop and wide keep the sidebar rail visible
  - tablet and phone collapse the sidebar rail
  - phone portrait shows `.o_v2_mobile_breadcrumb_rail`
- copied the selected final screenshots to `~/Images/odoo-ui`
- kept the test suite green at `58` passing tests

## Updated shell-content reflow verdict
- The shell is now past the sidebar-rail-only proof stage.
- The strongest evidence is no longer just sidebar presence; it is measured content reflow on two live backend screens.
- Shell parity is now closed in source-based verification after rescanning the active sandbox:
  - `action_container` no longer reports gaps
  - `main_components_container` no longer reports gaps
- Residue remains broad and backend-heavy, so this is still not a finished shell replacement.
- One runtime interpretation caveat remains:
  - `.o_v2_shell_main_components_container` still reports overlay-like width metrics in the generic probe output,
  - the real reflow proof signal is carried by the content lane, action container, control panel, and active content surfaces instead.

## Next local priority
- push the addon proof from shell-content reflow into shell-surface completeness:
  - add one dialog/overlay proof where `main_components_container` becomes visually active,
  - verify overlay alignment inside the sidebar-aware shell,
  - then reduce remaining shell residue before attempting larger navigation extraction or design-system passes.

## Implemented by Codex on the overlay robustness pass
- kept the original `/home/mnametissa/ERP/odoo19c` tree untouched and continued proving only through the clean sandbox `/home/mnametissa/ERP/odoo19c_v2_patch`
- extended the disposable addon with proof controls for backend secondary surfaces:
  - confirmation dialog trigger
  - sticky notification trigger
  - keyboard shortcuts (`Alt+Shift+D`, `Alt+Shift+N`) so probes can exercise overlays without depending on desktop-only sidebar visibility
- upgraded the planner so `sidebar-shell` now emits:
  - `overlay_surfaces`
  - `runtime_selector_candidates`
  - `likely_failure_points`
- upgraded runtime probe selector packs with a `secondary_shell` surface set covering notifications, overlay containers, dialogs, and search dropdowns
- adjusted the desktop shell addon styling so notification and overlay containers are no longer treated purely as viewport-fixed traces inside the sidebar-aware shell
- revalidated three live backend secondary-surface scenarios on `/odoo/contacts`:
  - dialog/modal proof
  - notification/toast proof
  - search dropdown proof
- regenerated responsive proof for the notification channel on:
  - `desktop`
  - `tablet_portrait`
  - `phone_portrait`
- copied the selected final screenshots to `~/Images/odoo-ui`
- kept the suite green at `58` passing tests

## Updated overlay robustness verdict
- The shell is now materially closer to secondary-surface robustness, not only base reflow credibility.
- Dialog proof is live and measured inside the transformed shell:
  - `.modal-dialog`: `672px`
  - `.modal-content`: `672px`
  - focus after one `Tab` lands on the dialog confirm button
- Notification proof is live through the shell-mounted channel:
  - desktop `.o_notification_manager`: `384px`, `position: absolute`
  - desktop `.o_notification`: `384px x 60px`
  - this is the strongest current runtime signal that `main_components_container` is now carrying a meaningful shell-side secondary surface
- Dropdown proof is live through the real search menu on the Contacts control panel:
  - `.o_search_bar_menu`: `636.656px`, `position: fixed`
  - `.o_dropdown_container`: `200px` inner menu columns
- Responsive overlay interpretation is now explicit:
  - desktop keeps the sidebar and content-lane-aware notification alignment
  - tablet and phone hide the sidebar and let the notification path fall back to the mobile stack
  - phone portrait still shows `.o_v2_mobile_breadcrumb_rail`
- Source parity remains clean:
  - `verify-state-parity --scope shell` still returns `7` checked, `0` failures
- Residue remains backend-heavy and broadly unchanged at profile level, which means the addon proof is stronger locally but the wider Odoo shell ecosystem is still coupled.

## Next local priority
- prove one more overlay-heavy scenario where the runtime channel is not just visible but semantically richer than a confirmation dialog:
  - a settings confirmation flow, command palette, or another dialog with more shell interaction
- connect source parity to runtime interaction gates:
  - whitelist expected mobile fallback differences
  - record focus and clipping expectations per overlay scenario
- then reduce backend shell residue before attempting broader navbar extraction or design-system passes
