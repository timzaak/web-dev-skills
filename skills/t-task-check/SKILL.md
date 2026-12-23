---
name: t-task-check
description: Validate task plan executability and consistency with a 100-point score and P0/P1/P2 fix list.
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

评估 `.ai/task/[feature]/` 的 `phase -> slot -> item` 可执行性与一致性，按当前阶段调度专业只读 subagent 并按 rubric 输出 100 分量化结果与 P0/P1/P2 清单。可选检查（非 `/t-run` 强制前置），但运行即严格按 rubric 给出准入风险。

## 共享契约路由

- 运行时与需求边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`、`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`
- 决策连续性：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`
- 评分、严重度、Schema/Execution 检查、上下文预算、澄清门禁与报告结构（SSOT）：`${T_TOOLS_ROOT}/protocols/task-check-rubric.md`
- 阶段顺序、角色映射与状态结构：`${T_TOOLS_ROOT}/protocols/task-phase-execution.md`、`${T_TOOLS_ROOT}/protocols/task-state-contract.md`
- subagent 派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`

## 用法与输入范围

`/t-task-check [feature] [--phase <phase>]`（`[feature]` 必填；`--phase` 缺省检查 `.state.json` 当前阶段）。

检查输入：`.ai/design/[feature].md`、`.ai/decision-log/[feature].md`（存在必读）、设计引用的需求/预研来源（`.ai/user-stories/**/*.md`、`docs/user-stories/**/*.md`、`.ai/prd/**/*.md`、`docs/prd/**/*.md`、`.ai/tech-research/**/*.md`）、`.ai/task/[feature]/.state.json` 与 `.ai/task/[feature]/[phase]/`（`index.md`、按 `Slot Order` 校验的已规划 slot manifest 与 item）。

## 执行流程

1. **Schema 与阶段校验**：核对设计存在；读 `Phases` 与 `.state.json`，按 `task-check-rubric.md` 的 `Schema Checks` 与 `task-state-contract.md` 校验（任一缺失/非法报 `TASK_SCHEMA_INVALID`），校验 `--phase` 属 `supported_phases` 且在 `active_phases` 内。item 缺 `Goal/Work/Files/Validation/Handoff` 五章报结构问题并提示重跑 `/t-task [feature] --phase [phase]`。
2. **轻量扫描**：读 `index.md`、manifest，按 rubric `Context Budget Rules` 建轻量 item 表（大型 phase 先 `Grep` 定位，仅疑点/补证时读 item 全文）。
3. **决策闭合**：运行 `python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <all-phase-markdown-paths>`，核对 `index.md` 的 Decision Trace 覆盖相关 Active Decision。
4. **执行与一致性核验**：按 rubric `Execution Checks` 与 `task-phase-execution.md` 检查结构、拆分阈值、上限、测试集中执行与验证闭环（有测试资产核 `Expected Test Manifest` 与真实定向命令，Web Demo 可辅以 `check-test-runner-coverage.py`，无法解析/漏选/零用例不通过；无 test slot 核 `index` 原因与 dev 验证）。纯技术方案可仅追溯技术预研（不因缺 PRD/故事扣 P0）；引用 `.ai/user-stories` 确认草稿路径存在即可，不要求先发布至 `docs/user-stories`。
5. **专业只读 subagent 校验**：按 `subagent-dispatch.md` 与 `Role Mapping` 派发本阶段已规划角色，按 `Context Budget Rules` 裁剪输入：`dev` 仅收 dev item 与直接影响实现的跨 slot 摘要；`test` 仅收 test item、相关 dev `Handoff/Files` 摘要与集中定向测试约束；`accept` 仅收 accept item、顺序相关 runner/dev `Handoff` 摘要与验收约束。
6. **聚合、澄清与报告**：按 rubric 合并同类项，补齐 P0/P1 任务与真源双证据；`needs_user_answer` 走 `Clarification Gate`（查账本 -> `AskUserQuestion` 阻塞提问，答前禁放行 `/t-run`）。生成评分与清单并执行报告一致性自检，写 `.ai/quality/task-check-[feature]-[YYYYMMDD-HHMMSS].md`。
7. **下一步**：通过或风险可接受进入 `/t-run [feature] --phase [phase]`；修复后重跑 `/t-task-check [feature] --phase [phase]`。

## 错误处理

| 错误码 | 触发条件 | 用户可见提示 | 恢复动作 |
| --- | --- | --- | --- |
| `DESIGN_DOC_MISSING` | 设计文档缺失 | 未找到设计文档 | 先运行 `/t-design [feature]` |
| `STATE_FILE_MISSING` | 任务目录或 `.state.json` 缺失 | 状态文件不存在 | 运行 `/t-task [feature] --phase implementation` 重建 |
| `STATE_JSON_INVALID` | `.state.json` 解析失败 | 状态文件解析失败 | 修复 JSON 重试或重建任务目录 |
| `TASK_SCHEMA_INVALID` | 缺 `phase/phases/tasks/status/manifest/items` 字段 | 任务状态结构不完整 | 运行 `/t-task [feature] --phase [phase]` 重建 |
| `PHASE_INVALID` | `--phase` 非 `supported_phases` | 非法阶段 | 按 `Phases` 提示可选阶段后重试 |
| `PHASE_NOT_ACTIVE` | `--phase` 不在 `active_phases` | 当前项目未启用该阶段 | 选用 `.state.json.phases` 已有阶段或重跑 `/t-task` |
| `PHASE_DIR_MISSING` | 阶段目录缺失 | 找不到阶段目录 | 运行 `/t-task [feature] --phase [phase]` 生成 |
| `ITEM_SEQUENCE_INVALID` | manifest 覆盖不全、含重复或顺序不可定 | 子任务执行顺序非法 | 修复或重新生成该阶段 |
| `REPORT_INCONSISTENT` | 严重度、总分、准入结论或问题数矛盾 | 报告自检失败 | 重新聚合证据并重生成报告 |

非阻断信息提示：`PHASE_NOT_CURRENT`（指定阶段非当前阶段，提示后继续）；`PHASE_CHECK_AGENT_SET`（展示实际调用的 agent 集合）。
