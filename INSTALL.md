# 安装说明

## 已有项目安装

```bash
# 克隆本仓后，在仓根目录执行
HARNESS_LOADER_BOUNDARY=/path/to/sandbox \
python3 loader-package/tools/harness_loader.py install \
  --target /path/to/sandbox/existing-project \
  --package loader-package/packages/current

cd /path/to/sandbox/existing-project
python3 scripts/harness_verify.py
```

安装器会执行 pre-install scan。已有业务文件不覆盖；冲突写入 `.harness-conflicts/` 并进入 manifest 记录。

## 新仓模板分发

GitHub 新仓模板路线不直接替代 loader。新仓可以先复制 `loader-package/packages/current/files/`，再使用本 loader 接管 manifest 与升级。

## 薄 Skill 入口

`skill/SKILL.md` 只负责告诉 AI 如何读取 repo-local `HARNESS_INDEX.md`、`PROJECT_STATE.md` 和装载命令，不承载 Harness 正本。
