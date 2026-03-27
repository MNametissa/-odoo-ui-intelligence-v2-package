# State Parity Spec

## Goal
Ensure transformations do not leave hover/focus/active/selected/disabled/mobile gaps.

## Implemented now
The verifier produces:
- checked component count,
- components with missing essential states,
- severity summaries.

## Required Codex extension
Codex must connect this to:
- live browser checks,
- screenshot diffs,
- breakpoint-aware parity checks,
- whitelist/expected-state exceptions,
- scenario-specific parity gates.
