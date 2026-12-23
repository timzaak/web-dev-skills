# Task Check Rubric

## Source Of Truth Boundaries

- 状态字段、状态取值与聚合规则 SSOT：`${T_TOOLS_ROOT}/protocols/task-state-contract.md`。
- phase/slot/item 执行顺序、`active_phases` 与测试集中执行 SSOT：`${T_TOOLS_ROOT}/protocols/task-phase-execution.md`。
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
- 提问前按 Topic 查 Decision Log；获答后先更新账本及拥有该事实的设计/任务文档，再继续评分、生成任务或准入 `/t-run`。未获答前不得输出“可进入下一阶段”结论。
- 已有证据确认的问题记为 P0/P1/P2；待用户裁决问题标 `needs_user_answer`，不扣分、不计入 P0。

## Schema Checks

结构真相以 `${T_TOOLS_ROOT}/protocols/task-state-contract.md` 为准；以下任一缺失或非法即报 `TASK_SCHEMA_INVALID`：

- `feature` 存在；`phase` 属于 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 的 `Phases` 定义的 `supported_phases`（校验前读取）。
- `phases` 包含当前 `active_phases`（不强制未启用阶段），且 `phases[*].status` 存在。
- `tasks[phase]` 存在，其 slot 符合 `task-phase-execution` 的 `Slot Order`；每个 slot 含 `status`/`manifest`/`items`，每个 item 含 `status`/`file`/`agent`。

## Execution Checks

主流程依次核验：

- 设计文档存在、`.state.json` schema 有效、当前 phase 在 `active_phases` 内且目录与状态一致、`index.md` / slot manifest / item 文件齐备。
- 执行顺序与结构：item ID 唯一、路径与 state 一致、manifest 表格自上而下完整覆盖全部 items 且无重复；item 含 `id`/`title`/`agent` 及 `Goal`/`Work`/`Files`/`Validation`/`Handoff` 五章。
- 测试与验证闭环：仅跑现有测试/编译/类型检查/构建归 dev（不据此要求 test slot）；按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 核对受影响业务场景的验证入口、关键断言与承接位置（静态检查不能替代运行验证）；检查新增测试的可观察回归与场景/Demo 覆盖缺口（仅为覆盖率/技术分层/重复路径规划记过度拆分）；测试资产须由合并 item 或后续集中 runner 定向执行（核对 `Expected Test Manifest`，禁默认全量）。
- 拆分与重构边界：slot item 数符合 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 上限或具用户授权证据；大范围重构/旧架构替换/旧模块迁移须含旧代码清理清单并遵循“先删旧实现再改写新结构”；无过度拆分（同一闭环拆成无法独立验收的多 item，或仅跨技术层传递 handoff）。
- 设计与任务一致；调用对应阶段 agents 做专业校验后由主流程复核出终判。

### Context Budget Rules

- **读取顺序**：先读 `.state.json`、当前 phase `index.md` 与 slot manifest，抽取 item 关键字段建轻量 item 表完成结构检查（manifest 顺序覆盖、agent/slot 匹配、测试资产/集中 runner 覆盖）。仅当关键字段缺失/冲突、拆分阈值/职责/一致性存疑、复核 subagent finding 或补齐 P0/P1 证据时读取 item 全文。
- **subagent 上下文裁剪**：按 agent/slot 裁剪，禁止默认传入整 phase 全部 item 全文；仅传相关 item 路径、关键字段摘要、必要片段及顺序相关前序 item 路径。

## Agent Review Contract

- **必填返回字段**：`score`、`findings`、`fixes`、`summary`。
- **评审边界**：仅报影响 `/t-run` 执行、item 可恢复性、设计一致性或验收闭环的问题；P2 文风/命名/排版默认不阻塞且禁升 P0/P1；不得因实现偏好报错（须引任务文档或真源）；同类问题合并为单条并列受影响 item。
- **主流程补全字段**：`status`（`confirmed | disputed | assumption`，需用户裁决时必须标 `needs_user_answer` 并触发 [Clarification Gate](#clarification-gate)，禁降级为 `assumption`）、`task_file`、`source_of_truth`、`repo_evidence`、`why_blocking`、`fix`。

## Scoring

总分 100（各维度分值之和必须恒等于 100）：

| 维度 | 分值 | 评分焦点 |
| --- | ---: | --- |
| 状态文件结构 | 15 | `.state.json` 的 `phase/phases/tasks/slot/items` 结构完整性 |
| 文档完整性 | 15 | `index.md`、slot manifest 与 item 文件齐备性 |
| Item 可执行性 | 20 | 责任闭环清晰、步骤与验证命令明确、失败可定位 |
| 内容一致性 | 20 | 与设计、PRD、用户故事、技术预研、仓库路径及术语一致 |
| 顺序与恢复 | 15 | manifest 顺序明确、handoff 可追溯、失败可恢复 |
| 文档规范 | 10 | Markdown 结构与格式规范 |
| 代码示例质量 | 5 | 示例可读、可执行、无误导 |

## Severity

### P0

出现任一 `confirmed P0` 必须拒绝进入 `/t-run`：

- `.state.json` 缺失/格式错误，或缺失核心 `phase/slot/item` 结构。
- 阶段目录、manifest 或 item 文件缺失；manifest 未覆盖全部 item、含重复 item 或无法确定顺序。
- 当前 phase 不在 `active_phases` 中，或阶段目录与状态文件冲突。
- 各阶段测试资产既未在合并 item 内执行，也未被后续集中 runner 覆盖。
- 业务行为变更仅静态验证且无适用运行验证/后续承接，或未验证场景被计为交付完成。
- 命令、路径或阶段链路经仓库与规范双重核验确认会直接导致 `/t-run` 无法执行。

### P1

- slot 状态与 item 聚合状态不匹配；无 test slot 且 `index` 缺原因或 dev `Validation` 无可执行验证（致 accept 无法核查风险）。
- item 缺关键章节；后续 item 缺 `Handoff` 追溯；设计与任务严重不一致但暂不直接阻塞执行。
- slot item 数超 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 上限且无用户授权证据，或职责/验证/恢复边界可疑无说明。
- item 职责混杂致单次 agent 调用高概率失败，或合并多个弱相关可独立交付/验证的主交付物。
- item 过度拆分（同一责任闭环拆成无法独立验收的多 item、多 item 改同一小文件集重复相同验证、或仅在 DTO/domain/repository/service/route、API/store/page/error/permission 等技术层传递 handoff）。注：item 略大但责任闭环单一、验证定向、失败可定位、顺序清晰、handoff 可恢复时不因规模/步骤数/文件数记 P1。
- 单个 HTTP/API item 覆盖 > 10 endpoints 或混合不同资源域/读写/状态/配置接口致不可恢复；单个 web-demo item 同时建复用 helper 并覆盖多完整用户故事/多业务状态流。
- 大范围重构缺旧代码清理清单（或清单未写删除边界与残留搜索方式），或未按 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` “先删除旧实现再改写新结构”组织。
- 无真实兼容约束（按 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 兼容性来源：PRD、设计、外部 API 契约、数据保留、跨版本部署、用户显式要求均不成立）仍以兼容层、adapter、bridge、fallback、双路径分支或“以后再删”为主路径。

### P2

示例可读性差、Markdown 结构可优化、表达不够具体但不影响执行、item 命名可读性不足。

## Report Requirements

报告仅保留：总分/等级/是否可进入 `/t-run`；用户澄清状态（无阻塞澄清 / 已通过 `AskUserQuestion` 解决 / 等待用户回答）；门禁摘要（状态文件、phase 有效性、item 顺序、manifest/items、agent 集合）；扣分维度摘要；P0/P1/P2 单行清单（`级别 | 文件 | 问题 | 修复`）；待答问题清单（`问题 | 证据 | 需要用户决定什么 | 阻塞的后续动作`）；证据路径或命令摘要（禁止复制完整 agent 输出或命令日志）。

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
