# 卸载与回滚

## 卸载

```bash
# 克隆本仓后，在仓根目录执行
HARNESS_LOADER_BOUNDARY=/path/to/sandbox \
python3 loader-package/tools/harness_loader.py uninstall \
  --target /path/to/sandbox/existing-project
```

卸载只删除 manifest 管理的 Harness 文件。业务文件、用户原有 `README.md`、业务源码 `src/` 不应被删除（Harness 纳管的入口文件如 `AGENTS.md` / `CLAUDE.md` 由 manifest 跟踪、卸载时移除）。需要保留的 `evidence/runs`、`records/mr`、`archive/retro.md` 会归档到 `.harness-archive/`。

## Git 回滚

推荐在安装前创建分支或提交点：

```bash
git switch -c harness-loader-install
git add .
git commit -m "harness: install PathRelay"
```

回滚时优先使用 Git 回到安装前 commit；不要用手工删除替代 rollback evidence。

Git 回滚已纳入 `bash tests/run_smoke.sh` 的自动化检查，测试只在临时目录内创建回滚夹具。
