# AI Delivery Harness

先读 `HARNESS_INDEX.md` 和 `PROJECT_STATE.md`。不要把 Skill、聊天记录或外部提示词当第二正本。

## 工作规则

- OpenSpec 是规格事实源。
- Trellis/repo-local task 是状态层。
- subagents 目录记录 controller / worker / reviewer / verifier 的输入、输出和状态。
- `scripts/verify.sh` 是统一验证入口。
- evidence、MR、rollback、retro 必须形成可追溯证据链。
