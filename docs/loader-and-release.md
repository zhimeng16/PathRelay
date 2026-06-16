# 装载与发布

本仓保留 loader 作为技术概念：它是把 AI协作交付系统入口包写入目标项目的装载器，不是产品名后缀。

## 装载器职责

- 读取 package manifest。
- 校验 package 文件 hash。
- 限制写入边界。
- 对目标项目做 pre-install scan。
- 写入 managed files。
- 保存安装态 manifest 与 hash。
- 处理升级冲突。
- 执行卸载和证据归档。

## 发布职责

发布物包括装载器源码、当前装载包、历史包、schema、测试夹具、验证脚本、薄 Skill 和公开 docs。私有路线图、特定项目验证场和原始协作笔记不进入公开发布层。
