# CLAUDE.md — Claude Code 入口

先读公共入口 `AI_AGENT_GUIDE.md`，再读 `HARNESS_INDEX.md` 和 `PROJECT_STATE.md`。
通用协作规则、入口读取顺序、正本约束都在 `AI_AGENT_GUIDE.md`，本文件不复制通用规则正文，也不充当其他工具的入口。

## Claude Code 专项

- subagent：复杂 / 长程 / 多文件任务优先开子 Agent 隔离探索；主会话只留决策、结论、证据。子 Agent 产物必须主会话 `ls` + 读 diff 亲核，不轻信“已落盘”。
- hook / slash command / permission：项目自动化行为走 `settings.json` hook；高风险或不可逆工具操作前先确认。
- 交付前自检：读 diff、跑 `scripts/verify.sh`；验证失败先修复再交付。
- 多 Agent 分工：Leader / Worker / Verifier，人最终拍板。
