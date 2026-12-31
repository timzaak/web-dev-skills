---
name: t-prd-publish
description: After implementation and acceptance, summarize the draft PRD against delivered facts, dispatch a read-only subagent to check draft-versus-code consistency, then revise the existing formal PRD.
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

# PRD 发布总结与正式文档修正

在实现、测试与 Demo 验收完成后，核对草稿与交付事实（含只读一致性检查），经用户确认发布摘要后以**当前长期产品语义覆写**修正 `docs/prd/<domain>/<feature>.md` 与 `docs/user-stories/**/*.md`（缺正式文档时新建），清理 `.ai/` 草稿并将有效决策内化后移除决策账本。

- 运行时边界：`${T_TOOLS_ROOT}/protocols/runtime-boundaries.md`
- 需求来源与故事追溯：`${T_TOOLS_ROOT}/protocols/requirement-source-contract.md`
- 正式 PRD 输出：规划发布摘要及写入正文时按 `${T_TOOLS_ROOT}/protocols/prd-publish-contract.md` 组织内容。删除草稿前复核结构、引用和验收目标，遗漏时保留草稿，补齐后重新扫描并核查追溯关系。
- 决策连续性与 Artifact Trace：`${T_TOOLS_ROOT}/protocols/decision-continuity-contract.md`
- 草稿-实现一致性契约：`${T_TOOLS_ROOT}/protocols/prd-code-consistency.md`
- 验证证据核对：`${T_TOOLS_ROOT}/protocols/verification-evidence-contract.md`
- Subagent 派发：`${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`
- 写作规范：`${T_TOOLS_ROOT}/guides/product/prd.md`、`${T_TOOLS_ROOT}/guides/product/user-story.md`

草稿、正式文档、用户故事或规范冲突时停止、说明冲突并等待裁决。

## 核心门禁与边界

- **阶段前置**：固定在实现、测试与 Demo 验收之后执行；缺少验收完成证据即停止（上游“本阶段通过、业务验收待完成”不作完成证据）。
- **只写文档不改代码**：范围仅限正式 PRD、正式用户故事、`docs/prd/00-index.md`、草稿清理与账本移除，严禁修改交付代码。
- **长期语义覆写**：正式 PRD 仅沉淀仍成立的产品语义，以当前语义覆写过期段落（非追加）；删除或降级且具参考价值的实现细节下沉至 `.ai/design/<feature>.md`（若存在），不静默丢弃；严禁写入端点路径、schema、表名/字段名、代码类型/常量、错误码、事件枚举清单或实施进度（一致性“修正文档”结论须改写为能力/规则/边界表述）。
- **边界与体积门禁**：写入正式 PRD 后运行 `python ${T_TOOLS_ROOT}/scripts/check-prd-boundary.py <prd-path>`；`hard` 发现必须改写并重扫通过；合并后超 300 行（`--max-lines` 可调）为软门禁，须在发布摘要给压缩/拆分方案并由用户裁决。

## 输入契约

必读（缺失草稿立即失败并提示 `/t-prd [feature]`）：`.ai/prd/<domain>/<feature>.md`、已交付实现（按 `prd-code-consistency.md` 定位）及上述协议与指南。存在时必读：`.ai/user-stories/<domain>/<feature>.md`、`docs/prd/<domain>/<feature>.md`、`docs/prd/00-index.md`、草稿引用的 `docs/user-stories/**/*.md`、`.ai/design/<feature>.md`、`.ai/decision-log/<feature>.md`、`.ai/super-run/<feature>/.state.json`（仅作实现背景参考）。

## 执行流程

### 1. 参数校验与草稿定位

校验 `[feature]` 非空且仅含英文、数字、空格、下划线、连字符；在 `.ai/prd/**/*.md` 按文件名精确匹配（跨多个 domain 匹配时停止交用户选择），锁定目标路径 `docs/prd/<domain>/<feature>.md`。

### 2. 发布前核查、一致性检查与摘要确认

1. **文档与决策核查**：核验草稿章节完整性与内容边界、draft story 的 INVEST/GWT 与引用有效性、与已发布基线/验收证据的对齐度；确认有效 D0/D1 Active Decision 与带产品语义的 Resolved Question 将内化正文（D2 留技术产物，Superseded 排除）；账本发布即删，所有剩余 Deferred Question（尤以 `Must Resolve Before=t-prd-publish` 及更早者）须先解决或经用户确认关闭；规划覆写方案、删除预算与下沉去向、索引更新及体积预估（是否超 300 行）；按 `verification-evidence-contract.md` 核对验证责任表与原始证据。
2. **草稿-实现只读一致性检查**（须在摘要确认前完成）：
   - 主线程据设计、`.state.json` 与验收证据确定交付端及实现检索路径（无法定位任何实现即停止并列出检索路径）。
   - 按 `subagent-dispatch.md` 派发只读 `Agent(subagent_type="general_agent")`（内置 agent，跳过角色注入；多交付端按端并行，单 subagent 仅负责一端），注入草稿 PRD/故事路径、现有正式 PRD 路径、该端检索路径、`prd-code-consistency.md` 规则与候选输出字段及只读约束。subagent 失败或输出不合契约时由主线程按同契约执行并在摘要注明。
   - 主线程复核 P0/P1 候选的描述与代码证据，剔除无据项并去重，无法核实归入“未能确认”。
   - 处置：`修正实现` 类已验证 P0 → 停止发布并输出修复建议（属需求变更则按 `decision-continuity-contract.md` 裁决改草稿后重入）；`修正文档` → 列入摘要并改写为产品语义；`产品确认` → 按决策协议暴露裁决。
3. **摘要确认**：存在 P0 或缺完成证据时停止并给修复建议。通过后向用户展示发布摘要并用 `AskUserQuestion` 确认：草稿→目标路径、变更类型（`revise | append | create-if-missing`）、与正式文档关键差异、对齐与一致性结论（P0/P1/P2 及未能确认项）、待内化有效决策、待写产品事实与用户故事（角色/场景/验收）及引用变化、删除预算与下沉去向、合并行数与超限压缩/拆分建议、索引计划、阻塞风险或“无”。未获确认即结束本轮发布。

### 3. 写入正式文档与清理

1. 按已确认方案修正/增补 `docs/prd/<domain>/<feature>.md`、`docs/user-stories/**/*.md`（保留角色引用、INVEST 与 GWT）及 `docs/prd/00-index.md`（若存在），解决全部 `修正文档` 差异；目标正式 PRD 不存在时新建。
2. 运行 `python ${T_TOOLS_ROOT}/scripts/check-prd-boundary.py docs/prd/<domain>/<feature>.md`：`hard` 发现（端点/DDL/代码块/`.ai/` 路径）改写并重扫至通过（无法改写交用户裁决）；`review` 发现逐条判定（确属问题改写，误报在收尾说明）。
3. **删除前追溯门禁**：按 `requirement-source-contract.md` 核对本轮测试的稳定 US ID 可在正式故事唯一定位、已有正式路径引用有效（仅写 US ID 的测试不要求补路径）；映射缺失保留草稿并报收尾未完成，验收语义变化须先重验。
4. 清理 `.ai/prd/<domain>/<feature>.md`、`.ai/user-stories/<domain>/<feature>.md`（及空目录），并在有效 D0/D1 已内化且无未决/未关闭 Deferred Question 后删除 `.ai/decision-log/<feature>.md`。

### 4. 发布后验证与收尾输出

核验正式 PRD 可读且边界扫描通过、本轮测试故事映射在正式来源可解析（US ID 合并保留追溯关系）、对应草稿与决策账本均已删除。收尾报告：修正类型、正式 PRD 路径与行数、正式用户故事更新路径、一致性检查统计与未能确认项、边界扫描结果、删除预算执行与下沉去向、已删草稿与已内化决策/已移账本、索引更新状态，以及建议后续命令 `/t-release [version]`。

## 失败处理

| 失败情形 | 动作 |
| --- | --- |
| 草稿缺失 / 多 domain 匹配 | 提示 `/t-prd [feature]` / 停止并让用户指定 feature 与 domain |
| 草稿或故事 P0 / `修正实现` 已验证 P0 / 缺验收证据 | 停止发布并列出修复项或缺失阶段（需求变更先改草稿后重入） |
| 无法定位交付实现 | 停止并列出交付端判断依据与已检索路径 |
| 边界扫描 `hard` / 超 300 行未确认 / 存在未决 Deferred Question | 改写重扫或暴露用户裁决，禁止带病收尾 |
| 用户未确认 / 写入失败 / 写入成功但删除草稿或账本失败 | 结束发布 / 保留草稿并报错 / 报告收尾失败请手动清理残留 |
