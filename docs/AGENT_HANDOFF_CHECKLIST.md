# Agent Handoff Checklist

Before Codex starts implementation on the local Odoo source tree:
- [ ] validate the packaged registry
- [ ] build the V2 artifacts
- [ ] read `AGENT.md` and `specs/`
- [ ] confirm local `odoo19c` source path
- [ ] confirm `artifacts/source-roots.json` matches the intended local Odoo and comparative roots
- [ ] if the reference tree is dirty, create a clean sandbox from the local ZIP instead of patching core directly
- [ ] route transformation work through a disposable addon copied into the sandbox
- [ ] confirm live Odoo test instance credentials or launch process
- [ ] choose a concrete transformation request
- [ ] run preflight planning and residue detection

Before Codex declares a change complete:
- [ ] update the registry or scenario artifacts if needed
- [ ] run residue detection again
- [ ] run state parity verification
- [ ] run runtime/responsive checks on the changed surfaces
- [ ] if the pass is shell-related, capture at least one real action screen with control panel, breadcrumbs, and active content
- [ ] if the pass is shell-reflow related, capture at least two real action screens and record the measured sidebar/content widths
- [ ] if the pass touches overlays or secondary shell surfaces, prove at least one dialog/modal, one floating menu, and one shell-mounted overlay channel
- [ ] if overlay robustness is under review, record whether notifications and overlay containers stay content-lane-aware on desktop or intentionally fall back on mobile
- [ ] if runtime proof produces screenshots, copy the selected final screenshots to `~/Images/odoo-ui`
- [ ] stop the sandbox server and drop the disposable test database when the proof pass is finished
- [ ] update `backlogs/`
- [ ] record remaining risks honestly
