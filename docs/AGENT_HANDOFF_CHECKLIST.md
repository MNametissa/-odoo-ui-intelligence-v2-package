# Agent Handoff Checklist

Before Codex starts implementation on the local Odoo source tree:
- [ ] validate the packaged registry
- [ ] build the V2 artifacts
- [ ] read `AGENT.md` and `specs/`
- [ ] confirm local `odoo19c` source path
- [ ] confirm live Odoo test instance credentials or launch process
- [ ] choose a concrete transformation request
- [ ] run preflight planning and residue detection

Before Codex declares a change complete:
- [ ] update the registry or scenario artifacts if needed
- [ ] run residue detection again
- [ ] run state parity verification
- [ ] run runtime/responsive checks on the changed surfaces
- [ ] update `backlogs/`
- [ ] record remaining risks honestly
