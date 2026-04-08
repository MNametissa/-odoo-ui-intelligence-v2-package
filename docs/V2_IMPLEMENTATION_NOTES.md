# V2 Implementation Notes

## What has been implemented in this repository
This repository now includes a first executable V2 layer under `odoo_ui_intelligence/v2/`.

### Implemented now
- `source_graph.py`
- `semantic_anatomy.py`
- `change_planner.py`
- `residue_hunter.py`
- `state_parity.py`
- `token_bridge.py`
- `build.py`

### What these modules already do
- derive a graph from registry entities and relationships, including template inheritance, JS import links, and report-surface nodes,
- derive canonical anatomies for backend shell, search, forms, dialogs, lists, kanban, website, portal, POS, and report surfaces,
- generate change plans with impacted bundles, scope summaries, patch targets, and verification checklists,
- hunt likely residues by scenario with style, asset, trap, report, dark-mode, and scope evidence,
- summarize component-scoped state coverage gaps instead of only global state buckets,
- generate token-bridge candidates from legacy variables, hardcoded literals, and resolved metric bridges,
- persist V2 artifacts to `artifacts/v2/`,
- persist the chosen Odoo/comparative source reference to `artifacts/source-roots.json`.

## What remains for Codex/local
Codex must continue from this base using the real local `odoo19c` ZIP and a live Odoo instance.
The remaining work is implementation-heavy and runtime-heavy:
- patch planning connected to real file edits and patch-spec emission,
- instance-backed responsive and state proofs,
- residue checks after actual theme/sidebar patches,
- Odoo-local scenario execution,
- whitelist-aware runtime verdicts after real transformations.

## First real proof pass
The project now includes a first sandboxed transformation proof flow:
- clean Odoo core can be extracted from `./odoo-19.0.zip` into a dedicated sandbox root via `scripts/shell_proof_sandbox.py`,
- the first bounded shell transformation is applied through the disposable addon `sandbox_addons/odoo_ui_shell_proof`,
- the addon is synced into `sandbox/addons/odoo_ui_shell_proof`, never patched into core files,
- the sandbox config is written to `artifacts/runtime/shell_proof/odoo-shell-proof.conf`,
- runtime/browser proof artifacts are written under `artifacts/runtime/shell_proof/`.

The first proof patch is intentionally narrow and shell-native:
- demote the backend top navbar into a compact utility strip,
- add shell-ready classes to the mounted webclient root,
- decouple the mobile breadcrumbs portal from the navbar host into a control-panel-local rail,
- preserve systray/top-shell behavior while reducing future sidebar coupling.

Runtime proof status after this pass:
- Odoo boots from the clean sandbox on a disposable test database,
- desktop probe confirms `.o_v2_shell_navbar` is present at `42px` height with sticky positioning,
- phone portrait probe confirms `.o_v2_mobile_breadcrumb_rail` appears only on mobile and the control panel expands to host it,
- runtime data now syncs back into the registry (`runtime_surface_profiles_mapped` and `responsive_runtime_summaries_mapped` are no longer zero),
- source-based state parity still reports shell gaps on `action_container` and `main_components_container`, so the shell proof is valid but not yet parity-complete.

## Sidebar-ready shell pass
The sandbox addon now includes a second shell proof iteration aimed at sidebar readiness rather than navbar compaction alone.

What changed in this pass:
- a real desktop sidebar rail is injected by addon XML and forced visible in runtime at `18.5rem` (`296px`) width,
- `ActionContainer` and `MainComponentsContainer` receive addon-side runtime classes for shell targeting,
- desktop runtime proof now includes a fixed sidebar rail on the live backend shell,
- the proof is validated on the real Contacts screen at `/odoo/contacts`, not only on shell chrome,
- responsive captures now exist for `desktop`, `wide`, `tablet_portrait`, and `phone_portrait`.

What is proven now:
- `.o_v2_shell_sidebar` is runtime-visible on desktop with fixed positioning and measured `296px` width,
- `.o_control_panel`, `.o_breadcrumb`, `.o_content`, and `.o_list_renderer` are all present together on the Contacts action screen,
- on phone portrait, `.o_v2_mobile_breadcrumb_rail` appears while the sidebar rail is hidden.

What is still not closed:
- `action_container` and `main_components_container` are runtime-visible and addon-patched, but their final offset/width reservation is not yet fully reflected in computed width metrics,
- shell parity still reports missing `hover`/`focus` coverage and one missing `disabled`/`readonly` branch,
- residue remains broad across backend shell couplings and addon ecosystems.

## Sidebar-aware shell-content reflow pass
The addon proof has now advanced from a fixed sidebar rail into the first real shell-content reflow proof on the clean sandbox.

What changed in this pass:
- `web.WebClient` is restructured by addon XML into a `workspace -> sidebar + content_lane` shell instead of relying on a fixed overlay rail,
- `ActionContainer` now lives in the content lane and is measured there at runtime,
- `MainComponentsContainer` remains addon-patched and shell-aware, with explicit desktop/mobile data markers and parity evidence after rescanning the sandbox source,
- planner output now includes addon overlay targets under `addon_patch_targets`, so the addon-first proof path is explicit in the generated change plan,
- runtime proof now covers two real backend action screens: `/odoo/contacts` and `/odoo/settings`.

What is proven now:
- desktop sidebar width is still a real reserved `296px`,
- desktop content reflows to `1144px` on Contacts and `1144px` on Settings,
- the control panel reflows with the content lane to `1143px`,
- wide desktop expands the content lane to `1624px` while preserving the `296px` sidebar rail,
- responsive proof still collapses the sidebar on tablet/phone and exposes the mobile breadcrumb rail on phone portrait,
- shell state parity is now clean after rescanning the active sandbox source: `verify-state-parity --scope shell` returns `7` checked, `0` failures.

What is still important to interpret carefully:
- the standard runtime probe still reports `.o_v2_shell_main_components_container` with an overlay-like width metric, which is not currently the useful proof signal because the container is empty and non-participating on the proven screens,
- the primary reflow proof signal is now the measured `content_lane`, `action_container`, `control_panel`, `content`, and screen-specific renderer widths,
- residue remains broad across backend shell couplings and cross-scope legacy traces, so the shell is now structurally stronger but not globally de-coupled.

## Overlay robustness pass
The addon proof now includes a bounded secondary-surface verification layer focused on backend overlays rather than broader visual redesign.

What changed in this pass:
- the sidebar proof panel now exposes disposable overlay triggers for a confirmation dialog and a sticky notification,
- the same overlay triggers are available through keyboard shortcuts (`Alt+Shift+D` and `Alt+Shift+N`) so browser probes can exercise dialogs and notifications without relying on desktop-only sidebar visibility,
- planner output for `sidebar-shell` now emits explicit overlay surfaces, runtime selector candidates, and likely failure points for dialog, notification, and search-dropdown scenarios,
- runtime probe selector packs now include `secondary_shell` surfaces such as `.o_notification_manager`, `.o-overlay-container`, `.o_dialog`, `.modal-content`, and `.o_search_bar_menu`,
- desktop shell overrides now realign notification and overlay containers inside the content lane instead of leaving them purely viewport-driven.

What is proven now:
- a real dialog scenario is live on `/odoo/contacts` through the addon-triggered confirmation dialog,
- the dialog runs through the overlay service and is measured inside the sidebar-aware shell with a `672px` dialog width and a `672px` modal-content width,
- runtime focus after one `Tab` lands on the dialog confirm button, so keyboard interaction remains usable in the proof scenario,
- a real notification scenario is live on `/odoo/contacts` through the addon-triggered sticky notification,
- on desktop, `.o_notification_manager` is now measured at `384px` wide with `position: absolute`, which means the notification channel is aligned to the content lane instead of staying globally fixed,
- a real floating menu scenario is proven through the search bar dropdown on `/odoo/contacts`, with `.o_search_bar_menu` measured at `636.656px` width and `position: fixed`,
- responsive proof now exists for the notification channel on `desktop`, `tablet_portrait`, and `phone_portrait`.

What still needs careful interpretation:
- `.o_v2_shell_main_components_container` is runtime-relevant in this pass because it carries notification and overlay channels, but the dialog-specific state marker is still better read through `.o-overlay-container`, `.o-overlay-item`, and `.modal-content` than through a dedicated `data-dialog-state` flag,
- desktop notification alignment is now content-lane-aware, but tablet and phone legitimately fall back to the mobile stack and keep `position: fixed` notifications because the sidebar reservation no longer applies there,
- residue remains broadly backend-heavy, so overlay robustness is now locally proven in the disposable addon path without implying that the whole Odoo shell ecosystem is clean.
