# Harness Runtime Notes

The repo loader installs the AI Delivery Harness skeleton. The target project owns all runtime evidence after installation.

## Layers

- OpenSpec: specification source.
- Trellis/repo-local state: task state and journal.
- Superpowers-style workflow: controller / worker / reviewers / verifier.
- Repo Harness: verify, L/G gate, trace, MR, rollback, retro.
