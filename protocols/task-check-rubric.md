# Task Check Rubric

## Source Of Truth Boundaries

- 状态字段、状态取值与聚合规则 SSOT：`${T_TOOLS_ROOT}/protocols/super-run-state-contract.md`。
- 阶段顺序、`active_phases` 与角色映射 SSOT：`${T_TOOLS_ROOT}/protocols/task-phase-execution.md`。
- 评分、严重度、报告字段与硬门禁 SSOT：本协议。下游仅引用，不得复制冲突规则。

## Evidence Priority

`docs/`、`.ai/tech-research/`、`${T_TOOLS_ROOT}/guides/` 与仓库实际文件 > 当前 phase 任务文档 > subagent 评审意见

- subagent 仅提供候选问题，不作最终裁决；可从仓库核实的事实必须由主流程复核。
- 规范冲突能由真源/仓库事实裁决则按事实记录；必须由用户决策的进入 [Clarification Gate](#clarification-gate)，不得仅降级为 P0/P1/P2。

## Clarification Gate

查重、Decision Log 更新与完成态遵循 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`。

凡影响任务可执行性、拆分方向、交付范围、权限/安全边界、数据模型、兼容性策略、验收标准或测试闭环，且无法从真源文档、仓库事实或用户既有上下文裁决的问题，必须停止当前阶段并调用 `AskUserQuestion`：

- 严禁仅记入 P0/P1/P2、风险表或假设列表后继续推进。
- 问题须具体可答，包含冲突证据、待决选项及不回答将阻塞的后续动作。
- 提问前按 Topic 查 Decision Log；获答后更新账本，若需改动计划或设计则交回对应入口，复核后再评分或准入 `/t-run`。未获答前不得输出“可进入下一阶段”结论。
- 已有证据确认的问题记为 P0/P1/P2；待用户裁决问题标 `needs_user_answer`，不扣分、不计入 P0。

## Schema Checks

按状态契约的 State Shape、Status Rules 和阶段协议校验目标阶段、任务顺序、角色、状态聚合与证据。非法结构报 `TASK_SCHEMA_INVALID`。仅检查已规划阶段，允许 `current_phase` 为空。

## Execution Checks

- 按 Design Source Gate、Phase Plan Contract 和 Phase Resources 核对阶段计划、设计来源、决策、真实路径、角色资源及恢复点。重构与 Demo 按阶段协议核对清理范围和定稿依据。
- 按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 核对验证命令、关键断言、跨阶段承接与验收独立性。区分待执行计划与已完成证据。

## Agent Review Contract

- **必填返回字段**：`score`、`findings`、`fixes`、`summary`。
- **评审边界**：仅报影响 `/t-run` 执行、任务可恢复性、设计一致性或验收闭环的问题；P2 文风/命名/排版默认不阻塞且禁升 P0/P1；不得因实现偏好报错（须引任务文档或真源）；同类问题合并为单条并列受影响任务。
- **主流程补全字段**：`status`（`confirmed | disputed | assumption`，需用户裁决时必须标 `needs_user_answer` 并触发 [Clarification Gate](#clarification-gate)，禁降级为 `assumption`）、`task_file`、`source_of_truth`、`repo_evidence`、`why_blocking`、`fix`。

## Scoring

总分 100（各维度分值之和必须恒等于 100）：

| 维度 | 分值 | 评分焦点 |
| --- | ---: | --- |
| 状态文件结构 | 15 | `.state.json` 的 `phases.<phase>.tasks` 结构完整性 |
| 文档完整性 | 15 | 阶段计划、来源与角色资源齐备性 |
| 任务可执行性 | 20 | 责任闭环清晰、步骤与验证命令明确、失败可定位 |
| 内容一致性 | 20 | 与设计、PRD、用户故事、技术预研、仓库路径及术语一致 |
| 顺序与恢复 | 15 | 任务顺序明确、handoff 可追溯、失败可恢复 |
| 文档规范 | 10 | Markdown 结构与格式规范 |
| 代码示例质量 | 5 | 示例可读、可执行、无误导 |

## Severity

### P0

出现任一 `confirmed P0` 必须拒绝进入 `/t-run`：

- 状态、阶段计划或设计来源无效，导致任务无法安全执行或恢复。
- 交互式 Demo 缺有效定稿依据，或验收缺失、失去独立性。
- 业务行为变更仅静态验证且无适用运行验证/后续承接，或未验证场景被计为交付完成。
- 命令、路径或阶段链路经仓库与规范双重核验确认会直接导致 `/t-run` 无法执行。

### P1

- 任务与设计不一致、职责混杂、缺交接或必要验证说明，尚未直接阻塞执行。
- 重构缺清理范围、残留检查或保留旧路径的真实兼容依据。

### P2

示例可读性差、Markdown 结构可优化、表达不够具体但不影响执行、任务命名可读性不足。

## Report Requirements

报告仅保留：总分/等级/是否可进入 `/t-run`；用户澄清状态（无阻塞澄清 / 已通过 `AskUserQuestion` 解决 / 等待用户回答）；门禁摘要（状态文件、phase 有效性、任务顺序、阶段计划、agent 集合）；扣分维度摘要；P0/P1/P2 单行清单（`级别 | 文件 | 问题 | 修复`）；待答问题清单（`问题 | 证据 | 需要用户决定什么 | 阻塞的后续动作`）；证据路径或命令摘要（禁止复制完整 agent 输出或命令日志）。

| 分数段 | 等级与准入建议 |
| --- | --- |
| `90-100` | 优秀，可进入实施 |
| `75-89` | 良好，无 `confirmed P0` 时可进入实施 |
| `60-74` | 需改进，有 `confirmed P0` 必先修 |
| `<60` | 不合格，建议重新规划 |

## Hard Gates

- 分项分值之和必须等于 `100`；每个扣分项须有文件定位；每个 P0/P1 须同时具备任务文档证据与真源证据。
- `confirmed P0 > 0` 或存在 `needs_user_answer` 时严禁进入 `/t-run`（后者须先通过 `AskUserQuestion` 闭合）。
- `disputed` 与 `assumption` 不计入 P0；P2 不阻塞 `/t-run`。
