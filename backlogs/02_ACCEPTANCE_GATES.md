# Acceptance Gates

## Gate 1 — Registry truth
- registry validates
- V2 artifacts build successfully
- local `odoo19c` source scope recorded

## Gate 2 — Planning truth
- a request produces a plan
- impacted paths are concrete
- patch order exists
- verification commands exist

## Gate 3 — Residue truth
- residue report exists
- report/dark/backend scope explicitly handled
- no critical residue remains outside whitelist

## Gate 4 — State truth
- hover/focus/selected/mobile checks reviewed
- high-severity parity gaps closed or whitelisted

## Gate 5 — Runtime truth
- at least one live scenario passes on a local Odoo instance
