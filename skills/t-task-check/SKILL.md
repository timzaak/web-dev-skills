---
name: t-task-check
description: Review an existing t-run phase plan for executability and consistency. Use for optional scoring, not execution or acceptance.
argument-hint: "[任务名称] [--phase <phase>]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Bash
  - Task
  - Write
  - Agent
---

# 任务规划质量检查

可选检查已有的 `t-run` 阶段计划，只写质量报告和必要的决策记录，不执行任务、不推进状态、不替代 accept。

## 共享契约路由

- 运行时与需求边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`、`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`
- 决策连续性：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`
- 评分、严重度、Schema/Execution 检查、澄清门禁与报告结构（SSOT）：`${T_TOOLS_ROOT}/protocols/task-check-rubric.md`
- 阶段顺序、角色映射与状态结构：`${T_TOOLS_ROOT}/protocols/task-phase-execution.md`、`${T_TOOLS_ROOT}/protocols/super-run-state-contract.md`
- subagent 派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`

## 检查与恢复

1. 读取 `.ai/super-run/<feature>/.state.json`。优先使用指定的 `--phase`，否则取 `current_phase`。无当前阶段时列出已规划阶段，请用户指定。状态或计划缺失、损坏时报告路径，按状态契约的 Failure Rules 提示恢复，不代为启动执行。
2. 按 rubric 的 Schema Checks 与 Execution Checks 检查 `<phase>.md`，按 Source Trace 核对设计、需求和决策。运行 `python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <阶段计划路径>`，核对 Decision Trace。
3. 按 Role Mapping 派发已规划角色做只读评审，仅传相关任务、上游交接和验证依据。复核候选问题，按 Clarification Gate 处理待裁决项。
4. 按 rubric 评分并核对证据，写 `.ai/quality/task-check-<feature>-<YYYYMMDD-HHMMSS>.md`。报告修复建议和复查命令，允许继续时提示 `/t-run <feature> --phase <phase>`。
