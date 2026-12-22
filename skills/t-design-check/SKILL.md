---
name: t-design-check
description: Optionally review a technical design document for implementability, completeness, and requirement consistency with a quantitative 100-point score; use for risk-based review before execution, which stays usable without this check.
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

# 设计评审（Design Review）

运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（判断产物写入位置或脚本入口与插件默认冲突时读）
需求来源边界：`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`（区分草稿与已发布需求来源或处理两者冲突时读）
决策连续性和用户决策暴露：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`（提问、更新决策日志或处理决策暴露门禁时读）
设计生成状态：`${T_TOOLS_ROOT}/protocols/design-contract.md` 的 Design State 节（校验设计 .state.json 时读）
评分维度、Clarification Gate、严重级别、报告结构与 Pass Gate：`${T_TOOLS_ROOT}/protocols/design-check-rubric.md`（评分或生成分级结论前读）

本检查为可选，不作为 `/t-super-run` 的硬性前置；质量结论只约束本次检查报告，是否跳过修复继续 `/t-super-run` 由用户按风险裁决。

## 输入范围

- 设计主文档：`.ai/design/[feature].md`
- 主文档 §4.2 声明的实际分模块设计文档；适用时必须存在。确定性脚本返回的 `design_documents` 用于后续扫描。
- 设计生成状态：`.ai/design/[feature]/.state.json`（必须存在且为 `complete`）
- 决策日志：`.ai/decision-log/[feature].md`（存在时必须读取）
- 需求来源：`.ai/user-stories/**/*.md`、`docs/user-stories/**/*.md`、`.ai/prd/**/*.md`、`docs/prd/**/*.md`、`.ai/tech-research/**/*.md`
- 规范来源：
  - `${T_TOOLS_ROOT}/guides/core/environment-and-testing-guide.md`
  - `${T_TOOLS_ROOT}/guides/core/quality.md`
  - `AGENTS.md`

## 执行流程

- 校验主文档是否存在，并按主文档 §4.2 交付端范围校验适用端的分端文档是否存在。
- `.ai/design/[feature]/.state.json` 缺失或状态不是 `complete` 时停止，提示先恢复 `/t-design [feature]`。
- 从设计文档提取引用的用户故事、PRD、技术可行性调研（Technical Feasibility Study）、接口、数据库变更、各端范围、测试策略。
- 运行 `python ${T_TOOLS_ROOT}/scripts/check-design.py ".ai/design/[feature].md" --require-complete --json`；失败时先按结构化结果修正文档，不进入评分，后续扫描使用其 `design_documents` 列表。
- 对主文档和全部适用分端文档运行决策闭合扫描；`needs_user_answer` 和澄清处理按 rubric 的 Clarification Gate 执行（先查 Decision Log，未解决时 `AskUserQuestion` 阻塞提问，回答后更新 Decision Log 和设计文档再重新扫描）。
- 核对设计文档与需求来源的一致性。设计引用 `.ai/user-stories` 时确认其为 draft 候选来源且路径存在；同时存在相关 `docs/user-stories` 时检查是否有未说明冲突。纯技术方案可接受 `.ai/tech-research/[feature].md` 作为唯一需求来源，不得因缺少 PRD/用户故事扣 P0。
- 核对设计文档与项目规范的一致性。
- 按 rubric 检查需求追溯、真实实现依据、项目模块边界、契约来源、失败与兼容路径、测试策略及文件影响汇总。
- 评估章节组织的内聚性：同一业务闭环、同一数据模型或同一外部契约被拆分为多个独立章节时，应在设计阶段合并，避免 `/t-super-run` 产生过度分解（Over-decomposition）的任务；分端文档内部不得重复其他端的设计内容。
- 按 rubric 的归一化规则生成评分与问题清单，并按其 Pass Gate 输出 `PASS / CONDITIONAL PASS / FAIL`，不得只凭总分宣布通过。
- 输出下一步建议：通过或风险可接受时进入 `/t-super-run [feature] --phase <phase>`；修复后可重新运行 `/t-design-check [feature]`。
- 写入报告：`.ai/quality/design-check-[feature]-[YYYYMMDD-HHMMSS].md`。

## 错误处理

| 错误码 | 触发条件 | 用户可见提示 | 恢复动作 |
|---|---|---|---|
| `DESIGN_DOC_MISSING` | 设计主文档不存在 | 未找到设计主文档 | 先运行 `/t-design [feature]` |
| `DESIGN_STACK_DOC_MISSING` | 主文档 §4.2 标记适用，但对应分端文档不存在 | 未找到适用端的分端设计文档 | 重新运行 `/t-design [feature]` 补齐该端 |
| `DESIGN_DOC_INVALID` | 设计文档缺少标题或主要章节结构 | 设计文档结构不完整 | 按模板补齐章节后重试 |
| `DESIGN_GENERATION_INCOMPLETE` | `.state.json` 缺失或不是 `complete` | 设计状态不完整 | 恢复或重新运行 `/t-design [feature]` |
| `REQUIREMENT_SOURCE_MISSING` | 无法定位任何关联的用户故事、PRD 或技术可行性调研 | 未找到可追溯的需求来源 | 在设计文档中补充引用后重试 |
| `REPORT_WRITE_FAILED` | 质量报告写入失败 | 无法写入检查报告 | 检查 `.ai/quality/` 目录权限后重试 |

## 质量门禁

- 每个扣分项必须有文件定位（主文档或具体分端文档）。
- 其余门禁（`needs_user_answer=0`、决策闭合扫描、`check-design.py`、Decision Trace 覆盖、Pass Gate）以 rubric 为准。
