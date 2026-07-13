# PathRelay 产品边界 C 设计

- 日期：2026-07-13
- 状态：产品目标与边界已逐节确认；尚未实施
- 适用范围：AI协作交付系统（PathRelay）的产品定义、内核边界、验收与迁移

## 1. 执行摘要

PathRelay 定义为目标仓原生事实的派生式交付裁决引擎：它只读观察目标仓已经存在的事实，按版本化规则作确定性裁决，并输出可复核的 `ExecutionIntent` 或阻断原因。

PathRelay 不维护第二套 `PROJECT_STATE`、spec、plan 或任务状态；不承载 AI runtime、沙箱、执行调度或模型编排。loader 只负责分发和维护 PathRelay 自身的集成资产。

最终希望形成的协作关系是：AI 在证据充分的直路上继续执行，人只在真正的风险分叉点作判断；任何一方都不能用提示词、漂亮文档或自报结果替代事实。

## 2. 为什么要做

### 2.1 根问题

AI 协作交付最难的问题不是缺少模板、角色或状态文件，而是缺少三个稳定答案：

1. 当前判断究竟基于哪些原生事实？
2. 哪些事实足以继续，哪些情况必须停下或交给人？
3. 原会话消失后，第三方能否复演判断并核验执行结果？

如果每个 Agent、会话或工具都维护自己的项目状态，就会出现副本漂移、冲突失真和人工同步。增加更多模板只能让这套影子状态更完整，不能解决事实权属问题。

### 2.2 PathRelay 的不可替代价值

PathRelay 只承担原生项目工具通常没有共同承担的部分：

- 把异构事实规范化为带来源、版本和 authority 的观察；
- 用无模型、可复演的规则回答是否具备执行条件；
- 把事实、裁决、执行意图和独立验证绑定起来；
- 在事实不足时诚实输出 `unknown`，不把猜测伪装成自动化。

这不是因为路线 C 更轻，而是因为超出这一范围的状态管理、规格管理、Agent runtime 和执行安全已经有各自的原生系统。PathRelay 再拥有一份，只会制造第二正本。

### 2.3 成功定义

产品成功必须同时满足：

- 项目继续使用自己的代码、测试、CI、spec、plan、任务和审批系统作为正本；
- 相同事实与规则产生相同裁决；
- 缺失、冲突或陈旧事实不会自动放行；
- 人工只处理明确的风险分叉，而不是重复搬运现有事实；
- Writer 的自报不能证明成功，结果必须能由独立来源核验；
- 接入和移除 PathRelay 不改变目标项目的业务事实体系。

## 3. 目标与非目标

### 3.1 目标

1. 建立统一但非权威的 native-fact observation contract。
2. 建立确定性、可解释、可版本化的裁决内核。
3. 输出与事实快照、policy 和动作范围精确绑定的 `ExecutionIntent`。
4. 验证外部执行回执的完整性与来源可用性。
5. 保留安全、可逆、兼容旧安装态的 loader 生命周期。

### 3.2 非目标

PathRelay 不负责：

- 创建或维护项目状态、需求、规格、计划、任务与优先级；
- 规定目标项目必须采用 OpenSpec、Trellis 或其他特定工具；
- 固定 controller、worker、reviewer、verifier 等 Agent 角色；
- 托管模型、提示词会话、工具调用、队列、沙箱或执行凭据；
- 代替 PR 审批、CI、发布系统或人工验收；
- 通过生成更多文档宣称项目已经完成。

## 4. 权属模型

| 对象 | 权威所有者 | PathRelay 的权限 |
| --- | --- | --- |
| 代码、测试、CI、spec、plan、任务、审批、发布结果 | 目标项目及其原生系统 | 只读观察与引用 |
| source/authority 声明 | 目标项目治理 | 读取指定 revision；不创建、不更新 |
| policy bundle | PathRelay 版本化发布物；目标项目显式选择版本 | 确定性求值；不把选择结果写成项目状态 |
| fact snapshot、Decision、ExecutionIntent | PathRelay 派生产物 | 可重建、可丢弃、不得成为项目正本 |
| receipt / verification record | 外部原生系统或可选派生审计物 | 只记录受控 reference、digest 和验证结论 |
| AI runtime、Writer、沙箱、执行凭据 | 外部执行系统 | 不拥有、不调度、不强制 |
| package / installed manifest | PathRelay loader | 只描述分发所有权与兼容状态 |

source map 不是 PathRelay 可随意改写的“事实选择器”。它必须属于目标项目的原生治理，并受其正常变更流程保护。policy 必须以不可变版本或 digest 参与裁决；receipt 只回填本次使用的 digest，不能充当下一次裁决输入。

## 5. 最小内核

以下章节使用现在时表达边界 C 的目标态约束，不代表当前 `0.1.0` 已经具备这些能力。

PathRelay 只有三个公开能力边界。

### 5.1 Observe

只读 adapter 从显式允许的原生来源读取事实，解析为带 provenance 的 observation，再生成 canonical snapshot。

最小 observation 至少能表达：事实类别、受控 source reference、不可变 revision、内容 digest、authority、adapter/schema 版本和 freshness 状态。

Observe 不解释项目路线，不把多个来源拼成新的项目状态，也不创建缺失的 spec 或 plan。

### 5.2 Evaluate

Evaluator 是纯函数：

```text
canonical facts + policy revision + explicit evaluation context
  -> EvaluationResult
  -> optional ExecutionIntent
```

求值过程不读取网络、隐藏文件、环境变量、系统时钟、随机数或 LLM 输出。相同输入和 evaluator 版本必须得到字节级等价的 canonical output。

`ExecutionIntent` 是对外部执行器的受限声明，不是可执行命令或安全 capability。它必须绑定 fact snapshot、policy、evaluator、目标 revision、动作范围、前置条件和理由事实。PathRelay 不保证外部执行器遵守它。

### 5.3 Verify Receipt

外部 Writer 可以让目标系统产生 commit、CI run、发布事件或其他原生结果，但 Writer 不能用自己的 `pass` 声明证明成功。

Verifier 通过独立 Reader 从目标系统或独立审计源重新读取结果，并校验其是否与 intent 的对象、revision 和范围一致。结果只能是已验证、无效或来源不可用；来源不可用不能包装成成功。

### 5.4 数据流

```text
目标项目 native facts
  -> Observe + canonicalize
  -> deterministic Evaluate
  -> block / unknown / ExecutionIntent
  -> 外部 Writer（非 PathRelay core）
  -> native execution evidence
  -> independent Verify Receipt
```

## 6. 裁决与人工边界

### 6.1 三态语义

| 结果 | 含义 | 是否产生普通 ExecutionIntent |
| --- | --- | --- |
| `allow` | 所有必需事实可验证且满足 policy | 是 |
| `unknown` | 事实缺失、冲突、陈旧、无法解析或 authority 无法确认 | 否 |
| `block` | 已知事实明确违反 policy 或安全边界 | 否 |

未分类错误默认进入 `unknown`。不存在从异常、冲突、陈旧或 adapter 失败到 `allow` 的降级路径。

### 6.2 Unknown 不可 override

`unknown` 表示系统不知道风险范围，而不是已知风险等待批准。人工不能用审批替代缺失事实；正确动作是补齐或重新读取原生事实，再次 evaluate。

### 6.3 有限人工例外

只有 policy 明确标记为可例外的、已知且低风险的 `block` 才能产生 `human_exception` intent。例外不改写原 Decision，也不得显示为普通 `allow`。

例外必须精确绑定 fact snapshot、policy、目标 revision、action/scope、可验证审批主体、原因和有效期。完整性、身份无效、authority、隐私边界、路径越界和篡改类问题不可例外。

### 6.4 无状态边界

Core 不维护 intent 消费账本、撤销表、幂等键或防重放状态，也不声称撤销能够“立即阻止”外部执行。消费、原子撤销检查和防重放属于外部可信执行域。

当这些运行时事件需要影响新一轮裁决时，它们必须先成为可由 Reader 读取的 native facts。

## 7. Adapter、身份、时间与隐私

### 7.1 Adapter 边界

- Reader adapter 只有发现、读取和校验能力，没有 generic shell、write、trigger、merge 或通用 token 透传接口。
- 本地 adapter 使用路径 allowlist 和只读访问；远端 adapter 使用只读凭据与 endpoint allowlist。
- adapter 必须返回 source、revision、digest、authority 与 adapter version；无法固定 revision 的结果不能单独支持 `allow`。
- Reader 与 Writer 使用不同身份和凭据域。不同 Agent 名称不等于独立身份。

只读是接口与部署约束，不是 PathRelay 能凭文档证明的安全事实。真实接入必须由操作系统、平台权限或凭据范围提供执行证据；无法证明时裁决为 `unknown`。

### 7.2 身份与时间

身份使用来源系统可验证的 subject reference、authority proof、scope 和有效性，不复制凭据或完整身份资料。证据不足为 `unknown`；已确认身份无效、过期或 scope 不匹配为 `block`。

影响结论的时间必须作为显式输入，不能读取隐藏的墙上时钟。事实 freshness、审批有效期和评价时点都要带来源与时区；时间无法验证时为 `unknown`。

### 7.3 隐私最小化

原始业务文档、完整日志、截图、DOM、提示词、个人信息和凭据保留在来源系统。PathRelay 默认只接收最小结构化事实、对普通日志不可解引用但对授权复核者可定位的 opaque reference、digest 和脱敏 metadata。

如果脱敏后的证据不足以判断，结果是 `unknown: insufficient_redacted_evidence`，不能为了提高自动化率默认扩大采集。

派生 receipt 默认输出到 stdout 或 CI artifact。只有目标项目明确选择受版本保护的审计位置时才写入 repo；禁止 `latest` 指针、手工状态汇总，也禁止 evaluator 把旧 receipt 作为权威输入。

## 8. 验收

### 8.1 Conformance suite

| 层级 | 必须证明的内容 |
| --- | --- |
| Unit | facts 规范化、三态 evaluator、intent 绑定、receipt 独立性 |
| Property | 确定性与安全单调性；减少可信证据不能放宽结果 |
| Schema | Facts、Policy、Decision、Intent、Receipt 均版本化并可追溯 |
| Fixtures | allow、unknown、block、有限例外、unknown 例外被拒、Writer 自证被拒 |

必须加入三类变异测试：

1. 只翻转一个决定性事实，裁决必须按 policy 改变；
2. 保持事实不变，增删 README、gates、records 或漂亮结论文档，裁决必须不变；
3. 删除、污染或冲突决定性事实，裁决必须收紧为 `unknown` 或拒绝。

### 8.2 真实 E2E

至少覆盖三类项目：

1. 成熟项目：已有 CI、评审和发布记录，验证 PathRelay 能使用现有事实而不创建影子状态；只使用冻结快照或隔离副本，不修改只读参考仓。
2. 轻量项目：缺少 CI 或标准 PR 流程，验证系统会请求最少原生证据，而不是强迫项目伪装成熟。
3. 故障或恶意项目：冲突事实、伪造 receipt、路径逃逸、过期审批和 adapter 故障均保守失败。

### 8.3 价值指标

不以支持仓库数、文件齐全率、intent 数量、Unknown 率低或自动化比例证明价值。试点只观察：

- 裁决可复演率；
- 不当放行案例；
- 独立证据闭环情况；
- 无效人工介入次数；
- 误阻与等待成本。

样本不足时只报告观察，不宣称提升百分比。

### 8.4 Kill / retreat 条件

出现以下任一情况，停止扩大试点并修复或退回更小边界：

- `unknown` 可被任何默认、人工或实现旁路变为允许；
- Core 写入项目、执行动作或开始承载 runtime；
- Writer 自报在没有独立证据时被判定为成功；
- 相同 facts、policy 和 evaluator 版本产生不同 Decision；
- 真实项目必须维护第二份 state/spec/plan 才能工作；
- 试点只增加接入成本，没有减少不当放行或无效人工介入。

## 9. 当前仓影响与迁移

### 9.1 已验证现状

当前 `0.1.0` package 有 37 个 managed files。按边界 C 审计：

- 9 个需要改造成 native-fact discovery、conformance、policy 或真实 receipt；
- 28 个应停止向新安装分发，包括 `PROJECT_STATE.md`、OpenSpec/Trellis bootstrap、固定 subagents 和项目 records/templates；
- 0 个可以立即删除，因为它们仍属于当前 manifest、验证和历史兼容契约。

逐组路径映射见第 14 节，数量必须由 current manifest 复核，不能在实施时重新解释。

loader 生命周期、manifest/schema/hash、目标边界保护、冲突处理、可逆卸载、负例夹具与历史归档继续保留。

### 9.2 Breaking migration

边界 C 与当前 `0.1.0` 的状态骨架不兼容，必须发布新的 package version，并设置 `breaking=true`、`migration_required=true`。普通 `sync/update` 必须在任何目标文件写入前由 compat gate 停止，不能静默删掉旧 managed files。当前只有 `update` 执行该门禁，`sync` 可以绕过；这是必须先修复并加入回归测试的现状缺口。

显式迁移至少满足：

1. 只读发现旧安装态、用户改动、冲突与可用原生事实；
2. 不把旧状态文件内容导入新的影子模型；
3. 保留用户文件和 legacy 归档，清理另作显式操作；
4. 中断或缺少 adapter/verifier 时无副作用停止；
5. 迁移后重新运行 conformance 和真实 E2E。

修改 current package 前，必须用不可变 release tag 和匹配的 package、loader、schema、tests 快照冻结 `0.1.0` 基线。旧基线验证与边界 C conformance 使用不同命令和输出，避免升级 current 后继续用硬编码 `0.1.0` 的脚本冒充历史回归。

当前 `0.1.0` 的 verify/smoke 只能证明旧行为；在不可变基线落盘前，不能声称它已被长期冻结，更不能用它证明新边界已经实现。

### 9.3 文档信息架构

当前 `docs/` 顶层 13 份发布页（不含 `docs/plans/`）多为短页，并与根入口重复。后续建议收敛为四个公开主题：

1. `docs/README.md`：边界、读者和文档路由；
2. native facts 与 verdict：来源、冲突、裁决和引用格式；
3. loader contract 与 lifecycle：manifest、兼容、安装和卸载；
4. assurance 与 release：conformance、smoke、发布和风险。

根 `README.md` 只保留产品定位、非目标、最短命令和文档链接；`AGENTS.md` 只保留本分发仓的维护不变量、事实路由和验证入口。

## 10. 外部参考的吸收边界

本设计只吸收成熟 Agent 项目的文档治理原则：

- 一个稳定的 Agent 入口，其他入口保持薄引用；
- 用任务到事实源的路由表降低搜索成本；
- 每份文档只有一个职责和一个家；
- 生成物必须指向原始来源，不能成为唯一事实源；
- `AGENTS.md` 只放长期不变量和路由。

不复制参考项目的 runtime 架构、固定工作流、完整文档分类、测试数量、Agent 角色或产品承诺。参考仓始终只读，也不作为 PathRelay 的实现依赖。

## 11. 已知实现缺口

边界迁移前，实施计划必须单独处理已经复现的 loader 契约问题：

- 安装时保留的入口冲突未进入可 resolve 队列；
- 只有 package 版本变化、文件不变时，installed manifest 不更新；
- 新 package 移除 managed file 时缺少 retirement 语义；
- fallback 复制物缺少有效 installed manifest；
- 部分 README 后续命令遗漏 boundary 参数；
- 与 package 内容相同的目标既有文件可能被误认领并在卸载时删除；
- resolve 可能丢失 `preserve_on_uninstall`；
- runtime 未完整执行 schema 的额外字段约束；
- 当前 harness verify 主要检查骨架存在，不能证明 native facts 与裁决语义；
- breaking 或 `migration_required` package 可通过 `sync` 绕过 `update` 的 compat gate；两条路径都必须在任何写入前阻断。
- current 升级后缺少可独立执行的 `0.1.0` 冻结基线；发布前必须保存匹配的 package、loader、schema 与 tests。

这些问题当前均未修复，不得因为设计完成而包装成已实现。

## 12. 决策记录

| 日期 | 决策 |
| --- | --- |
| 2026-07-13 | 选择边界 C：派生式交付裁决引擎，不维护第二套项目状态。 |
| 2026-07-13 | Core 止于确定性裁决与 `ExecutionIntent`；runtime、沙箱和执行强制在外部。 |
| 2026-07-13 | `unknown` 不可人工 override；有限例外只处理 policy 明示的已知低风险 `block`。 |
| 2026-07-13 | 使用 conformance、三类真实 E2E、价值指标和 kill criteria 验收，不再以文件存在证明能力。 |

## 13. 尚待实施阶段决定

以下选择不得改变本文边界，可在实施计划中用测试驱动确定：

- policy 表达格式与版本兼容规则；
- adapter protocol 和首批受支持的 native sources；
- receipt 的默认输出介质与私有命名空间；
- 显式迁移命令、目标 package version 与 retired-file 处置交互；
- 试点仓样本与脱敏基线。

在正式实施前，应先把本文转成逐步执行计划；任何代码或 package 变更都必须能指回本文目标、不变量与验收条件。

## 14. Current package 逐组处置映射

本表冻结 37 个 current managed files 的目标处置。`transform` 表示能力保留但语义重做；`retire` 表示停止向新安装分发，但旧安装、归档和显式迁移仍需兼容。

| 路径 | 数量 | 处置 | 理由 |
| --- | ---: | --- | --- |
| `AGENTS.md`、`CLAUDE.md` | 2 | transform | 若继续分发，只能作为薄的事实发现与 conformance 入口。 |
| `INSTALL.md` | 1 | transform | 改为 install receipt、native facts 发现与 conformance 指引。 |
| `gates/LG-gates.md`、`gates/approval-policy.json` | 2 | transform | 从文件存在门禁改成版本化裁决 policy。 |
| `scripts/harness_verify.py`、`scripts/verify.sh` | 2 | transform | 从骨架存在检查改成 native-fact conformance。 |
| `records/rollback/rollback-plan.md` | 1 | transform | 收敛为 loader receipt 中的回退元数据，不再充当项目计划。 |
| `review/verifier-report.md` | 1 | transform | 由真实 verification record 替代空模板。 |
| `AI_AGENT_GUIDE.md`、`HARNESS_INDEX.md`、`PROJECT_STATE.md` | 3 | retire | 固定入口与项目状态构成第二正本。 |
| `.trellis/tasks/harness-bootstrap/prd.md`、`.trellis/tasks/harness-bootstrap/task.json` | 2 | retire | 不再预制目标项目的 PRD 与任务状态。 |
| `openspec/changes/harness-bootstrap/proposal.md` | 1 | retire | 不再预制目标项目规格。 |
| `archive/retro.md`、`records/latest.md`、`records/mr/0001-harness-loader.md` | 3 | retire | 不再预制项目复盘、最新状态与 MR 证据。 |
| `docs/harness.md` | 1 | retire | 不随安装复制 runtime 方法论。 |
| `skill/SKILL.md` | 1 | retire | AI runtime/skill integration 不属于 core package。 |
| `subagents/manifest.md` | 1 | retire | 不再固定 Agent 角色编排。 |
| `subagents/*/{input.md,output.md,status.json}` | 15 | retire | 不再预建五个角色的运行态工作区。 |
| `templates/issue-template.md` | 1 | retire | 保持目标项目原生 issue 流程。 |
| 合计 | 37 | 9 transform / 28 retire | 0 immediate delete。 |

## 15. 过度工程审计结论

当前仓最显著的可删复杂度只有两项：

- 新版本退出五个固定 subagent 工作区及 16 个 scaffold 文件；当前共 144 行，真实派发时由外部执行工具按实际需要产生运行记录。
- `tests/fixtures/legacy-package/` 与 `loader-package/packages/archive/v1/` 当前字节级一致，共重复 610 行。实施计划应验证测试隔离与历史语义后，让 smoke 直接使用冻结归档；验证前不删除 fixture。

理论净减少为 754 行、0 个依赖。其余 loader、schema、负例、归档和生命周期测试承担真实契约，不应为了数字继续裁剪。
