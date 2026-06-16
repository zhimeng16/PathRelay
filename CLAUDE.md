@AGENTS.md

# Claude Code Notes

- 先遵守 `AGENTS.md`；这里仅记录 Claude Code 差异。
- 长程、多文件、调研或验收任务优先拆 Leader / Worker / Verifier。
- 子代理产物必须由主会话读取关键文件或验证结果后再采信。
- 不把 `docs/` 方法论全文复制进对话入口；按需读链接。
- 改 package `files/` 后必须同步 manifest hash。
- 交付前必须跑相关最小验证；不能跑就明说。
