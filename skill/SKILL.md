---
name: PathRelay
description: 使用 PathRelay 正式装载包。只作为薄操作入口，不承载 Harness 正本。
---

# PathRelay Skill

先读取目标项目内的 `HARNESS_INDEX.md` 和 `PROJECT_STATE.md`。如果目标项目未装载 Harness，克隆本仓后在仓根目录执行：

常用命令：

```bash
HARNESS_LOADER_BOUNDARY=/path/to/sandbox \
python3 loader-package/tools/harness_loader.py install \
  --target /path/to/sandbox/existing-project \
  --package loader-package/packages/current
```

本 Skill 不能重写规格、状态、验收标准或正本方案；这些必须以目标 repo-local 入口包为准。
