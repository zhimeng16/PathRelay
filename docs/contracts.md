# 契约与兼容

AI协作交付系统依赖 manifest 契约保证安装、升级、冲突处理和卸载可复现。

## package manifest

`package-manifest.json` 描述一个装载包包含哪些文件、每个文件的 hash、卸载时是否保留，以及 current 包中的角色分类。

current 包要求：

- `manifest_version: 1`
- `package: "PathRelay"`
- `version: "0.1.0"`
- `compat.breaking: false`
- `compat.migration_required: false`
- `compat.min_loader: "0.1.0"`

## installed manifest

目标项目的 `.harness/manifest.json` 记录已安装版本、managed files、冲突队列和生成文件。它配套 `.harness/manifest.sha256` 防止安装态被静默篡改。

旧格式 `real-loader-v1` 仍由兼容逻辑识别，用于验证升级路径。
