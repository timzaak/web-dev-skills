---
name: t-tech-research
description: Assess technical feasibility for a feature. Scans codebase, checks dependencies, researches libraries, and writes a structured report under .ai/tech-research/.
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Task
  - Write
  - Bash
  - WebSearch
  - mcp__context7__resolve-library-id
  - mcp__context7__query-docs
---

# 需求技术预研

基于 Decision Brief、需求描述、已有 PRD / user story 与代码库评估技术可行性、依赖缺口、代码影响与风险，产出供 `/t-prd` 建改草稿或纯技术方案 `/t-design` 消费的预研报告。

## 共享契约路由

- 运行时与需求边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`、`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`
- 跨阶段决策连续性与暴露门禁：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`
- 报告模板：`${T_TOOLS_ROOT}/skills/t-tech-research/template.md`

## 参数与输入/输出契约

- **参数**：`$ARGUMENTS` = `<file-name> [补充描述]`（首个空格前作文件名，其余作需求上下文；单词同时作文件名与主题）。缺参立即终止提示：`请提供 feature 名称。例如：/t-tech-research user-management`。
- **目录与覆盖**：确保 `.ai/tech-research/` 与 `.ai/decision-log/` 存在；`.ai/tech-research/<file-name>.md` 已存在先问是否覆盖。
- **输入**：`.ai/decision/<file-name>.md`（可选推荐）、`.ai/decision-log/<file-name>.md`（存在必在任何提问前读）、原始需求、代码库与真实依赖清单/锁文件；可选 `.ai/prd/**/*.md`、`docs/prd/**/*.md`、`.ai/user-stories/**/*.md`、`docs/user-stories/**/*.md`、`.ai/design/**/*.md`。
- **输出**：`.ai/tech-research/<file-name>.md`（按模板包含需求理解、代码库评估、差距分析、方案质询、库调研与最佳实践、影响分析、可行性判定、PRD/纯技术设计建议、Decision Trace 与参考资料；不适用章节保留并标“不适用”及原因）；`.ai/decision-log/<file-name>.md`（仅在产生用户决策、问题状态变化或过 Entry Gate 的 D2 时更新）。

## 核心约束

- **决策纪律**：影响技术路线、依赖选择、范围边界、兼容性、成本/风险结论、PRD 建议或 `/t-design` 输入的问题，按 `decision-continuity-contract.md` 的 Decision Interview 分类查证；需用户裁决时分轮提问，答前禁写报告、给收敛结论或降级为 P0/P1 风险、显式假设、“需要更多信息”。获答先更新账本再更新报告。D2 写本报告，过 Entry Gate 才回写账本。
- **上游边界**：存在 Decision Brief 时承接 Verdict/Scope Direction/D0-D1/Handoff；Verdict 为 `Needs Clarification` / `Park` / `Reject` 时除非用户明确要求技术探索，否则停并提示回 `/t-decision`。存在相关 PRD/故事/已发布基线时只读作边界，禁静默改写产品语义，需改时交回 `/t-prd`。禁重复询问 Resolved Question 或采用 Superseded Decision。
- **本地优先与粒度边界**：先读代码库与真实依赖清单/锁文件，后用外部搜索（Context7 优先，WebSearch 补充）。影响分析须为仓库真实路径（文件/模块粒度）。不产出 API/数据库设计或任务拆解，不给具体 schema、字段、路由、代码结构或配置项命名。
- **方案质询**：仅当用户输入含具体技术方案或执行流程时触发（仅给目标时跳过并写“用户未指定方案路线”）。基于本地证据核查：① XY 与根因对齐；② 更简路线（现有依赖、平台原生能力、删代码代替新增；每个拟增依赖回答“没有它行不行”）；③ 流程步骤必要性、顺序与隐藏前置。质询不重开产品问题定义；发现影响路线/范围/兼容/风险的问题按决策纪律处理；无发现不提问直写结论；被排除方向连理由写入技术约束。
- **单一收敛**：讨论可多方案，报告须收敛为单一明确可执行技术路线；禁留方案对比、候选排序、“可选/视情况”或“待确认/需确认/待定/TBD”；显式假设仅用于不影响上述决策的非阻塞缺口。无法收敛区分两类：缺必要技术事实可写“需要更多信息”并列待调研证据，补查前禁止作为下游依据；缺用户决策必提问，禁以“需要更多信息”代问。

## 工作流程

1. **明确需求**：对话已足不复问；按决策纪律仅补问用户才能裁决的缺口（目标/问题、期望能力、技术偏好、已知约束/排除项）。
2. **本地上下文**：盘点真实依赖与相关代码（复杂时委派探索任务返回实现位置、可复用点、影响模块与理由）。
3. **差距分析**：明确现有栈覆盖、新增/升级/替换依赖、版本兼容与需改代码。
4. **方案质询**：命中触发条件时按核心约束执行质询并收敛排除项。
5. **调研新依赖**：仅本地确认需新依赖或库事实时执行（核心用法/API、与项目栈集成、迁移注意、陷阱/兼容、推荐版本与引入）；无需新依赖则写明“现有依赖栈可满足需求”及理由。
6. **决策收敛**：按单一收敛规则确定最终路线。
7. **影响分析**：输出新增/修改文件、受影响配置与测试、模块边界/接口契约/数据流/全局配置调整及 P0/P1/P2 风险矩阵。
8. **写入与闭合扫描**：按 [template.md](${T_TOOLS_ROOT}/skills/t-tech-research/template.md) 写 `.ai/tech-research/<file-name>.md`（含 Decision Trace），执行：
   ```bash
   python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py .ai/tech-research/<file-name>.md
   ```
   命中项按 `Decision Exposure Gate` 处置，重扫通过前禁交付。

## 质量门禁与收尾路由

- **交付门禁**：基于真实依赖清单/锁文件；命中方案质询已执行留痕；单一明确技术路线、无候选对比与未决项；`needs_user_answer=0`、闭合扫描通过、含 Decision Trace；影响路径真实存在、可行性明确、风险分 P0/P1/P2。
- **收尾输出**：报告路径、可行性结论（可行 / 有条件可行 / 需更多信息 / 不建议）、新库数量与名称、方案质询结论（适用时：维持用户方案 / 已采纳更简路线 / 流程已修正及要点）、主要影响与风险、下一步命令：
  - 缺必要事实（需更多信息） -> 仅报告阻塞证据与补查条件，补齐后重跑 `/t-tech-research <file-name>`，不走以下路由
  - 尚无 PRD 的业务功能 -> `/t-prd <file-name>`
  - 已有 PRD 且预研改变范围、业务规则、用户流程或验收目标 -> 重跑 `/t-prd` 更新草稿
  - 二者已收敛 -> 按风险进入 `/t-prd-check` 或 `/t-design`
  - 不涉及业务逻辑变动的纯技术方案 -> `/t-design <file-name>`

## 失败处理

| 条件 | 处置 |
| --- | --- |
| 参数缺失或文件名非法 | 终止并给示例或说明允许字符范围 |
| Decision Brief 为 `Reject`/`Park` 且未要求继续探索 | 终止并提示先回 `/t-decision` |
| 目录创建或写文件失败 | 终止并报告 |
| 需求描述不足 | 按决策纪律处理（影响判断补问并停；非阻塞写显式假设） |
| 无代码库与依赖文件 | 继续，标注“无法评估现有实现，仅基于需求分析” |
| Context7 无结果 / WebSearch 也无结果 | 降级 WebSearch 并标来源；均无结果标“外部信息不可用，依赖本地分析” |
