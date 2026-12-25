---
name: t-design-check
description: Evaluate technical design documents for implementability, completeness, and consistency with a quantitative 100-point score.
argument-hint: "[方案名称]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Task
  - Write
  - Bash
---

# 技术设计质量检查

可选质量评估（非 `/t-super-run` 硬性前置；是否跳过修复由用户按风险决定）。

- 评分、Clarification Gate、严重级别、报告结构与 Pass Gate：`${T_TOOLS_ROOT}/protocols/design-check-rubric.md`（评分与定级前必读）
- 运行边界与需求来源：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`、`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`
- 决策连续性与设计状态：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`、`${T_TOOLS_ROOT}/protocols/design-contract.md`（Design Challenge 与 Design State 节）
- 项目规范基线：`${T_TOOLS_ROOT}/guides/core/environment-and-testing-guide.md`、`${T_TOOLS_ROOT}/guides/core/quality.md`、目标项目 `AGENTS.md`

## 输入范围

- 主文档 `.ai/design/[feature].md`、`§4.2` 声明的适用分模块文档（以脚本返回 `design_documents` 为准）及 `.ai/design/[feature]/.state.json`（须存在且为 `complete`）。
- 决策账本 `.ai/decision-log/[feature].md`（存在时必读）。
- 需求来源：`.ai/user-stories/**/*.md`、`docs/user-stories/**/*.md`、`.ai/prd/**/*.md`、`docs/prd/**/*.md`、`.ai/tech-research/**/*.md`。

## 执行流程

1. **前置与结构校验**：确认主文档、适用分端文档与 `.state.json`（须 `complete`，否则停止并提示恢复 `/t-design [feature]`）。运行：
   ```bash
   python ${T_TOOLS_ROOT}/scripts/check-design.py ".ai/design/[feature].md" --require-complete --json
   ```
   失败则先按结构化结果修文档，不进评分；通过后以返回的 `design_documents` 为后续扫描范围。
2. **决策闭合**：对 `design_documents` 全量执行决策闭合扫描；`needs_user_answer` 与澄清按 rubric Clarification Gate 处置；决策导致设计失效时由 `/t-design` 恢复，完成后从步骤 1 重检。
3. **一致性与内聚评估**：提取设计引用的需求来源、接口/数据变更、各端范围与测试策略，按 rubric 核对需求追溯、草稿/基线差异（纯技术方案允许仅引 `.ai/tech-research/[feature].md`，禁因缺 PRD/故事扣 P0）、项目规范、真实实现依据、模块边界、契约源、失败/兼容路径、测试策略与文件影响汇总。检查章节内聚性：同一业务闭环/数据模型/外部契约被过度拆章须建议合并；分端文档禁重复他端设计。
4. **定级与落盘**：按 rubric 归一化计算总分与 `PASS / CONDITIONAL PASS / FAIL`（禁仅凭总分越过硬门禁），每项扣分必带具体文件定位。写入 `.ai/quality/design-check-[feature]-[YYYYMMDD-HHMMSS].md`，并给出下一步建议（`/t-super-run [feature] --phase <phase>` 或修复后重跑 `/t-design-check [feature]`）。

## 错误处理

| 错误码 | 触发条件 | 提示与恢复动作 |
|---|---|---|
| `DESIGN_DOC_MISSING` | 主文档不存在 | 未找到主文档；先运行 `/t-design [feature]` |
| `DESIGN_STACK_DOC_MISSING` | `§4.2` 适用分端文档缺失 | 未找到适用分端文档；重跑 `/t-design [feature]` 补齐 |
| `DESIGN_DOC_INVALID` | 缺标题或主要章节 | 结构不完整；按模板补齐后重试 |
| `DESIGN_GENERATION_INCOMPLETE` | `.state.json` 缺失或非 `complete` | 设计状态不完整；恢复或重跑 `/t-design [feature]` |
| `REQUIREMENT_SOURCE_MISSING` | 无可追溯用户故事/PRD/预研 | 未找到需求来源；补充引用后重试 |
| `REPORT_WRITE_FAILED` | 报告写入失败 | 检查 `.ai/quality/` 权限后重试 |
