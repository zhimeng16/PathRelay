# 升级说明

## 升级到当前装载包

```bash
# 克隆本仓后，在仓根目录执行
HARNESS_LOADER_BOUNDARY=/path/to/sandbox \
python3 loader-package/tools/harness_loader.py update \
  --target /path/to/sandbox/existing-project \
  --package loader-package/packages/current
```

规则：

- `update` 会先检查 package compat，再复用 `sync` 执行升级。
- 未被用户修改的 managed 文件自动升级。
- 用户修改过的 managed 文件不覆盖，进入 `.harness-conflicts/sync/`。
- `records/loader/update-report.json` 和 `evidence/drift-report.json` 必须落盘。
- 冲突解决后运行 `python3 scripts/harness_verify.py`。

## 冲突解决

```bash
HARNESS_LOADER_BOUNDARY=/path/to/sandbox \
python3 loader-package/tools/harness_loader.py resolve \
  --target /path/to/sandbox/existing-project \
  --strategy incoming \
  --path PROJECT_STATE.md
```
