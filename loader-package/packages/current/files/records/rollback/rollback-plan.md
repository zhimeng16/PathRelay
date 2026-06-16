# Rollback Plan

1. Prefer git rollback to the commit before Harness installation.
2. If using loader uninstall, run `harness_loader.py uninstall --target <project>`.
3. Confirm business smoke test still passes.
4. Preserve `.harness-archive/` as rollback evidence.
