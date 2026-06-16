<!-- HARNESS-COMMON-CANON -->
# AI Agent Guide — PathRelay 公共入口

本文件是所有 AI 工具协作本项目时共同遵守的公共入口说明，**不是项目状态正本**。
项目状态以 `HARNESS_INDEX.md` / `PROJECT_STATE.md` / OpenSpec / Trellis / records / evidence 为准。

## 入口读取顺序

1. 本文件 `AI_AGENT_GUIDE.md` —— 公共协作规则与正本约束
2. `HARNESS_INDEX.md` —— 入口包索引与恢复顺序
3. `PROJECT_STATE.md` —— 当前阶段、验证结果、下一步
4. `openspec/changes/<change>/proposal.md` —— 规格事实源
5. `.trellis/tasks/<task>/task.json` —— 当前任务状态
6. `records/latest.md` / `evidence/runs/` —— 最近留痕与证据

工具专用入口：Codex / OpenAI Agent 读 `AGENTS.md`，Claude Code 读 `CLAUDE.md`；两者都必须先经过本文件，再读上面的入口包。

## 不制造第二正本

- 规格正本 = OpenSpec；状态正本 = `PROJECT_STATE.md` + Trellis/task；证据 = records / evidence。
- 任何 Skill、聊天记录、外部提示词、工具专用入口都**不得**复制或改写上述正本内容，只能指向它们。
- 本文件只承载“如何协作”，不承载“项目现在是什么状态”。

## 共同约束（OpenSpec / Trellis / subagents / verify / trace / rollback）

- OpenSpec 是规格事实源；改规格先改 OpenSpec。
- Trellis（或 repo-local fallback）是任务状态层。
- `subagents/` 记录 controller / worker / reviewer / verifier 的 input / output / status。
- `scripts/verify.sh` 是统一验证入口；verify 未过不得交付。
- evidence / MR / rollback / retro 必须形成可追溯证据链。
- rollback 优先用 git 回到装载前 commit，保留 `.harness-archive/` 作证据。

## 协作通用规则

- 先读入口包再动手；先结论后理由。
- 多 Agent 分工：Leader 拆任务、Worker 执行、Verifier 复核，人最终拍板。
- 交付前自检：读 diff、跑最小验证；验证失败先修复再交付，不把失败包装成完成。
