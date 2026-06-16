# AGENTS.md — Codex / OpenAI Agent 入口

先读公共入口 `AI_AGENT_GUIDE.md`，再读 `HARNESS_INDEX.md` 和 `PROJECT_STATE.md`。
通用协作规则、入口读取顺序、正本约束都在 `AI_AGENT_GUIDE.md`，本文件不复制。

## Codex 专属

- 执行 / 跑测试 / 可行性验证类任务由 Codex 承接；按 `subagents/` 模板留 input / output / status。
- 可自开多子 Agent（Leader / Worker / Verifier）自查自纠后再回报。
- 关键改动（schema / 鉴权 / 支付 / 跨模块）回报需附 diff 与 verify 证据，人最终拍板。
- 统一验证入口 `scripts/verify.sh`，未过不交付。
