---
name: t-task
description: Break a technical design document down into an executable phase -> slot -> item work breakdown with persisted state and task manifests; use after t-design and before t-run, or use t-super-run to combine planning and execution.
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

# 工作分解（Work Breakdown）

运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（判断产物写入位置或项目事实与插件默认冲突时读）
需求来源边界：`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`（区分草稿与已发布需求来源时读）
决策连续性和用户决策暴露：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`（提问、更新决策日志或处理决策暴露门禁时读）
设计生成状态：`${T_TOOLS_ROOT}/protocols/design-contract.md` 的 Design State 节（校验设计 `.state.json` 时读）

**工作分解（Work Breakdown）**：把交付范围逐层分解为可执行、可验收的工作单元。分解必须服务于边界清楚、验证闭环明确的执行；设计文档、guide 或 protocol 冲突时停止并说明冲突。

影响规划方向的缺口（工作分解、交付范围、权限/安全边界、数据模型、兼容性策略、验收标准、测试闭环）先按 Topic 查 Decision Log；仍未解决时用 `AskUserQuestion` 获取用户裁决，回答前不得生成或更新任务，回答后先更新 Decision Log 和设计文档。slot item 数量超过 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 的默认上限时，同样必须由用户授权后才能写入。

规划测试与验收时读取 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`，把受影响行为的验证入口、关键断言和承接位置写入现有设计测试章节/阶段计划；交付收尾按同一协议核对证据和待验证项。

## 目标

- 从 `.ai/design/[feature].md` 生成 `.ai/task/[feature]/` 任务目录和 `.state.json`。
- 固定使用 `phase -> slot -> item` 三层工作分解结构（Work Breakdown Structure，WBS）：phase 是交付阶段（Delivery Phase），slot 是按执行角色串行执行的任务组，item 是可独立分派、执行与验收的工作单元（Work Item）。生成串行执行的 item 文件；任务清单（Task Manifest）只作导航，不作为执行输入。

## 参数

| 参数 | 说明 |
|---|---|
| `[feature]` | 功能名（必填） |
| `--phase <phase>` | 指定阶段生成；未指定时默认选择第一个 active phase |

## Input Contract

上游输入（来自 `/t-design` 产出）：
- `.ai/design/[feature].md` — 设计主文档（必须存在）
  - 必须包含：目标、范围、交付端范围、跨端契约摘要、测试与验收汇总、文件影响范围全量汇总
  - 应包含：现有实现分析概览、用户故事/PRD/技术可行性调研引用、Decision Trace
  - 纯技术方案设计可只包含技术可行性调研引用，但必须声明不涉及业务逻辑、产品规则、用户可见流程或验收目标变动
- 主文档 §4.2 声明的实际分模块文档。生成当前 phase 时按 Design Inputs 读取，不猜文件名。
- `.ai/design/[feature]/.state.json` — 必须存在且为 `complete`，否则停止并提示恢复 `/t-design [feature]`
- `.ai/decision-log/[feature].md` — 跨阶段决策日志（存在时必须读取；本阶段不得采用 Superseded Decision）

可选输入：
- `.ai/task/[feature]/.state.json` — 已有任务状态（增量生成时）
- `docs/prd/**/*.md`、`.ai/user-stories/**/*.md`、`docs/user-stories/**/*.md`、`.ai/tech-research/**/*.md` — 需求来源
- `${T_TOOLS_ROOT}/guides/` — 开发规范

解析参数和规划阶段前读取 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 的 Phases 与 Slot Order，校验支持值、active phases 和 slot 顺序；非法或不适用时按协议提示可选阶段，未启用的 phase 不参与生成。

## Output Contract

下游产出：
- `.ai/task/[feature]/.state.json` — 任务状态文件，包含 phase/slot/item 层级状态
- `.ai/task/[feature]/<phase>/index.md` — 阶段总览，包含当前 phase 的 Decision Trace
- `.ai/task/[feature]/<phase>/<slot>.md` — 任务清单（Task Manifest）：slot 内 item 的导航与执行顺序
- `.ai/task/[feature]/<phase>/<slot>/<ITEM-ID>-*.md` — 可执行的 item 文件

状态结构、item 字段、slot 顺序、测试集中执行统一参考：

- `${T_TOOLS_ROOT}/protocols/task-state-contract.md`
- `${T_TOOLS_ROOT}/protocols/task-phase-execution.md`

## 生成流程

- 校验 `.ai/design/[feature].md` 存在。读取 Decision Log，核对设计的 Decision Trace，并把 `Must Resolve Before=t-task` 的 Deferred Question 升级为 `needs_user_answer`。
- 解析 `[feature]` 和 `--phase`；按 task-phase-execution 检测 active phases，未传 `--phase` 时选择第一个 active phase。
- 按 task-phase-execution 的 Design Inputs 提取当前 phase 的设计文档最小相关上下文：主文档包含目标范围、交付端范围、跨端契约、测试汇总和文件影响范围。未命中相关章节时记录警告，不得编造设计事实。
- 按 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 判断是否规划 test slot。仅运行现有测试或编译、类型检查、构建时，阶段计划只生成 dev 与 accept；index 说明测试选择和适用的后续 Demo 计划，dev item 的 Validation 至少包含一项可执行验证。需要测试角色编写测试用例、fixture/helper 或专项验证脚本时才规划 test slot。
- 调度 slot agent 前，先要求其识别当前 slot 的责任闭环（Responsibility Closure：可独立交付、独立验证、失败可归因的最小工作范围，如业务能力、接口能力、页面主流程、组件族、测试资产闭环或验收闭环）；技术层、文件类型和实现步骤只作为分解的辅助线索。
- 按当前阶段 slot 串行调度相应 agent（映射见下表），每次调度按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 通过 `Agent` tool 启动。prompt 保持精简：阶段设计摘要、上游交接（Handoff）、验证责任表及 verification-evidence-contract 路径、目标 guide/protocol 路径、责任闭环识别要求、输出字段要求、`needs_user_answer` 规则；不复制 guide、protocol 或 agent 文档中的长篇规则。
- slot agent 返回后按“Agent Output Contract”执行写入前硬校验；校验失败时终止当前 slot，不写入成功状态，要求重新生成该 slot。硬校验通过后写入当前 slot 任务清单和 item 文件，再继续调用下游 slot。
- 当前阶段已规划 slot 齐备后生成 `<phase>/index.md`，用 `Decision ID | Status | Task/Item Location | Notes` 表追踪影响当前 phase 的 Active Decision；没有 test slot 时在 index 中说明测试选择和 dev 验证。
- 收集当前 phase 的 `index.md`、任务清单和 item Markdown，运行 `python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <all-phase-markdown-paths>`；命中项按 Decision Exposure Gate 处理，重新扫描通过前不得交付任务计划。
- 写入或更新 `.state.json`：当前 phase 新生成且尚未执行的 item 写为 `generated`，再按 task-state-contract 聚合 slot 和 phase；不得在 `/t-task` 中提前改为 `pending`。
- 返回下一步建议：复杂或高风险任务先运行 `/t-task-check [feature] --phase [phase]`；简单任务可直接运行 `/t-run [feature] --phase [phase]`。

## Agent 调度映射

规划 slot 时读取 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 的 Role Mapping，按当前 phase 与 slot 选择 `subagent_type`；不得按名称猜测角色。

## 任务清单契约（Task Manifest Contract）

每个任务清单必须包含：
- slot 目标和边界
- item 表格：`id | title | agent | file`；表格从上到下即 `/t-run` 执行顺序
- 必要的上游输入和下游交接摘要

任务清单不得包含完整实现步骤；完整步骤必须写入 item 文件。

## 任务文档规约（Task Document Conventions）

任务文档面向 `/t-run` 执行，不承载教程或指南复述：

- 只写当前 feature、phase、slot、item 的可执行事实。
- 引用 guide、protocol、agent 文档路径，不复制其中的长篇规则。
- `Work` 写具体动作，不写通用工程原则；`Validation` 写目标项目真实命令、脚本或验收证据，不写抽象测试建议。
- item 应写明失败边界：失败时定位到哪类问题、由哪个 agent/slot 继续处理。
- `Handoff` 只保留顺序中后续 slot/agent 必需的交接信息；没有交接内容时写 `None`。
- 受具体决定约束的 item 在 `Goal` 或 `Handoff` 引用稳定 DEC ID，不复制整条决策历史。

## Agent Output Contract

slot agent 输出必须至少包含：
- `slot`: `dev|test|accept`
- `manifest_target_file`
- `manifest_content`
- `items`: 按执行顺序排列的 item 对象列表，每个 item 包含 `id/file/agent/content`
- `self_check`: 必填字段、执行顺序、责任闭环拆分、过度分解、阶段执行规则和 P0/P1 风险自检结果

主流程在每个 slot 返回后执行写入前硬校验（失败则终止该 slot）：

- `slot` 与被调度 agent 匹配；item 必填字段齐备、ID 唯一；manifest 按返回的 items 顺序覆盖全部 items，表格顺序与 `items` 列表一致，且 manifest、item 文件路径和 `.state.json` 计划一致
- 符合 task-phase-execution 的最小 item 结构、拆分阈值、Slot Item Count Limits、测试集中执行规则
- `self_check` 存在且未声明未解决 P0/P1；slot agent 已说明 item 的责任闭环
- 存在把技术层、文件类型或实现步骤当成唯一分解依据、重复验证命令或不可独立验收的过度分解（Over-decomposition）时拒绝写入
- item 数量超限且无用户授权证据时拒绝写入
- 先写入当前 slot 任务清单和 item 文件，再继续调用下游 slot；当前阶段 slot 齐备后再生成 `index.md`；文档写入与 `.state.json` 更新保持同轮完成

## 禁止事项

- 生成或依赖 `agents` 根字段
- 把 `dev.md`、`test.md`、`accept.md` 当作 `/t-run` 的直接执行输入
- 当前阶段 slot 并行生成；slot 必须按固定顺序串行
- 未写入上游任务清单和 item 文件就调用下游 slot agent
- 在任务文档中复制 guide/protocol/subagent 的长篇指南，或写与当前交付无关的通用实现建议、培训内容、风格偏好

## 失败处理

- 设计文档不存在：提示先运行 `/t-design [feature]`
- slot agent 返回结构不合格（必填字段缺失、manifest 顺序不一致、`self_check` 缺失、覆盖不完整、类型非法、明显过度分解或超限无授权）：拒绝写入成功状态，要求重新生成或合并该 slot
- slot agent 生成失败：终止本次任务生成，不写入该 slot 的成功状态，并返回失败 agent 与失败原因
- slot agent 返回 `needs_user_answer`：按决策纪律提问，回答前不写入该 slot；回答后先同步设计/规划依据，再重新生成该 slot

## 示例

```bash
/t-task <feature> --phase implementation   # 生成通用实现阶段任务
/t-task <feature>                   # 未指定 phase 时选择第一个 active phase
```
