---
name: t-design
description: Generate a technical design document from confirmed requirements and actual project modules; use after PRD or a purely technical feasibility study, before work breakdown or phase execution.
argument-hint: "<feature>"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Bash
  - Agent
  - WebSearch
  - mcp__context7__resolve-library-id
  - mcp__context7__query-docs
---

# 技术设计（Technical Design）

**技术设计文档（Technical Design Document）**：描述实现方案、模块边界、契约与取舍的文档。本入口把已确认的需求与项目约束收敛为 `.ai/design/<feature>.md`、必要的分模块设计和 `.ai/design/<feature>/.state.json`，不预设语言、框架或交付端。

## 输入与门禁（Inputs and Gates）

- feature 为单个目录名，拒绝路径分隔符、`.`、`..`；参数缺失时提示 `/t-design <feature>`。
- 先读 `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md` 与 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`，从索引定位相关 `.ai/prd/`、`docs/prd/`、draft/published 用户故事和技术可行性调研（Technical Feasibility Study）。按 feature 检索草稿，不得因索引未收录而遗漏；草稿与基线并存时必须核对差异及授权关系。
- 读取 `.ai/decision/<feature>.md`、`.ai/decision-log/<feature>.md`（存在时）；提问与决策闭合遵循 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`，复用已确认决定，不采用 Superseded Decision。
- 只有不改变业务逻辑、产品规则、用户流程或验收目标的纯技术方案，才可仅依赖 `.ai/tech-research/<feature>.md`；明确记录不涉及业务变动的边界。
- 影响范围、公共契约、权限、兼容、测试策略或形成项目新约束的工程偏好存在缺口时，按决策暴露（Decision Exposure）通过 AskUserQuestion 交由用户裁决，回答前不得写成假设后继续。`t-prd-check` 是可选检查。

## 流程

1. 读取目标项目 AGENTS.md、相关代码、配置、项目规范与已有验证入口；只分析当前范围。核实第三方库/框架 API、版本兼容性或协议规范时，按需调用 Context7（优先）与 WebSearch 查证，不凭记忆假设。项目事实或需求冲突先解决，不套用预设技术栈。
2. 按真实责任边界确定模块 ID 与设计路径，在主文档 §4.2 声明；小项目可用 `main` 路径在主文档内设计。跨模块契约在 §4.3 指明唯一事实源（Source of Truth）；生产者先设计，消费者只引用，不复制定义。需要新模块或新目录时给出命名依据。
3. 写状态前读取 `${T_TOOLS_ROOT}/protocols/design-contract.md` 的 Design State 节；首次写 in_progress。已有文件先检查用户授权，保留用户修改；断点恢复（Resume from Checkpoint）时重读来源，只重做失效模块，不得覆盖原状态后当新任务执行。
4. 对独立模块读取 `${T_TOOLS_ROOT}/agents/project-design.md`，按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 做角色注入（Role Injection）并调度，传入需求/决策、模块相关事实、契约源、输出路径和 `${T_TOOLS_ROOT}/protocols/design-contract.md`。小项目由主会话按同一角色约束完成主文档。partial/failed 或 needs_user_answer 未清空时不进入合并，无法恢复时写 failed。
5. 使用 `${T_TOOLS_ROOT}/skills/t-design/template.md` 合并主文档，覆盖完整 Decision Trace、需求覆盖矩阵、模块导航、契约摘要、测试与文件影响。模块文件必须有 `## 8. 文件影响范围`，主文档逐行汇总。测试责任按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`，命令来自项目实际入口。
6. 对全部实际设计文件运行 `python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <实际文档路径列表>`，处理命中项；再运行 `python ${T_TOOLS_ROOT}/scripts/check-design.py .ai/design/<feature>.md`。全部通过且适用模块均成功才写 complete。高风险设计另由无原会话背景的只读角色做独立验证（Independent Verification），检查实现入口、契约源、失败路径与测试证据。

## 输出与恢复（Output and Recovery）

报告文档与状态路径、适用模块、已复用或新增的 DEC/Q、验证结果、剩余风险。复杂设计建议先运行可选 `/t-design-check <feature>`；随后进入 `/t-super-run <feature> --phase <phase>`，phase 从 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md` 获取。

状态损坏、来源不足、路径不存在或写入失败时停止并报告具体原因；保留中间产物，同一命令断点恢复。结构校验只证明可消费结构，不能替代实现后的 accept。
