# 入口上下文

入口上下文只放每轮协作都必须看到的规则。它的目标是让 AI agent 快速知道该读什么、不能改什么、完成前如何验证。

## 本仓入口

- 仓根 `AGENTS.md`：Codex / OpenAI Agent 的长期规则。
- 仓根 `CLAUDE.md`：Claude Code 的薄入口，指向 `AGENTS.md`。
- `docs/README.md`：方法论索引。
- `README.md`：产品、安装和命令入口。

## 目标项目入口

目标项目被装载后，应优先读取：

1. `AI_AGENT_GUIDE.md`
2. `HARNESS_INDEX.md`
3. `PROJECT_STATE.md`
4. `openspec/changes/<change>/proposal.md`
5. `records/latest.md`

入口不是第二正本。它只告诉协作者如何找到正本。
