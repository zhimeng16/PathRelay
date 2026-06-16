# Change: harness-bootstrap

## Why

The target project needs a recoverable AI Delivery Harness.

## What Changes

- Install stable entry package.
- Install subagent workflow manifest.
- Install verify, L/G gate, trace archive, MR evidence, rollback and retro conventions.

## Acceptance

- New session can recover by reading `HARNESS_INDEX.md` and `PROJECT_STATE.md`.
- `scripts/verify.sh` checks entry package, manifest integrity, conflicts and gate policy.
- Skill remains a thin pointer.
