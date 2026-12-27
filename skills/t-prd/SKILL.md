---
name: t-prd
description: Draft or update PRD and user stories - clarify unresolved product choices, complete experience requirements (entry, feedback, error recovery, accessibility) to a testable level, and review the draft with an independent UX subagent before delivery. Use for requirements, not go/no-go decisions, technical design, UI redesigns or heuristic reviews of existing screens.
argument-hint: "[feature-name]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Edit
  - Bash
  - Task
  - Agent
  - WebSearch
  - mcp__context7__resolve-library-id
  - mcp__context7__query-docs
---

# PRD 草稿维护

基于同 feature 的 Decision Brief、Decision Log、Tech Research、已有相关 PRD 与用户补充，补齐必要 draft user story 并创建/更新 `.ai/` 临时候选 PRD 草稿（非长期权威源；严禁写入 `docs/prd/` 或 `docs/user-stories/`）。有用户可见面时把体验需求补齐到可验收粒度，交付前经独立 sub-agent 体验复核；体验取舍仍由用户裁决。

- 运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（产物位置或项目事实冲突时读）
- 需求来源边界：`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`
- 决策连续性与澄清门禁：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`（收集信息时读，提问或写入前必读）
- 写作规范（生成内容前读）：`${T_TOOLS_ROOT}/guides/product/prd.md`、`${T_TOOLS_ROOT}/guides/product/user-story.md`
- 体验需求基线（功能有用户可见面时，写「前端/交互约束」、故事验收场景或体验自查前读）：`${T_TOOLS_ROOT}/guides/product/ux.md`
- 体验复核（判定适用面、派发或内联执行、消费复核结果前读）：`${T_TOOLS_ROOT}/protocols/prd-ux-review-contract.md`
- 模板：[template.md](${T_TOOLS_ROOT}/skills/t-prd/template.md)、[user-story-template.md](${T_TOOLS_ROOT}/skills/t-prd/user-story-template.md)

本 skill、spec 或既有文档冲突时立即停止、说明冲突并等待澄清，严禁折中。

## 参数、产物与内容边界

- **参数**：`[feature]` 必填，仅允许英文、数字、空格、下划线、连字符；缺失或非法则终止并提示格式。
- **域枚举**：`<domain>` 仅限 `auth | billing | core | integration`；目标域确认后才创建对应 `.ai/` 子目录。
- **产物**：
  - `.ai/prd/<domain>/[feature].md`：含用户故事引用、范围界定、需求概述、业务规则与状态、功能需求与验收目标、API/前端交互约束（各标明适用或不适用）、参考资料。
  - `.ai/user-stories/<domain>/[feature].md`：按需新增/追加 draft user story（可按角色分组）；PRD 仅引用 ID/标题/优先级/来源文件，不复制完整验收文本；已发布故事足够覆盖时直接引用 `docs/user-stories/...`。
  - `.ai/decision-log/[feature].md`：存在或产生用户决策、问题状态变化或满足 Entry Gate 的 AI 决策时维护。
- **内容边界（产品语义层）**：
  - 允许：接口能力范围、访问控制原则、租户/realm 边界、兼容性要求、页面入口、关键交互、状态反馈约束、体验约束（维度见 `${T_TOOLS_ROOT}/guides/product/ux.md`）、skill 交付能力范围（触发场景、能力边界、成功条件；不含文件结构）。
  - 禁止：具体端点（`GET/POST /api/...`）、请求/响应参数表、HTTP 状态码列表、数据库 DDL/迁移、实现语言类型定义、代码文件路径列表（`t-anchor` 除外，见 `${T_TOOLS_ROOT}/protocols/doc-anchor-contract.md`，草稿默认不带）、视觉/布局/组件选型/动效（归 `/t-design`）。
- **外部查证**：可按需调用 Context7（优先）与 WebSearch 核实第三方平台能力、协议边界或外部库约束，但不可替代用户确认。

## 输入契约与路径判定

| 输入来源 | 存在时动作 | 缺失处理 |
| --- | --- | --- |
| `.ai/decision/[feature].md` | 必读；`Verdict` 为 `Needs Clarification \| Park \| Reject` 时停止并转 `/t-decision [feature]` | 核查对话是否已有可追踪产品决策；缺目标/范围/成功标准裁决则提示 `/t-decision [feature]` |
| `.ai/decision-log/[feature].md` | 必读；提取 Active/Resolved/Deferred/Superseded | 按 `decision-continuity-contract.md` 冷启动补齐已确认决策稳定 `DEC` ID（不升级 Open Questions/风险/假设） |
| `.ai/tech-research/[feature].md` | 必读；提取 §1.2 技术需求、§2 代码库评估、§5 影响分析、§7 PRD 建议 | 仅当技术未知会改变范围、业务规则、用户流程或验收目标时提示 `/t-tech-research [feature]`，否则继续 |
| `docs/prd/00-index.md`、`docs/prd/**/*.md`、`.ai/prd/**/*.md` | 必查并读取同名及关联领域/流程/规则 PRD | 正常新建路径，不得要求用户补充文档 |
| `docs/user-stories/**/*.md`、`.ai/user-stories/**/*.md` | 读取相关故事及 `00-index.md`/`_README.md`/`_roles.md`（存在时）用于查重与关联 | 本轮新建 draft user story |

| 已有同名 PRD 状态 | 执行路径 | 规则 |
| --- | --- | --- |
| 存在 `.ai/prd/<domain>/[feature].md` | `update` | 以草稿为基底逐章更新 |
| 无草稿但存在 `docs/prd/<domain>/[feature].md` | `draft-from-published` | 以正式 PRD 为基线新建草稿，不覆盖正式 PRD |
| 均不存在 | `create` | 使用 `template.md`，记录与已有能力关系 |

已有同名 draft user story 文件时追加至合适章节，不重建。其他信息缺口按 `decision-continuity-contract.md` 的 Decision Exposure Gate 分类处置。

## 执行流程

1. **域判定与基线检查**：按输入表读取上游产物与同名/相关 PRD（无独立需求文档亦不得跳过）；推断 `<domain>`，无法推断则 `AskUserQuestion` 一次；按路径表选定 `create / draft-from-published / update`。
2. **信息抽取与依据核验**：汇总账本（抵达本阶段最迟解决点的 Deferred Question 须在写 PRD 前解决）、Decision Brief 与 Tech Research；按 Confirmation Evidence 核对产品选择依据（交付端等技术事实先查预研或代码，不默认提问）；新建 user story 须覆盖用户价值、主验收场景与优先级（`P0/P1/P2`）；收集体验基准（设计规范、既有同类页面、术语）与用户已给出的体验要求。
3. **澄清门禁**：执行 `decision-continuity-contract.md` 的 PRD Clarification Gate（建立 Snapshot，按 Decision Interview 分轮澄清并刷新覆盖），直至 `needs_user_answer=0` 且确认依据完备。功能有用户可见面而项目未声明无障碍目标等级或体验基准时，该缺口并入本轮澄清（推荐 WCAG 2.2 AA），确认后建议用户将等级沉淀到项目设计规范。
4. **User Story 补齐与关联**：读取 `guides/product/prd.md`、`user-story.md` 及现有故事索引；已有覆盖直接引用，缺少量场景按 `user-story-template.md`（GWT）写入/追加 `.ai/user-stories/<domain>/<feature>.md`（有用户可见面时场景写法按 `guides/product/ux.md`；其暴露的未规定行为按 Decision Exposure Gate 回步骤 3 澄清，不自行补定）；提取既有 PRD 交叉引用与能力边界。补齐后仍不足：影响产品语义/范围/角色/状态/验收目标则回退步骤 3 停止写入；语义已确认仅缺独立文件则作为追踪覆盖补齐（禁标待用户确认）。
5. **生成草稿与闭合扫描**：按选定路径写入 `.ai/prd/<domain>/[feature].md`（不适用章节保留并标“不适用”；「前端/交互约束」适用时按 `template.md` 体验小节填写且只写已确认行为），按 `decision-continuity-contract.md` 的 Artifact Trace 将有效决策融入正文并在账本维护 `PRD Trace`（迁移存量决策章节）。写入后执行：
   ```bash
   python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py .ai/prd/<domain>/$ARGUMENTS.md
   ```
   命中项按 Decision Exposure Gate 处置；扫描通过后对照 Snapshot 复核 PRD 与 user story，遗漏或无依据结论回退步骤 3；技术细节交 `/t-design`。
6. **体验复核**：按 `prd-ux-review-contract.md` 判定适用面（不适用记 `not_applicable` 跳过），依 `subagent-dispatch.md` 注入 `agents/prd-ux-reviewer.md` 全文并附最小上下文派发只读 `prd-ux-reviewer`；无子 agent 能力或派发失败时按契约降级内联。复核结果按契约「调用方消费与循环」处置；复核收敛（`verify` 通过或 `not_applicable`）后按契约「复核记录」落盘 `.ai/quality/prd-ux-review-<feature>-<YYYYMMDD-HHMMSS>.md`——该记录是 `/t-prd-check` UX Review Gate 与验收侧 UX 门禁的核验依据，缺失时下游按「体验复核未跑」处理。
7. **人机迭代**：表达调整→更新 PRD 草稿；产品语义调整→同步更新 PRD 草稿与必要 draft user story；与既有 Brief/正式 PRD/故事冲突→以用户最新确认意图为准，先在账本新建 `DEC`（设 `Supersedes`，禁复用旧 ID）再更新草稿与 `PRD Trace`。改动「前端/交互约束」或故事验收场景后重跑体验复核。
8. **收尾输出**：明列 user story 路径与变更方式（若含 draft story，注明属 `.ai/user-stories` 候选来源，需在 `/t-prd-publish` 合并至 `docs/user-stories`）、PRD 草稿路径/域/路径类型、Decision Log 路径与新增/复用/替代的 `DEC`/`Q` ID、澄清覆盖结论与确认依据、体验复核结论（`review_mode` 与结果；跳过或未执行时明示原因）、验证风险/追踪覆盖与 Deferred Questions（`无` 或已登记 `Q` ID）、推断项来源（`现有文档 / 当前对话 / agent 自主决定 / 验证动作`），以及下一步建议（仍有改变范围/规则/流程/验收的技术未知→先 `/t-tech-research [feature]` 再重跑 `/t-prd`；否则高风险/复杂→`/t-prd-check [feature]`，简单→`/t-design [feature]`）。

## 质量门禁与失败处理

- **门禁**：新增 PRD 草稿前应尽量具备可引用的 user story（软门禁，缺失时按失败分支补齐追踪，不阻塞）；`needs_user_answer=0` 且决策闭合扫描通过；Artifact Trace 合规且正文独立承载有效产品结论；体验复核已完成且复核方 `needs_user_answer=0`（不适用时记 `not_applicable`），复核改动后闭合扫描重跑通过；进入 `/t-design` 前与已有 Tech Research 无未解释冲突。体验复核（步骤 6）先于 `/t-prd-check` 量表：`/t-prd-check` 按 `${T_TOOLS_ROOT}/protocols/prd-check-rubric.md` 的 UX Review Gate 核验 `.ai/quality/` 复核记录，未跑或 `P0/P1` 未清零时量表封顶 70——两个门禁任一入口都能发现另一个未过，禁止跳过复核直接以量表分数放行。
- **失败**：参数缺失/非法或写入失败→终止报告；Decision Brief 阻塞→终止并提示 `/t-decision [feature]`；user story 信息不足→影响语义回退步骤 3，否则补齐追踪文件或记录验证动作；体验复核 `failed` 或循环未收敛→保留草稿，报告剩余体验缺口与原因，禁止宣称体验已闭环。
