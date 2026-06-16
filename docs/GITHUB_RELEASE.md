# GitHub 发布说明

当前尚未执行远端发布。

建议流程：

```bash
git init -b main
git add .
git commit -m "release: PathRelay 0.1.0"
git remote add origin <repo-url>
git push -u origin main
```

发布内容应包含：正式 loader、当前装载包 `packages/current`、历史归档包 `packages/archive`、回归夹具 `tests/fixtures/legacy-package`、schema、tests、thin Skill、安装/升级/卸载说明。
