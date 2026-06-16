# AI协作交付系统 (PathRelay)

> Experimental early-preview（0.x）：本项目按 AS IS 提供，不承诺稳定 API；0.x 阶段可能随时引入 breaking change。

AI协作交付系统（PathRelay）的正式装载层。它负责把 repo-local 协作入口、治理门禁、验证脚本和可回滚记录装入目标项目；目标项目自己的规格、状态和证据仍以目标 repo 内文件为准。

本仓库是 AI协作交付系统的装载器分发包，不是任何业务项目的第二正本。

## 这是什么 / 何时用

当团队用 AI agent 参与软件交付，并希望给每个代码仓补上可复现工程外壳时，使用 AI协作交付系统。它把规格层、状态层、门禁层、留痕层和 agent 入口文件装入目标仓，让 AI 协作不只停留在聊天记录里。

## 支持的 agent 入口

- Claude Code：通过目标仓 `CLAUDE.md` 进入。
- Codex CLI / OpenAI Agent：通过目标仓 `AGENTS.md` 进入。
- 其他 AI 工具：读取 `AI_AGENT_GUIDE.md`、`HARNESS_INDEX.md`、`PROJECT_STATE.md` 后按同一正本约束协作。

## 能力

- `install`：扫描已有项目，写入 Harness 文件，已有业务文件不覆盖，冲突进入 `.harness-conflicts/`。
- `sync`：按 manifest 从已装版本升级到当前装载包，未改 managed 文件自动更新，用户改过的 managed 文件进入 conflict queue。
- `update`：先执行 compat gate，再复用 `sync` 升级到当前装载包。
- `resolve`：显式解决冲突后更新 manifest hash。
- `uninstall`：只删除 manifest 管理的 Harness 文件，保留业务文件和需要归档的 evidence / MR / retro。
- `verify`：检查 package 结构、manifest hash、源码编译和真实 smoke lifecycle。

## 治理四件套

- 规格：`openspec/changes/<change>/proposal.md`
- 状态：`PROJECT_STATE.md` + `.trellis/tasks/<task>/task.json`
- 门禁：`gates/LG-gates.md` + `gates/approval-policy.json`
- 证据：`records/latest.md` + `evidence/runs/`

## 快速命令

```bash
# 克隆本仓后，在仓根目录执行
./scripts/verify.sh

HARNESS_LOADER_BOUNDARY=/path/to/sandbox \
python3 loader-package/tools/harness_loader.py install \
  --target /path/to/sandbox/existing-project \
  --package loader-package/packages/current
```

`HARNESS_LOADER_BOUNDARY` 是写入边界。未设置时默认当前工作目录，防止 loader 被误用于不受控路径。

## 当前状态

- current package version：`0.1.0`
- experimental / early-preview：API、manifest 与装载内容仍可能调整。
- 待补：真实项目代码级复验、GitHub 远端发布、生产环境 Trellis hook 启用复验。
