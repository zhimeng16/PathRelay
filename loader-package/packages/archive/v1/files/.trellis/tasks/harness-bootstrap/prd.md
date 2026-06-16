# Harness Bootstrap PRD

## Goal

Use the loaded Harness to run one real software change with evidence.

## Acceptance

- Spec exists under `openspec/changes/`.
- Task state is updated.
- Worker and verifier artifacts are persisted.
- `scripts/verify.sh` passes or records explicit blocker.
- `archive/retro.md` links evidence artifacts.
