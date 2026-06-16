# Harness Index

本文件是目标项目装载 PathRelay 后的稳定入口包索引。

## 当前状态

- 装载层：PathRelay 装载层。
- 规格事实源：OpenSpec。
- 状态层：Trellis 或 repo-local fallback。
- 执行纪律：Superpowers-style controller / worker / reviewer / verifier。
- 工程闭环：verify、L/G gate、trace、MR evidence、rollback、retro。

## 治理四件套

- 规格：`openspec/changes/<change>/proposal.md`
- 状态：`PROJECT_STATE.md` + `.trellis/tasks/<task>/task.json`
- 门禁：`gates/LG-gates.md` + `gates/approval-policy.json`
- 证据：`records/latest.md` + `evidence/runs/`

## 有界稳定入口包

预算：<= 40k tokens。入口包职责稳定，每轮更新摘要和索引，不把全量日志塞入入口。

| 文件 | 职责 |
|---|---|
| `HARNESS_INDEX.md` | 入口包索引和恢复顺序 |
| `PROJECT_STATE.md` | 当前阶段、验证结果、下一步 |
| `openspec/changes/harness-bootstrap/proposal.md` | 规格事实源入口 |
| `.trellis/tasks/harness-bootstrap/task.json` | 当前任务状态 |
| `subagents/manifest.md` | 多 Agent 工程化入口 |
| `records/latest.md` | 最近一轮留痕摘要 |
| `review/verifier-report.md` | 独立复核入口 |
| `archive/retro.md` | 复盘和证据链入口 |

## 下一步

读取 `PROJECT_STATE.md`，按 `records/latest.md` 派发下一轮 Worker / Verifier。
