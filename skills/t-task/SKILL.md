---
name: t-task
description: Convert technical design documents into executable phased task plans with ordered work breakdown.
argument-hint: "[任务名称] [--phase <phase>]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Task
  - Write
  - Bash
  - Agent
---

# 任务规划生成

将 `.ai/design/[feature].md` 转化为 `.ai/task/[feature]/` 下的 `phase -> slot -> item` 串行执行计划与 `.state.json`。设计、guide 或 protocol 冲突即停并说明。

## 共享契约路由

- 运行时与需求边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`、`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`
- 决策连续性与暴露门禁：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`
- 设计状态：`${T_TOOLS_ROOT}/protocols/design-contract.md`（`Design State`）
- 阶段/顺序/拆分/上限/测试集中/角色映射：`${T_TOOLS_ROOT}/protocols/task-phase-execution.md`（参数/规划前读 `Phases`、`Slot Order`、`Design Inputs`、`Role Mapping`、`Slot Item Count Limits`）
- 状态与验证证据：`${T_TOOLS_ROOT}/protocols/task-state-contract.md`、`${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`
- subagent 派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`

## 参数与输入/输出契约

| 类别 | 项 | 约束 |
| --- | --- | --- |
| 参数 | `[feature]` / `--phase <phase>` | `[feature]` 必填；`--phase` 缺省选首个 active phase，非法或不适用按 `Phases` 提示，未启用 phase 不生成 |
| 必读上游 | `.ai/design/[feature].md` + §4.2 分模块文档 | 主文档须含目标、范围、交付端范围、跨端契约摘要、测试与验收汇总、文件影响全量汇总（应含现有实现概览、需求/预研引用、Decision Trace；纯技术方案可仅引技术预研，须声明不涉及业务/规则/流程/验收变动）；分模块按 `Design Inputs` 读取，禁猜文件名 |
| 必读上游 | `.ai/design/[feature]/.state.json` | 必须存在且为 `complete`，否则停止并提示恢复 `/t-design [feature]` |
| 必读上游 | `.ai/decision-log/[feature].md` | 存在必读；禁采 `Superseded Decision` |
| 可选上游 | `.ai/task/[feature]/.state.json`、需求/预研文档、`${T_TOOLS_ROOT}/guides/` | 增量状态、按需引用的 `docs/prd/**/*.md` / `.ai/user-stories/**/*.md` / `docs/user-stories/**/*.md` / `.ai/tech-research/**/*.md` 与开发规范 |
| 下游产出 | `.ai/task/[feature]/.state.json` | 含 phase/slot/item 状态，新生成未执行 item 写 `generated`（禁提前置 `pending`） |
| 下游产出 | `<phase>/index.md` | 阶段总览、`Decision ID \| Status \| Task/Item Location \| Notes` 追踪表；无 test slot 时说明测试选择与 dev 验证 |
| 下游产出 | `<phase>/<slot>.md` | Slot manifest：目标边界、`id \| title \| agent \| file` 执行顺序表、上下游摘要（不含完整实现步骤） |
| 下游产出 | `<phase>/<slot>/<ITEM-ID>-*.md` | 可执行 item，符合 `task-phase-execution.md` 的 `Item Contract` |

## 生成流程

1. **前置与决策门禁**：校验设计主文档与 `.state.json == complete`；读 Decision Log 核对 Decision Trace，将 `Must Resolve Before=t-task` 的 Deferred Question 升级为 `needs_user_answer`。凡影响拆分、范围、权限/安全、数据模型、兼容性、验收标准、测试闭环的缺口先按 Topic 查账本，未解则 `AskUserQuestion`（答前禁生成/更新，答后先更新账本与设计）。
2. **阶段与设计裁剪**：解析 `[feature]` 与 `--phase`，检测 `active_phases` 并按 `Design Inputs` 提取当前 phase 最小相关设计上下文（未命中章节记警告，禁编造）；按 `Slot Order` 与 `verification-evidence-contract.md` 判定是否规划 `test` slot（仅跑现有测试/编译/类型检查/构建不建 test slot，dev `Validation` 至少一项可执行验证；需测试角色编写用例/fixture/helper/专项脚本才建）。
3. **串行派发 slot agent**：按 `Slot Order` 与 `Role Mapping`（禁猜角色名）逐 slot 按 `subagent-dispatch.md` 通过 `Agent` 派发。prompt 精简：阶段设计摘要、上游 handoff、验证责任表与 `verification-evidence-contract.md` 路径、目标 guide/protocol 路径、责任闭环识别要求（业务/接口/页面主流程/组件族/测试资产/验收闭环，技术层/文件类型/步骤仅为辅助线索）、输出契约与 `needs_user_answer` 规则（禁复制长篇规范）。
4. **写入前硬校验与落盘**：每个 slot 返回后校验下列门禁，任一不通过即终止该 slot、不写成功状态并要求重生成或合并：
   - 输出字段齐备：`slot`（`dev|test|accept` 匹配被调 agent）、`manifest_target_file`、`manifest_content`、`items[]`（有序，每项含 `id/file/agent/content`）、`self_check`（必填字段/顺序/责任闭环/过度拆分/阶段规则且无未解 P0/P1）。
   - ID 唯一；manifest 表格按 `items` 顺序精确覆盖全部 items，且路径与 `.state.json` 一致；符合 `Item Contract`、拆分阈值、`Slot Item Count Limits`（超限无用户授权拒写）与 `Test Execution Consolidation`；拒收仅按技术层/文件类型/步骤过度拆分、重复验证或不可独立验收的 item。
   - 文档风格：仅写当前交付可执行事实，引用 guide/protocol/agent 路径不复述长篇规则；`Work` 写具体动作、`Validation` 写真实命令/证据、标明失败边界与责任归属、`Handoff` 无交接写 `None`、受决策约束项在 `Goal`/`Handoff` 引稳定 DEC ID。
   - 校验通过后立即落盘当前 slot manifest 与 item 文件，再调用下游 slot。
5. **汇总、闭合扫描与状态写入**：已规划 slot 齐备后生成 `<phase>/index.md`；对本 phase 全部 Markdown（`index.md`、manifest、items）运行 `python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <all-phase-markdown-paths>`，命中项按 `Decision Exposure Gate` 处理，重扫通过前禁交付。同轮写回 `.state.json`（新 item 置 `generated` 并按 `task-state-contract.md` 聚合）。
6. **下一步路由**：复杂/高风险推荐 `/t-task-check [feature] --phase [phase]`；简单任务直接 `/t-run [feature] --phase [phase]`。

## 禁止事项

- 生成或依赖 `agents` 根字段；将 `dev.md`/`test.md`/`accept.md` 当 `/t-run` 直接执行输入。
- 并行生成当前阶段 slot，或未落盘上游 manifest/item 即调用下游 slot agent。
- 在任务文档中复制 guide/protocol/subagent 长篇规则，或写无关通用建议、培训内容与风格偏好。

## 失败处理

| 故障 | 处置 |
| --- | --- |
| 设计文档缺失或状态非 `complete` | 终止，提示先运行或恢复 `/t-design [feature]` |
| slot 输出结构不合格 / 过度拆分 / 超限无授权 | 拒绝写入成功状态，要求重新生成或合并该 slot |
| slot agent 生成失败 | 终止本次生成，不写该 slot 成功状态，返回失败 agent 与原因 |
| slot agent 返回 `needs_user_answer` | 按决策纪律提问，答前禁写该 slot；答后先同步设计/规划依据再重生成 |
