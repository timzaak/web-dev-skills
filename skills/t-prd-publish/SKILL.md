---
name: t-prd-publish
description: Requirements baseline after implementation and acceptance: verify draft-versus-code consistency with a read-only subagent, confirm the publish summary with the user, then merge accepted drafts into the published PRD and user stories and clean up drafts and the decision log. Use after acceptance; drafting belongs to t-prd.
argument-hint: "[feature-name]"
allowed-tools:
  - AskUserQuestion
  - Read
  - Glob
  - Grep
  - Write
  - Bash
  - Task
  - Agent
---

# 需求基线化（Requirements Baseline）

运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`（判断产物写入位置或脚本入口与插件默认冲突时读）
需求来源边界：`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`（区分草稿与已发布需求来源或处理两者冲突时读）
决策连续性和用户决策暴露：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`（提问、更新决策日志、内化 PRD 内容或处理决策暴露门禁时读）
一致性检查契约：`${T_TOOLS_ROOT}/protocols/prd-code-consistency.md`（构造一致性检查上下文、分级候选问题或验证 subagent 输出时读）
Subagent 派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`（派发一致性检查 subagent 时读）

若草稿、正式 PRD、用户故事或规范之间冲突，以明确澄清为继续条件：停止、说明冲突并等待决策。

## 目标

**需求基线化（Requirements Baseline）**：把已验收的草稿合并为正式基线并清理过程产物。

在实现、测试和 Demo 验收完成后，基于 `.ai/prd/<domain>/<feature>.md` 草稿、`.ai/user-stories/<domain>/<feature>.md` draft 用户故事、现有正式 PRD / 用户故事和实现后证据，先总结“草稿提出了什么、最终交付了什么、现有正式文档缺什么或哪里过期”，经用户确认发布摘要后，按修正增补类型（`revise` 修正既有文档 / `append` 追加内容 / `create-if-missing` 仅在文件缺失时创建）修正增补 `docs/prd/<domain>/<feature>.md` 和 `docs/user-stories/**/*.md`。没有正式 PRD 或合适用户故事文件时才创建。完成后删除对应草稿，并把 `.ai/decision-log/<feature>.md` 中仍然有效的决策内化进正式 PRD 后移除该决策日志。

**内化**：把决策日志中仍然有效的产品结论改写进正式 PRD 正文，使正式 PRD 脱离决策日志独立表达产品要求。

**发布基线（Published Baseline）**：经确认的权威需求版本。正式 PRD 只承载仍成立的长期产品语义，以当前语义覆写过期内容；实现细节和过程叙事不得随发布累积。

输出文件：
- `docs/prd/<domain>/<feature>.md`
- 可能更新：`docs/prd/00-index.md`、`docs/user-stories/**/*.md`
- 清理：`.ai/prd` 与 `.ai/user-stories` 草稿、`.ai/decision-log/<feature>.md`（如存在）

## 核心约束

- 固定在实现、测试和 Demo 验收完成之后运行；缺少完成证据时停止。
- 发布摘要确认前，按 `${T_TOOLS_ROOT}/protocols/prd-code-consistency.md` 派发只读 subagent 核对草稿与已交付实现的一致性；主会话负责派发、验证与裁决，检查不修改交付代码。
- 正式 PRD 只承载长期产品语义。端点明细、schema、建表、代码类型和实施进度状态留在设计、任务或实现证据中；一致性检查“修正文档”结论写入时必须改写为能力、规则或边界表述，不得把端点路径、表名、字段名、代码常量名、错误码或事件枚举清单原文写入。
- 合并语义是覆写不是追加：以当前产品语义为准重写过期段落，不因内容历史上存在而保留。**删除预算**：发布摘要中预先声明的删除计划——本轮删除或降级什么、实现细节下沉到哪里。被移除且仍有参考价值的内容下沉到 `.ai/design/<feature>.md`（如存在），不静默丢弃。
- 写入正式 PRD 后运行 `python ${T_TOOLS_ROOT}/scripts/check-prd-boundary.py <prd-path>`：hard 级发现必须改写后重扫通过；单文档超过 300 行（`--max-lines` 可调）属软门禁，在发布摘要中给出压缩或拆分建议并由用户裁决。
- 发布范围限定为正式 PRD、正式用户故事、PRD 索引、草稿清理和决策日志内化移除；不修改交付代码。故事追溯按 `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md` 的 Story Traceability。
- 决策内容的内化和旧决策章节迁移按决策连续性协议的 Artifact Trace 执行；发布前利用决策日志 PRD Trace 核对正文覆盖，发布后核验正式 PRD 可独立表达产品要求。

## Input Contract

必须读取：
- `.ai/prd/<domain>/<feature>.md` — 待发布 PRD 草稿
- `.ai/user-stories/<domain>/<feature>.md` — 待发布 draft 用户故事（如存在）
- `docs/prd/<domain>/<feature>.md` — 已发布正式 PRD（如存在）
- `docs/prd/00-index.md` — 正式 PRD 索引（如存在）
- `docs/user-stories/**/*.md` — 草稿引用的用户故事
- `.ai/design/<feature>.md` — 相关技术设计（如存在）
- `.ai/decision-log/<feature>.md` — 跨阶段决策日志（存在时必须读取）
- `.ai/task/<feature>/.state.json` — 可选实现阶段背景材料（如存在）
- 本轮交付实现 — 一致性检查的核对对象，按 `${T_TOOLS_ROOT}/protocols/prd-code-consistency.md` 的实现事实定位检索
- `${T_TOOLS_ROOT}/guides/product/prd.md`
- `${T_TOOLS_ROOT}/guides/product/user-story.md`
- `${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`
- `${T_TOOLS_ROOT}/protocols/prd-code-consistency.md`

如果找不到草稿，立即失败并提示先执行 `/t-prd [feature]`。

## 工作流程

### 1. 校验参数与定位草稿

- 检查 `[feature]` 非空且符合文件名规则（英文、数字、空格、下划线、连字符）
- 在 `.ai/prd/**/*.md` 中按文件名精确匹配 `[feature]`；多个 domain 匹配时停止并让用户选择
- 目标路径固定为 `docs/prd/<domain>/<feature>.md`

### 2. 发布前检查与发布摘要确认

读取草稿、正式 PRD、索引、相关用户故事、设计和验收报告（`.ai/task/<feature>/.state.json` 如存在，仅用于理解实现阶段背景；发布判断以 PRD 草稿、正式文档、设计、质量报告、Demo 验收和交付证据为准）。检查并形成结论：

- 草稿核心章节完整性、PRD 内容边界符合性；draft 用户故事的 INVEST、GWT 和内容边界
- 草稿引用的用户故事是否存在；草稿、draft 用户故事、正式 PRD / 用户故事和实现后证据的一致性与已说明差异
- 仍然有效的 D0/D1 Active Decision 及带产品语义的 Resolved Question 是否已内化为正式 PRD 的产品事实；D2 决策是否留在设计与任务产物；Superseded Decision 不得发布为当前事实
- 是否存在 `Must Resolve Before=t-prd-publish` 或更早但尚未解决的 Deferred Question；存在时先完成用户裁决。决策日志在发布时移除，因此任何剩余 Deferred Question（无论最迟解决阶段）都必须先解决或经用户确认关闭，不得随决策日志一起丢失
- 现有正式 PRD / 用户故事中缺失、过期、冲突或应删除降级的内容：以当前产品语义为准形成覆写方案和删除预算，明确草稿与 draft 用户故事中哪些写入、删去、降级或仅作摘要说明，被移除实现细节的下沉去向；索引是否需要新增或更新条目
- 是否已有实现和适用测试/Demo 的验收完成证据；按 `${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md` 核对验证责任表与原始证据，所有必要场景已收口，不能把上游“本阶段通过、业务验收待完成”当作发布完成证据
- 体积预估：现有正式 PRD 与草稿合并后是否超过 300 行；超过时在摘要中给出压缩或拆分建议

#### 草稿与交付实现一致性检查

发布摘要确认前，派发只读 subagent 核对草稿与已交付实现：

- 主会话依据设计、`.ai/task/<feature>/.state.json`（如存在）和验收证据确定本轮交付端与各端实现检索路径；无法定位任何交付实现时停止发布并列出检索路径。
- 按 `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md` 以 `Agent(subagent_type="general_agent")` 派发（内置 agent，跳过角色注入）；跨多个交付端时按端并行派发，每个 subagent 只负责一个交付端。
- 派发上下文必须包含：草稿 PRD 路径、draft 用户故事路径、现有正式 PRD 路径（如存在）、该交付端实现检索路径、`${T_TOOLS_ROOT}/protocols/prd-code-consistency.md` 的提取/定位/分级规则与候选问题输出字段、只读约束（不修改代码和文档）。
- subagent 返回后由主会话验证：重读 P0/P1 候选问题的描述位置与实现证据，剔除证据不足或无法定位的条目并合并重复；无法核实的移入“未能确认”。
- 差异分级与修复方向按该契约执行，并按以下方式收口：
  - 修复方向为“修正实现”的已验证 P0 → 停止发布并输出修复建议；确属需求变更的，按决策连续性协议完成裁决并更新草稿后重入发布。
  - 修复方向为“修正文档”的差异 → 列入发布摘要，按核心约束改写为产品语义后在本轮写入。
  - 修复方向为“产品确认”的差异 → 按决策连续性协议暴露给用户裁决，不得静默写入。

发现 P0 问题或缺少完成证据时停止发布并输出修复建议。

通过后先向用户展示发布摘要并用 `AskUserQuestion` 请求确认：草稿路径与目标路径、修正增补类型（revise / append / create-if-missing）、与现有正式 PRD / 用户故事的关键差异、草稿与实现后证据的对齐结论（含一致性检查的 P0/P1/P2 结论与未能确认项）、待内化进正式 PRD 的有效决策要点、将写入的长期产品事实与用户故事的角色/场景/验收标准、用户故事引用变化、删除预算（本轮删除或降级的内容及去向）、体积结论（合并后行数与压缩/拆分建议，如超限）、索引更新计划、阻塞风险或“无”。未获得确认则结束本轮发布。

### 3. 写入正式文档

用户确认后：
- 按已确认的覆写方案修正/增补 `docs/prd/<domain>/<feature>.md` 和 `docs/user-stories/**/*.md`：以当前产品能力、业务规则或验收目标表述，删除或改写过期内容，不使用实施进度或过程叙事措辞；一致性检查中修复方向为“修正文档”的差异必须在本步解决；新增或合并 draft story 时保持角色引用、INVEST 和 GWT 验收标准
- 目标正式 PRD 不存在时才创建；如索引存在，更新 `docs/prd/00-index.md` 对应条目（遵循目标项目现有索引文件）
- 写入后立即运行 `python ${T_TOOLS_ROOT}/scripts/check-prd-boundary.py docs/prd/<domain>/<feature>.md`：hard 级发现（端点、DDL、代码块、`.ai/` 路径）改写后重扫直至通过；review 级发现逐条判断，确属问题的改写，误报的在收尾输出中说明
- 删除草稿前核对本轮测试的稳定 US ID 可在正式故事唯一定位、已有正式路径引用有效；不要求仅有 US ID 的测试补路径。映射缺失则保留草稿并报告收尾未完成，修正后重入；验收语义变化先重新验收。
- 删除 `.ai/prd/<domain>/<feature>.md` 和 `.ai/user-stories/<domain>/<feature>.md`（如存在）；对应空目录可一并删除
- 删除 `.ai/decision-log/<feature>.md`（如存在）；删除前提是其仍然有效的 D0/D1 决策已内化到正式 PRD，且无未解决或未经用户确认关闭的 Deferred Question

### 4. 发布后验证

- 重新检查正式 PRD 可读且路径正确；边界扫描以通过状态收尾
- 确认本轮测试故事映射在正式来源可解析，记录来源迁移；US ID 合并时保留可追溯关系
- 确认对应 `.ai/prd` 草稿已不存在；`.ai/user-stories` 草稿已不存在或本轮本就不存在
- 确认 `.ai/decision-log/<feature>.md` 已不存在或本轮本就不存在

## 收尾输出

完成后明确说明：修正增补类型、正式 PRD 路径与行数、正式用户故事更新路径（如有）、一致性检查结论（P0/P1/P2 统计与未能确认项，如存在）、边界扫描结论（hard/review 发现及处理）、删除预算执行情况（已删除或降级的内容及下沉去向）、已删除的草稿路径、已内化的决策要点与已移除的决策日志路径（如存在）、是否更新索引、发布后建议命令（可进入 `/t-release [version]`）。

## 失败处理（Failure Handling）

- 草稿不存在 → 提示先执行 `/t-prd [feature]`；多个草稿匹配 → 停止并要求用户指定 feature/domain
- 草稿或 draft 用户故事存在 P0 问题 → 停止并列出必须修复项
- 一致性检查修复方向为“修正实现”的已验证 P0 → 停止发布，输出修复建议；确属需求变更的按决策连续性协议改草稿后重入
- 一致性检查 subagent 调用失败或输出结构不合格 → 主会话按 `${T_TOOLS_ROOT}/protocols/prd-code-consistency.md` 自行完成检查，并在发布摘要中注明由主会话执行
- 无法定位本轮交付实现 → 停止发布，列出交付端判断依据与已尝试的检索路径
- 边界扫描存在 hard 级发现 → 改写为产品语义后重扫；无法改写的暴露给用户裁决，未解决前不得结束发布
- 合并后超过 300 行且用户未在摘要中确认压缩/拆分方案 → 先完成裁决再写入
- 存在未解决或未经用户确认关闭的 Deferred Question → 先完成裁决或关闭，再执行发布
- 缺少实现、测试或 Demo 验收完成证据 → 停止并提示先完成对应阶段
- 用户未确认发布 → 结束本轮发布
- 写入失败 → 报告路径和错误，保留草稿
- 正式 PRD 或用户故事写入成功但草稿或决策日志删除失败 → 报告为收尾失败，要求用户手动处理该草稿或决策日志
