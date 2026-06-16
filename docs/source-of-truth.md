# 正本边界

AI协作交付系统把“怎么协作”和“项目当前事实”分开。装载器提供入口包、门禁、验证和记录结构；目标项目自己的规格、任务、证据和代码仍以目标 repo 内文件为准。

## 分层

- 产品与安装说明：仓根 `README.md`、`INSTALL.md`、`UPGRADE.md`、`UNINSTALL.md`。
- 方法论发布：`docs/`。
- package 契约：`schemas/package-manifest.schema.json`。
- 安装态契约：`schemas/installed-manifest.schema.json`。
- 当前装载包：`loader-package/packages/current/`。
- 历史包：`loader-package/packages/archive/`。
- 目标项目事实：目标 repo 内 `HARNESS_INDEX.md`、`PROJECT_STATE.md`、OpenSpec、records 和 evidence。

## 规则

入口文件不复制长方法论。长文档进入 `docs/`，目标项目状态进入目标 repo，仓外讨论不能替代 repo 内证据。
