---
name: t-design
description: Generate an actionable technical design from confirmed requirements and actual project modules; use after PRD or purely technical research, before implementation planning.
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

# 技术设计

基于已确认需求与项目真实约束生成 `.ai/design/<feature>.md`、必要分模块文档与 `.ai/design/<feature>/.state.json`；不预设语言、框架或交付端。

## 输入与门禁

- `<feature>` 为单个目录名，拒绝路径分隔符、`.`、`..`；缺失时提示 `/t-design <feature>`。
- 入口前置读 `${T_TOOLS_ROOT}/protocols/runtime-boundaries.md` 与 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`；从索引及按 feature 搜索定位 `.ai/prd/`、`docs/prd/`、draft/published 用户故事与技术预研（禁因索引未收录遗漏草稿），草稿与基线并存须核对差异及授权关系。
- 存在 `.ai/decision/<feature>.md`、`.ai/decision-log/<feature>.md` 时必读；提问与闭合遵循 `${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`，复用已确认决定，禁采 `Superseded` 决策。
- 仅不改变业务逻辑、产品规则、用户流程或验收目标的纯技术方案，可仅以 `.ai/tech-research/<feature>.md` 为需求来源，并明示无业务变动边界。
- 涉及范围、公共契约、权限、兼容、测试策略或引入项目新约束的工程偏好时，按决策契约区分事实、工程取舍与用户裁决。`t-prd-check` 为可选前置。

## 执行流程

1. **委派项目事实调查**：主会话读项目 `AGENTS.md`，核对上述来源后，按 `${T_TOOLS_ROOT}/protocols/design-contract.md` 的 Design Exploration 派发只读探索，等待带定位的事实摘要。全程由子 agent 查源码、实现配置与测试，主会话不自行搜索或通读实现。核实第三方库 API、版本兼容或协议规范时按需调用 Context7（优先）与 WebSearch。事实或需求冲突先解；依据返回证据执行同契约的 Design Challenge，前置缺口闭合后再划分模块。
2. **模块与契约划分**：按真实责任边界定模块 ID 与路径并写于主文档 `§4.2`（小项目可用 `main`）；新模块/目录须给命名依据。跨模块契约于 `§4.3` 指定唯一来源，生产者先设计、消费者仅引用不复制。
3. **状态管理**：读 `${T_TOOLS_ROOT}/protocols/design-contract.md`（UX 体验与 Demo 边界、Design State），首次写 `in_progress`；已有文件先核用户授权并保留修改；恢复时重读来源仅重做失效模块，禁覆盖原状态重开。
4. **模块设计派发**：独立模块按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 注入 `${T_TOOLS_ROOT}/agents/project-design.md` 派发，按 Design Exploration 裁剪共享摘要，附模块 ID、输出路径与返回契约。小项目由主会话依据探索证据按同角色写 `main`，缺证据仍委派补查。主会话汇总同批模块返回的 Agent Decision Gap，按 Decision Interview 统一澄清；获答后按 Design State 复核受影响模块并重派，未解时保留进度。`partial`/`failed` 或 `needs_user_answer` 未清零禁入合并，不可恢复写 `failed`。
5. **主文档合并**：用 `${T_TOOLS_ROOT}/skills/t-design/template.md` 合并主文档（Decision Trace、覆盖矩阵、模块导航、契约摘要、测试与文件影响）。优先用模块返回摘要，按需提取对应章节，避免逐篇通读；独立模块必含 `## 8. 文件影响范围`，主文档逐行汇总；测试责任遵循 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`，命令取自项目真实入口。
6. **校验与收口**：对全量实际设计文件依次跑 `python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <实际文档路径列表>`（处置全部命中）与 `python ${T_TOOLS_ROOT}/scripts/check-design.py .ai/design/<feature>.md`；全通过且适用模块均成功方写 `complete`。高风险设计追加无原会话背景的只读复核（实现入口、契约源、失败路径、测试证据）。

## 输出与恢复

报告文档/状态路径、适用模块、复用/新增 `DEC`/`Q`、验证结果与剩余风险。复杂设计建议先跑可选 `/t-design-check <feature>`，否则进 `/t-run <feature> --phase <phase>`（`<phase>` 见 `${T_TOOLS_ROOT}/protocols/task-phase-execution.md`）。遇状态损坏、来源不足、路径缺失或写入失败时停止并报因，保留中间产物供同命令恢复；结构校验不替代实现后 accept。
