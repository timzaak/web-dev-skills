# Decision Continuity Contract

定义 feature 跨越 Decision、PRD、Tech Research、Design、Task 的决策持久化、不确定项暴露与下游追溯契约。

## Runtime Artifact

- **决策账本**：`.ai/decision-log/<feature>.md`（单轮流程产物）；Decision Brief 仍负责立项、Scope Direction 与初始 D0/D1。
- **内容边界**：以人类决策为主，仅保存用户已确认决策、符合入账条件的跨阶段 AI 决策及已解决/延期问题；PRD/Tech Research/Design/Task 保留各自领域事实，账本仅存防复问与覆写追踪摘要，不复制上游全文。
- **冷启动初始化**：旧 feature 缺失账本时，从已有产物中的用户已确认决策初始化（历史 AI 决策须满足 Entry Gate）；事实、Open Questions、假设与风险禁止当作决策迁入。
- **生命周期终止**：止于 `t-prd-publish`——发布时将有效 D0/D1 内化为正式 PRD 产品语义（正式文档不带 `DEC`/`Q` ID），D2 留在所属技术产物，随后移除账本；同 feature 后续轮次从已发布产物重建账本。

## Entry Gate

- 用户确认的 D0/D1 必须入账；用户回答后同步更新对应 `DEC`/`Q`。
- AI 的 D2 默认留于所属产物；仅在影响多下游阶段、反转代价高或解决架构级分歧时入账，并在 `Rationale` 与 `Affects` 说明原因与影响面。
- 改变产品语义、风险接受、显著成本或兼容承诺的决策必须由用户确认，不属于 AI 自主授权。
- 可查明事实及命名、局部实现、一般测试组织等日常取舍不入账。

## Confirmation Evidence

产品选择的有效确认依据仅限三类（须引用具体来源，已有依据不重复提问）：用户明确要求或接受、可追溯的有效用户决策、适用且本轮未变的正式 PRD / user story 基线。

草稿与预研中的产品结论须追溯上述依据；代码与外部资料仅能证明事实。合理推断、行业惯例、AI 推荐或用户未反对均不构成确认。缺失依据的当前产品选择归为 `needs_user_answer`；事实调查与 D2 工程取舍按原类处理。

## Stable IDs

- 决策 ID：`DEC-<feature>-NNN`；问题 ID：`Q-<feature>-NNN`。一经下游引用禁止复用或改名。
- 已确认决策变更时新建 `DEC`，以 `Supersedes` 指向旧 `DEC`；旧记录保留并标 `Superseded`。

## Required Structure

```markdown
# <feature> Decision Log

## Active Decisions

| ID | Level | Topic | Decision | Rationale | Decided By | Source | Affects | Reopen When | Supersedes |
|---|---|---|---|---|---|---|---|---|---|
| DEC-...-001 | D0/D1/D2 | stable.topic.key | ... | ... | user/agent | path#section | prd/design/task/test | ... / — | — |

## Resolved Questions

| ID | Topic | Resolution | Decision ID | Source |
|---|---|---|---|---|
| Q-...-001 | stable.topic.key | ... | DEC-...-001 | conversation / path#section |

## Deferred Questions

| ID | Topic | Why Non-blocking Now | Owner Stage | Must Resolve Before | User Informed |
|---|---|---|---|---|---|
| Q-...-002 | stable.topic.key | ... | t-design | t-super-run | yes |

## Superseded Decisions

| ID | Superseded By | Previous Decision | Source |
|---|---|---|---|
```

`Topic` 使用稳定可检索语义键（如 `retention.failed-payment`、`scope.mobile-client`）；同语义问题不同措辞须复用同一 `Topic`。

## Decision Exposure Gate

任一阶段在写入或交付产物前，须将所有不确定项归入以下四类并执行对应动作：

| 类型 | 判定边界 | 强制动作 |
| --- | --- | --- |
| `fact_lookup` | 可由仓库、既有文档或外部权威来源查明 | 先调查，不问用户，不写待确认 |
| `agent_decision` | D2 工程取舍，不触碰用户确认边界 | 自主决策并记于所属产物；过 Entry Gate 才回写账本 |
| `needs_user_answer` | 影响目标、范围、业务规则、权限/安全边界、显著成本、兼容性、用户流程、验收目标或风险接受 | 立即阻塞受影响产物的写入与交付；按 Decision Interview 查证并分轮提问 |
| `verification_action` | 方向已定，仅缺非决策类外部证据 | 记录验证对象、责任人、完成条件与失败影响，不写待确认决策 |

**完成态不变量**：PRD、Tech Research、Design、Task 中 `needs_user_answer=0`；`Deferred Questions` 仅容许非阻塞当前产物且已指定 `Owner Stage` 与 `Must Resolve Before` 的问题，写入前须在本轮响应明确告知用户后方可将 `User Informed` 置 `yes`；抵达 `Must Resolve Before` 阶段时自动升级为 `needs_user_answer`；禁止借 `Draft` 状态静默写入未确认用户决策。

## Before Asking

无 `AskUserQuestion` 工具时通过可用提问工具或对话等待回复；空响应、超时、未回复均不视为确认。发起提问前强制执行：

1. 读取 `.ai/decision-log/<feature>.md`、关联 Decision Brief 与当前上游产物。
2. 按 `Topic` 检索 `Active Decisions`、`Resolved Questions`、`Deferred Questions`。
3. 已解决项直接复用，禁止重复提问。
4. 仅当出现新冲突证据或触发原决定 `Reopen When` 时才重问，问题须附旧 `DEC`、冲突证据与被阻塞动作。
5. 获取回答后，先更新 Decision Log，再更新承载该事实的 PRD、Tech Research 或 Design。

## Decision Interview

各阶段主动澄清本阶段的决策缺口。执行 Before Asking，按以下规则组织 `AskUserQuestion`：

1. **建立依赖**：在内存中按 `Topic` 关联适用条件、前置事实与决策、受影响的动作。合并同一裁决的重复提报，保留各来源证据和影响；冲突证据先核查。恢复时从账本、上游产物与可用对话重建，不持久化问题树。
2. **先查事实**：按 Decision Exposure Gate 分类，等待本轮相关调查结束并核对结果后再问。事实和授权 D2 不交用户选择。必要事实无法查明时说明缺失证据、受阻动作和恢复条件，暂停依赖分支；不得转为 `verification_action` 或据此宣告完成。
3. **同轮合问**：只问适用且前置均已解决的用户裁决，独立项按影响排序、编号后一轮问完（工具容量不足才拆批）。每题只含一个裁决，给出推荐、依据和主要代价，使肯定回答即接受该项推荐。若一题的答案会改变另一题的适用性、选项或推荐，先问前者；互相依赖时合成可比较的组合方案。
4. **逐项处理**：等待回复，仅将明确接受或明确选择的结论按 Entry Gate 入账。多题仅答“是”且指向不明时须澄清，漏答不默认接受。每次回复后重算依赖，移除不再适用的分支，复核受影响的旧结论；仍适用的模糊项与新解锁项进入下一轮。
5. **结束**：本阶段适用分支均已核查、必要事实已查明、当前阻塞裁决清零且阶段门禁通过才可推进；无缺口不提问。符合延期条件的问题与非决策类验证按 Decision Exposure Gate 处理。阻塞时仍可按阶段契约报告未收敛结果，不得据此放行下游。

## PRD Clarification Gate

`/t-prd` 写 PRD / draft user story 前、`/t-prd-check` 评分前强制执行：

- **六域核查**：按本轮变更检查问题与角色价值、范围与优先级、主流程、业务规则与权限、关键异常、成功与验收目标。
- **临时快照**：构建内存态 `PRD Grill Snapshot`（不持久化，检查阶段从源文档重建），记录问题陈述、成功信号、事实及逐 `Topic` 的依赖与适用条件、产品选择、结论、确认依据或缺口（不适用须注理由）。
- **术语与分支**：对照故事与基线，用边界反例检验同一术语是否隐含不同角色、状态或验收结果（如冻结账号后已有会话能否继续使用）。按 Decision Interview 澄清适用缺口，六域不对应固定提问轮次。
- **准入门禁**：全部适用项具确认依据、主流程与关键异常可验收、`needs_user_answer=0`，且包含范围、排除范围（或明示暂无排除项）与 ≥1 条成功信号均有据方可写入；非当前问题仅按前述规则延期。
- **沟通与恢复**：首问或零问写入前简述依据与缺口；已明确项不复问且不设最低提问数；恢复时先读账本重建 Snapshot。

## Artifact Trace

### PRD 内容与追踪

草稿与正式 PRD 均须将有效产品决策及带产品语义的 `Resolved Question` 内化为对应正文（范围→范围界定，权限/状态/异常→业务规则，用户流程→功能需求/交互约束，成功条件→验收目标；D2 留技术产物）。

- **正文独立性**：PRD 须独立完整表达当前产品要求，禁止以“已确认决策”/Decision Log 章节、账本表、问答记录、`DEC`/`Q` ID、替代历史或账本路径承载需求；必要产品理由紧邻规则书写。
- **账本映射**：PRD 追踪关系存于 Decision Log 的 `PRD Trace` 章节（结构见下表，`Artifact Location` 指向 PRD 文件与章节），PRD 更新或决策替代后同步刷新，不在 PRD 重复保存。
- **存量迁移与发布**：更新旧 PRD 时先将有效结论融入正文、将追踪迁回账本再删决策章节（禁止删节丢需求；缺账本按初始化规则重建；已发布 PRD 不因账本已移除而要求补表或 ID）。发布前核对正文已覆盖全部有效产品结论再移除账本；下游从账本读 `DEC` ID，从 PRD 读产品语义。

### 追踪表

Tech Research、Design、Task 于自身文档或既有决策章节提供下表；PRD 使用账本中的 `PRD Trace`：

| Decision ID | Applied / Not Applicable / Superseded | Artifact Location | Notes |
|---|---|---|---|

受当前阶段影响的 Active Decision 须逐项登记；`Not Applicable` 必填原因；禁止引用 `Superseded` 决策作当前依据。新增 D0/D1 必回写账本，D2 仅通过 Entry Gate 时回写，其余留于所属产物。

## Closure Scan

交付 PRD、Tech Research 或 Design 前强制执行确定性扫描：

```bash
python ${T_TOOLS_ROOT}/scripts/check-decision-closure.py <artifact-path>
```

扫描仅输出候选未决表达，须经语义分类处置：用户决策→标 `needs_user_answer`，阻塞交付并按 Decision Interview 澄清；授权 D2→决策并落盘（过 Entry Gate 同步账本）；事实缺口→调查；外部验证→改写为明确验证动作。须重扫通过方可交付；零命中不等价已确认，仍须核验新增或变更产品选择（含确定句）的确认依据。

## Agent Decision Gap

角色返回的 `needs_user_answer` 条目统一包含 `{question, evidence, decision_point, blocked_action}`。角色仅暴露缺口，由 skill 查账本、按 Decision Exposure Gate 分类并提问，禁止角色自行推进状态或擅定未确认规则。

字段位置由输出契约绑定：执行结果置于 `task_completion`，设计结果置于 `design_result`，slot 规划置于顶层。数组非空时禁止将依赖该答案的产物判为成功；无关工作可继续收集事实。
