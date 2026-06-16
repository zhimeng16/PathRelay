# AI协作交付系统方法论索引

本目录是 AI协作交付系统的公开方法论发布正本。内容只描述通用工程方法，不承载任何具体项目计划、客户信息或私有协作记录。

## 阅读顺序

1. [正本边界](source-of-truth.md)
2. [入口上下文](entry-context.md)
3. [工作循环](operating-loop.md)
4. [执行掌控分级](execution-control.md)
5. [门禁分级](gate-policy.md)
6. [完成判定](donewhen.md)
7. [契约与兼容](contracts.md)
8. [留痕与证据](records.md)
9. [装载与发布](loader-and-release.md)
10. [验证与 smoke](verification-and-smoke.md)

## 发布原则

- `docs/` 是公开发布层；入口文件只链接，不复制全文。
- 文档使用普通 Markdown 链接，不使用 Obsidian wikilink。
- 不保留 frontmatter。
- 示例统一写成“示例项目”或“目标项目”。
- 项目路线图、特定验证场和私有协作记录不进入本目录。
