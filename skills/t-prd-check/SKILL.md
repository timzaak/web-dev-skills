---
name: t-prd-check
description: Validate draft PRD, published PRD baseline, and user stories for quality and consistency.
argument-hint: "[feature-name|--all]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Bash
---

# PRD 草稿与 User Story 质量检查

可选质量门禁：未运行或未通过不阻断 `/t-design`，但报告须明示继续下游的已知风险。

- 运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（产物位置或脚本入口冲突时读）
- 需求来源边界：`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`（草稿与已发布来源界定或冲突时读）
- 决策连续性与暴露门禁：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`（提问、更新账本或处置决策缺口时读）
- 评分维度、分级与报告契约（SSOT）：`${T_TOOLS_ROOT}/protocols/prd-check-rubric.md`（评分与分级前必读）

## 输入范围

- PRD 草稿：`.ai/prd/**/*.md`；已发布 PRD 基线：`docs/prd/**/*.md`
- 决策账本：`.ai/decision-log/<feature>.md`（存在时必读）
- Draft 用户故事：`.ai/user-stories/**/*.md`；已发布用户故事：`docs/user-stories/**/*.md`

## 执行流程

1. **解析目标**：
   - 单功能：按文件名优先匹配 `.ai/prd/**/*.md`；无草稿则回退 `docs/prd/**/*.md`（发布后检查）；均不存在时提示核对名称或先运行 `/t-prd [feature]`。
   - `--all`：默认检查全部草稿，无草稿时检查全部正式 PRD。用 `Glob` 发现目标并排除特殊文件。
2. **加载角色定义**：读取 `docs/user-stories/_roles.md`，解析角色名与技术标识用于校验故事角色引用。
3. **门禁校验与评分**（全量遵循 `${T_TOOLS_ROOT}/protocols/prd-check-rubric.md`）：
   - 评分前先过 Decision Closure Gate（核验确认依据/覆盖并运行扫描）与 UX Review Gate（按 rubric 核验体验复核状态：记录缺失按「未跑」处理，未跑或复核 `P0/P1` 未清零时两份量表封顶 70 并在输出标注原因）；存在用户裁决缺口时提问并入账，经 `/t-prd [feature]` 更新 PRD 后重检，达标方可评分。UX Review Gate 未过时提示先重跑 `/t-prd [feature]` 收敛体验复核。
   - 逐项计算 `PRD Score`、`User Story Score` 并执行 Consistency Gate。
   - 明确标注 `.ai/user-stories`（`draft`）与 `docs/user-stories`（`published`）来源；对 draft 相对已发布基线差异分类（不冲突的新增场景记为 publish 候选；修改已发布语义须识别差异性质并按 rubric 判 P0/P1）。
4. **输出报告**：按 rubric 的 Output Requirements 输出控制台摘要并写入 `.ai/quality/prd-check-[YYYYMMDD-HHMMSS].md`。通过建议 `/t-design [feature]`；未通过或修复后建议重跑 `/t-prd-check [feature]`。

## 失败处理

- 单文件解析错误：记录错误并继续检查其余文件。
- `.ai/quality/` 不存在：通过 `Bash` 创建目录后写入报告。
