# 无工具 fallback

如果目标环境不能运行 loader，可复制 `loader-package/packages/current/files/` 到目标项目，然后保留 `HARNESS_INDEX.md`、`PROJECT_STATE.md`、`scripts/verify.sh` 作为入口。fallback 不提供 manifest-managed sync/rollback 能力，后续应尽快由 loader 接管。
