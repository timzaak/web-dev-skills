---
name: t-run
description: Plan and execute one specified delivery phase after technical design, with persisted recovery and independent read-only acceptance. Use to implement or resume a phase. For an optional review of an existing plan, use t-task-check.
argument-hint: "[任务名称] --phase <phase>"
allowed-tools:
  - Agent
  - AskUserQuestion
  - Read
  - Edit
  - Write
  - Glob
  - Grep
  - Bash
  - WebSearch
  - mcp__context7__resolve-library-id
  - mcp__context7__query-docs
  - mcp__chrome-devtools__list_pages
  - mcp__chrome-devtools__new_page
  - mcp__chrome-devtools__select_page
  - mcp__chrome-devtools__navigate_page
  - mcp__chrome-devtools__click
  - mcp__chrome-devtools__fill
  - mcp__chrome-devtools__press_key
  - mcp__chrome-devtools__resize_page
  - mcp__chrome-devtools__wait_for
  - mcp__chrome-devtools__take_snapshot
  - mcp__chrome-devtools__take_screenshot
  - mcp__chrome-devtools__list_console_messages
  - mcp__chrome-devtools__get_console_message
  - mcp__chrome-devtools__list_network_requests
  - mcp__chrome-devtools__get_network_request
---

# 阶段规划与执行

合并单个 delivery phase 的 `phase -> task` 目标级规划与执行为可恢复闭环：主会话直接承担 `dev`/`test`/修复，`accept` 按共享协议派发只读 subagent（除此之外不调用 subagent）。单次调用仅执行 `--phase` 显式指定的单个 phase，完成后停止并报告剩余 phase，不自动跨 phase。

## 共享契约路由

- 运行时与设计状态：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`、`${T_TOOLS_ROOT}/protocols/design-contract.md`（`Design State`）
- 需求与决策边界：`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`、`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`
- 阶段/输入/角色/顺序：`${T_TOOLS_ROOT}/protocols/task-phase-execution.md`（`Phases`、`Design Inputs`、`Role Mapping`、`Slot Order`，重构时读 `Refactor And Legacy Cleanup`）
- 计划、状态、资源加载、派发与失败规则（SSOT）：`${T_TOOLS_ROOT}/protocols/super-run-state-contract.md`
- 行为验证与证据复核：`${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`

## 参数与前置门禁

| 参数 / 门禁 | 约束 |
| --- | --- |
| `[feature]` | 必填单目录名（允许中英文、数字、空格、下划线、连字符；拒绝路径分隔符、`.`、`..`） |
| `--phase <phase>` | 必填；缺失终止提示 `--phase <phase>`；非法或不适用按 `task-phase-execution.md` 的 `Phases` 提示可选阶段 |
| 设计来源门禁 | `.ai/design/[feature].md` 存在；首次运行 `python "${T_TOOLS_ROOT}/scripts/check-design.py" ".ai/design/[feature].md" --require-complete --json`，恢复按 `Design Source Gate` 核对状态与文档集；失败即停（`t-prd-check`/`t-design-check`/`t-task-check` 非强制前置） |
| 状态隔离 | 严禁读取或修改 `.ai/task/[feature]/` 作为 `t-run` 状态 |
| Demo 阶段 | 规划、恢复或复用前执行 `Phases` 的「AI UX 体验门禁（Demo 前置）」 |
| 已完成阶段重入 | 请求 phase 为 `completed | skipped` 时按 `verification-evidence-contract.md` 核对证据；有效则直接报告结果与待验证项，输入变化按状态协议仅重开受影响 task 与验收，不切其他 phase |

## 来源加载与规划

按 feature 名、设计引用与检索按需定位读取（禁无差别全量加载 PRD/故事/guide）：

1. 读取门禁取得的全部 `design_documents` 与已有 `.ai/super-run/[feature]/`，按 `Design Inputs` 确认当前 phase 输入。
2. 读取相关 `.ai/prd/**/*.md`、`docs/prd/**/*.md`、`.ai/user-stories/**/*.md`、`docs/user-stories/**/*.md`（保留 draft/published 边界）；任何提问前先读 `.ai/decision-log/[feature].md`，按需读 `.ai/decision/[feature].md`、`.ai/tech-research/[feature].md`。
3. 按 `Phases` 规则从设计覆盖矩阵、Operation ID、文件影响表、Decision Trace、代码与配置确定 `active_phases`、task 闭环与真实验证入口；按 `Decision Exposure Gate` 分类缺口，`needs_user_answer` 未解决禁入实现。
4. 按 `super-run-state-contract.md` 创建/更新 `.ai/super-run/[feature]/.state.json`（含 `design_documents`）与 `.ai/super-run/[feature]/[phase].md`（按 `Slot Order`/`Role Mapping`/`Phase Plan Contract`/`Phase Resources` 写入具体 agent 规范、设计输入、验证责任表与命中专项资源；每 task 单一目标闭环，不写长篇逐步指令）。

## 执行循环

循环推进直至 phase 完成或进入真正 `blocked`（仍有可执行 task 时连续推进，不在 task 间例行询问；每显著步骤后落盘完成内容、验证证据、剩余工作与 handoff，中断用同命令恢复）：

1. 按 `Design Source Gate` 核对设计状态与文档集，变化先按协议重规划。
2. 按 `Status Rules` 取首个未完成 task；`blocked` 先核解除条件，未解除即停，不可越过。
3. 按 `Role Loading And Accept Dispatch` 执行：`dev`/`test` 读 `agent_spec` 全文与关联文档在主会话执行；`accept` 串行派发只读 accept subagent 并校验报告结论。
4. 写 `in_progress` -> 执行交付、最小可靠验证与修复 -> 写 `completed` 与证据并聚合 phase。
5. 失败写 `failed` 与证据，有新证据继续闭环，否则按 `Failure Rules` 写 `blocked` 并停止；`accept` 拒绝按 `Test And Acceptance Loop` 重开 `dev` 或已规划 `test` 重验。

## 禁止事项

- 为 `dev`/`test` 调 `Agent`、并行 subagent 或任何隔离上下文调度；`accept` 仅串行派发计划对应只读角色。
- 自动进入、规划或恢复未被本次显式请求的 phase。
- 将 `accept` 改为实现角色或直接修复代码。
- 跳过测试、弱化断言、忽略失败或将 `blocked` 当作完成。
- 无真实兼容约束时保留被设计明确替换的旧路径。

## 完成条件与收尾

同时满足方报告当前 phase 完成：本 phase 全 task `completed | skipped`；设计来源门禁通过且 `sources.design.documents` 与实际一致；计划验证已执行有证据；`accept` 放行（整 phase `skipped` 须有不适用证据）；`.state.json` 已最终聚合。

输出当前 phase、task 状态、主要变更、验证证据与剩余未完成 phase（若含用户交互且尚未完成 `ux-walkthrough`，提示下一步显式执行 `--phase ux-walkthrough`）后停止（剩余 phase 由用户再次显式传 `--phase` 启动）。仅当全部 `active_phases` 完成且按 `verification-evidence-contract.md` 核对全部必要场景均有有效证据时，报告 feature 完成；否则列待验证项并按协议重开承接验收，不宣称交付完成。
